#!/bin/sh
# collect.sh — gather the input for a review: a diff, and the author's account
# of it.
#
# Usage:
#   collect.sh --pr <number> [--max-lines <n>] <out-dir> [-- <pathspec>...]
#   collect.sh --base <revision> [--max-lines <n>] <out-dir> [-- <pathspec>...]
#
# --pr         Review a GitHub pull request, whose head commit must be checked
#              out. Requires an authenticated `gh` CLI.
# --base       Review the commits on HEAD since it diverged from this revision.
# --max-lines  Refuse a diff with more added and deleted lines than this. The
#              default is 1000. Exclude generated files with a pathspec, eg.
#              `-- ':!package-lock.json'`.
#
# Run from inside a worktree of the target repository. The worktree must have no
# uncommitted changes, because the reviewer reads the code from there.
#
# Writes to <out-dir>, which must be outside the worktree:
#   diff.patch  The diff.
#   intent.md   The pull request's description, and the commit messages.
#   meta.json   The base and head commits, and the pull request number or null.
# Deletes findings.json from <out-dir>, so that findings from an earlier run can't
# be used by mistake.
#
# Exits 0 on success, 1 on failure or refusal, 2 on bad usage.

set -eu

usage() {
  sed -n '2,/^$/p' "$0" | sed 's/^# \{0,1\}//' >&2
  exit 2
}

die() {
  printf 'collect: %s\n' "$*" >&2
  exit 1
}

numeric() {
  case $1 in
  '' | *[!0-9]*) return 1 ;;
  esac
}

pr=
base=
out=
max_lines=1000
while [ $# -gt 0 ]; do
  case $1 in
  --pr | --base | --max-lines)
    [ $# -ge 2 ] || usage
    case $1 in
    --pr) pr=$2 ;;
    --base) base=$2 ;;
    --max-lines) max_lines=$2 ;;
    esac
    shift 2
    ;;
  --)
    shift
    break
    ;;
  -*) usage ;;
  *)
    [ -z "$out" ] || usage
    out=$1
    shift
    ;;
  esac
done
# The remaining arguments are pathspecs.

[ -n "$out" ] || usage
numeric "$max_lines" || usage
if [ -n "$pr" ]; then
  [ -z "$base" ] || usage
  numeric "$pr" || usage
else
  [ -n "$base" ] || usage
fi

for tool in git jq; do
  command -v "$tool" >/dev/null 2>&1 || die "$tool is not installed"
done

root=$(git rev-parse --show-toplevel 2>/dev/null) ||
  die "not inside a Git worktree"
changes=$(git status --porcelain --untracked-files=normal) ||
  die "could not read the state of the worktree"
[ -z "$changes" ] || die "the worktree has uncommitted changes:
$changes"
head=$(git rev-parse --verify HEAD)

mkdir -p "$out"
out=$(cd "$out" && pwd -P)
case $out/ in
"$(cd "$root" && pwd -P)"/*) die "the output directory is inside the worktree" ;;
esac
rm -f "$out/findings.json"

if [ -n "$pr" ]; then
  command -v gh >/dev/null 2>&1 || die "the gh CLI is not installed"
  details=$(gh pr view "$pr" --json title,body,baseRefOid,headRefOid) ||
    die "could not read pull request $pr"
  pr_head=$(printf '%s' "$details" | jq -r .headRefOid)
  [ "$pr_head" = "$head" ] ||
    die "HEAD is $head, but the head of pull request $pr is $pr_head"
  base=$(printf '%s' "$details" | jq -r .baseRefOid)
fi

base_commit=$(git rev-parse --verify --quiet --end-of-options "$base^{commit}") ||
  die "commit $base is not in this repository; fetch it first"
merge_base=$(git merge-base "$base_commit" "$head") ||
  die "HEAD and $base have no common ancestor"

# Set every option that the user's Git configuration could change, so that the
# same commits always produce the same diff.
git_diff() {
  git -C "$root" -c core.quotePath=false -c diff.suppressBlankEmpty=false diff \
    --no-color --no-ext-diff --no-textconv --no-relative --submodule=short \
    --find-renames --inter-hunk-context=0 --diff-algorithm=myers \
    --src-prefix=a/ --dst-prefix=b/ "$@"
}

# Pass --unified here only, because it adds the diff itself to other formats.
git_diff --unified=3 "$merge_base" "$head" -- "$@" >"$out/diff.patch"
[ -s "$out/diff.patch" ] || die "there are no changes to review"

# Binary files are listed as "-", which awk counts as 0.
lines=$(git_diff --numstat "$merge_base" "$head" -- "$@" |
  awk '{ total += $1 + $2 } END { print total + 0 }')
[ "$lines" -le "$max_lines" ] ||
  die "the diff has $lines changed lines, and the limit is $max_lines; split the change, or exclude generated files"

{
  if [ -n "$pr" ]; then
    printf '# Pull request\n\n'
    printf '%s' "$details" | jq -r '.title, "", (.body // "")'
    printf '\n'
  fi
  printf '# Commit messages, oldest first\n\n'
  git log --reverse --no-show-signature --no-color --format='%h %B' \
    "$merge_base..$head"
} >"$out/intent.md"

jq -n --arg base "$merge_base" --arg head "$head" --argjson pr "${pr:-null}" \
  '{base: $base, head: $head, pr: $pr}' >"$out/meta.json"
