#!/bin/sh
# logchanges-range.sh — the deterministic Git work behind the logchanges skill.
#
# Usage:
#   logchanges-range.sh prepare [--pipeline <name>]
#   logchanges-range.sh check <trunk-worktree>
#
# prepare  Resolve the delivery pipeline and the development trunk's worktree
#          (creating it in a bare-clone layout if needed), refuse unless that
#          worktree is clean, fetch, find the release baseline, and verify the
#          changelog agrees. Prints a key=value header, a line holding `---`,
#          then the commits since the baseline, oldest first.
# check    Pass only if the trunk worktree holds nothing but an edited
#          CHANGELOG.md, and every released section is unchanged from HEAD.
#
# Run `prepare` from inside a worktree of the target repository.
# Exits 0 on success, 2 on a refusal (the reason is printed to stderr), and 1
# on bad usage.

set -eu

usage() {
  sed -n '2,/^$/p' "$0" | sed 's/^# \{0,1\}//' >&2
  exit 1
}

refuse() {
  printf 'logchanges-range: %s\n' "$*" >&2
  exit 2
}

command -v git >/dev/null 2>&1 || refuse "git is not installed"

# Print the changelog text from the first released heading onward, ie. the
# first level-2 heading that does not name the unreleased section.
released_part() {
  awk '
    released { print; next }
    /^## / && tolower($0) !~ /unreleased/ { released = 1; print }
  '
}

# Succeed if the worktree at $1 has no work in progress.
worktree_clean() {
  [ -z "$(git -C "$1" status --porcelain)" ] || return 1
  ! git -C "$1" rev-parse -q --verify MERGE_HEAD >/dev/null 2>&1 || return 1
  sq=$(git -C "$1" rev-parse --path-format=absolute --git-path SQUASH_MSG)
  [ ! -e "$sq" ] || return 1
}

# Print the path of the worktree that has branch $1 checked out, if any.
worktree_of() {
  git worktree list --porcelain | awk -v ref="refs/heads/$1" '
    $1 == "worktree" { path = substr($0, 10) }
    $1 == "branch" && $2 == ref { print path; exit }
  '
}

prepare() {
  pipeline=
  pipeline_given=no
  while [ $# -gt 0 ]; do
    case $1 in
    --pipeline)
      [ $# -ge 2 ] || usage
      pipeline=$2
      pipeline_given=yes
      shift 2
      ;;
    *) usage ;;
    esac
  done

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

  fetched=no
  if git -C "$trunk_wt" remote | grep -qx origin; then
    git -C "$trunk_wt" fetch origin --tags >&2 ||
      refuse "git fetch failed"
    fetched=yes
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

  printf 'trunk_worktree=%s\n' "$trunk_wt"
  printf 'pipeline=%s\n' "${pipeline:-}"
  printf 'baseline=%s\n' "$baseline"
  printf 'fetched=%s\n' "$fetched"
  printf '%s\n' '---'
  if [ -n "$baseline" ]; then
    git -C "$trunk_wt" log --no-merges --reverse --format='%h %s%n%b' \
      "$baseline..HEAD"
  else
    git -C "$trunk_wt" log --no-merges --reverse --format='%h %s%n%b' HEAD
  fi
}

check() {
  [ $# -eq 1 ] || usage
  wt=$1
  [ -d "$wt" ] || refuse "no such directory: $wt"

  status=$(git -C "$wt" status --porcelain)
  case $status in
  '' | ' M CHANGELOG.md') ;;
  *) refuse "the worktree holds changes beyond CHANGELOG.md:
$status" ;;
  esac

  tmp=$(mktemp -d)
  trap 'rm -rf "$tmp"' EXIT INT TERM
  git -C "$wt" show HEAD:CHANGELOG.md | released_part >"$tmp/before"
  released_part <"$wt/CHANGELOG.md" >"$tmp/after"
  cmp -s "$tmp/before" "$tmp/after" ||
    refuse "a released section of the changelog has changed"
  printf 'ok\n'
}

cmd=${1:-}
[ -n "$cmd" ] || usage
shift
case $cmd in
prepare) prepare "$@" ;;
check) check "$@" ;;
*) usage ;;
esac
