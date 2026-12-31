#!/bin/sh
# collect.sh — gather the input for a changelog update: the log of the commits
# since the last release.
#
# Usage:
#   collect.sh [--pipeline <name>] <out-dir>
#
# --pipeline  The delivery pipeline to update, eg. `v1` or `latest`. By default,
#             it is taken from the branch that is checked out.
#
# Run from inside any worktree of the target repository. Finds the worktree of
# the development trunk, `[<pipeline>/]dev`, creating it in a bare-clone layout
# if needed. Fetches from `origin`, if there is one.
#
# Refuses if the trunk's worktree has uncommitted changes or an operation in
# progress, if it has no CHANGELOG.md, or if the latest release in the changelog
# has no tag or belongs to another version series.
#
# Writes to <out-dir>, which must be outside the trunk's worktree:
#   log.txt    The commits since the last release, newest first, without merges.
#              Empty if there are none. For the agent.
#   meta.json  The trunk's worktree, the pipeline's name or an empty string, the
#              tag of the last release or null, and whether it fetched.
#
# Exits 0 on success, 1 on failure or refusal, 2 on bad usage.

set -eu

usage() {
  sed -n '2,/^$/p' "$0" | sed 's/^# \{0,1\}//' >&2
  exit 2
}

refuse() {
  printf 'collect: %s\n' "$*" >&2
  exit 1
}

for tool in git jq; do
  command -v "$tool" >/dev/null 2>&1 || refuse "$tool is not installed"
done

# Succeed if the worktree at $1 has no work in progress. An operation can be
# stopped partway with nothing to show in `git status --porcelain`, so look for
# the state that Git keeps for each one.
worktree_clean() {
  changes=$(git -C "$1" status --porcelain) || return 1
  [ -z "$changes" ] || return 1
  for state in MERGE_HEAD SQUASH_MSG CHERRY_PICK_HEAD REVERT_HEAD sequencer \
    rebase-merge rebase-apply; do
    state_path=$(git -C "$1" rev-parse --path-format=absolute \
      --git-path "$state") || return 1
    [ ! -e "$state_path" ] || return 1
  done
}

# Print the path of the worktree that has branch $1 checked out, if any.
worktree_of() {
  git worktree list --porcelain | awk -v ref="refs/heads/$1" '
    $1 == "worktree" { path = substr($0, 10) }
    $1 == "branch" && $2 == ref { print path; exit }
  '
}

pipeline=
pipeline_given=no
out=
while [ $# -gt 0 ]; do
  case $1 in
  --pipeline)
    [ $# -ge 2 ] || usage
    pipeline=$2
    pipeline_given=yes
    shift
    ;;
  -*) usage ;;
  *)
    [ -z "$out" ] || usage
    out=$1
    ;;
  esac
  shift
done
[ -n "$out" ] || usage

git rev-parse --git-dir >/dev/null 2>&1 ||
  refuse "not inside a Git repository"

# Determine the pipeline from the checked-out branch, unless it was named.
if [ "$pipeline_given" = no ]; then
  branch=$(git symbolic-ref -q --short HEAD || true)
  if [ -z "$branch" ]; then
    # Detached HEAD: use the branch the default worktree has checked out.
    common=$(git rev-parse --path-format=absolute --git-common-dir)
    default_wt=$(dirname "$common")/default
    [ -d "$default_wt" ] ||
      refuse "HEAD is detached and there is no default worktree"
    branch=$(git -C "$default_wt" symbolic-ref -q --short HEAD || true)
    [ -n "$branch" ] || refuse "no branch to take the pipeline from"
  fi
  case $branch in
  */*) pipeline=${branch%%/*} ;;
  *) pipeline= ;;
  esac
fi

trunk=${pipeline:+$pipeline/}dev

if ! git show-ref --verify -q "refs/heads/$trunk" &&
  ! git show-ref --verify -q "refs/remotes/origin/$trunk"; then
  refuse "the development trunk '$trunk' does not exist"
fi

trunk_wt=$(worktree_of "$trunk")
if [ -z "$trunk_wt" ]; then
  common=$(git rev-parse --path-format=absolute --git-common-dir)
  case $common in
  */.bare) ;;
  *) refuse "'$trunk' is not checked out anywhere, and this is not a bare-clone layout, so no worktree can be created for it" ;;
  esac
  project=$(dirname "$common")
  dir=$project/$(printf '%s' "$trunk" | tr / -)
  git worktree add "$dir" "$trunk" >&2 ||
    refuse "git worktree add refused to create $dir for '$trunk'"
  trunk_wt=$dir
fi

worktree_clean "$trunk_wt" ||
  refuse "the trunk's worktree has uncommitted work or an operation in progress: $trunk_wt"

fetched=false
if git -C "$trunk_wt" remote | grep -qx origin; then
  git -C "$trunk_wt" fetch origin --tags >&2 ||
    refuse "git fetch failed"
  fetched=true
fi

changelog=$trunk_wt/CHANGELOG.md
[ -f "$changelog" ] || refuse "no CHANGELOG.md at the root of $trunk_wt"

# Narrow the tag pattern where the pipeline names a version series, eg. "v1"
# or "v2.4-LTS". Otherwise match every release tag.
series=$(printf '%s' "$pipeline" |
  sed -n 's/^v\([0-9][0-9]*\(\.[0-9][0-9]*\)\{0,1\}\).*/\1/p')
if [ -n "$series" ]; then
  pattern="v$series.*"
else
  pattern='v[0-9]*'
fi

baseline=$(git -C "$trunk_wt" describe --tags --abbrev=0 \
  --match "$pattern" --exclude '*-*' HEAD 2>/dev/null || true)

# The latest release in the changelog must belong to the pipeline and have a tag.
latest=$(sed -n 's/^## \[\{0,1\}\([0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*[^] ]*\)\]\{0,1\}.*/\1/p' \
  "$changelog" | head -n 1)
if [ -n "$latest" ]; then
  if [ -n "$series" ]; then
    case $latest in
    "$series".*) ;;
    *) refuse "the changelog's latest release $latest is outside the pipeline's version series '$series'" ;;
    esac
  fi
  git -C "$trunk_wt" rev-parse -q --verify "refs/tags/v$latest" \
    >/dev/null 2>&1 ||
    refuse "the changelog lists release $latest, but there is no tag v$latest"
fi

mkdir -p "$out"
out=$(cd "$out" && pwd -P)
case $out/ in
"$(cd "$trunk_wt" && pwd -P)"/*)
  refuse "the output directory is inside the trunk's worktree"
  ;;
esac

git -C "$trunk_wt" log --no-merges --no-show-signature --no-color \
  --format='%h %s%n%b' "${baseline:+$baseline..}HEAD" >"$out/log.txt"

jq -n --arg trunk "$trunk_wt" --arg pipeline "$pipeline" \
  --arg baseline "$baseline" --argjson fetched "$fetched" '{
    trunk_worktree: $trunk,
    pipeline: $pipeline,
    baseline: (if $baseline == "" then null else $baseline end),
    fetched: $fetched
  }' >"$out/meta.json"
