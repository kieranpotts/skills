#!/bin/sh
# collect.sh — gather the input for a commit message: the staged diff, and the
# messages of recent commits.
#
# Usage:
#   collect.sh [--all] [--log <n>] <out-dir>
#
# --all  Stage every change in the worktree first, including untracked files.
#        Without this, only what is already staged is collected.
# --log  The most commit messages to collect, newest first. The default is 20.
#        Use 0 to collect none.
#
# Run from inside a worktree of the target repository. Refuses if nothing is
# staged, if HEAD is detached, if a merge or similar operation is in progress, or
# if the branch is a trunk that only moves by fast-forward: `test`, `ready`, or
# `release`, with or without a prefix such as `latest/`.
#
# Writes to <out-dir>, which must be outside the worktree:
#   diff.patch  The staged diff, for the agent.
#   log.txt     The recent commit messages, for the agent.
#   state.json  The branch, its head commit or null, and the staged tree, for
#               `commit.py`.
# Deletes message.txt from <out-dir>, so that a message from an earlier run can't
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

all=
log=20
out=
while [ $# -gt 0 ]; do
  case $1 in
  --all) all=1 ;;
  --log)
    [ $# -ge 2 ] || usage
    log=$2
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
case $log in
'' | *[!0-9]*) usage ;;
esac

for tool in git jq; do
  command -v "$tool" >/dev/null 2>&1 || die "$tool is not installed"
done

root=$(git rev-parse --show-toplevel 2>/dev/null) ||
  die "not inside a Git worktree"
branch=$(git symbolic-ref --quiet --short HEAD) || die "HEAD is detached"
case $branch in
test | ready | release | */test | */ready | */release)
  die "$branch only moves by fast-forward; commit on a development branch"
  ;;
esac

# `git commit` would conclude any of these.
for name in MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD rebase-merge rebase-apply; do
  [ ! -e "$(git rev-parse --git-path "$name")" ] ||
    die "a merge, rebase, cherry-pick, or revert is in progress"
done

mkdir -p "$out"
out=$(cd "$out" && pwd -P)
case $out/ in
"$(cd "$root" && pwd -P)"/*) die "the output directory is inside the worktree" ;;
esac
rm -f "$out/message.txt"

[ -z "$all" ] || git -C "$root" add --all

# Set every option that the user's Git configuration could change, so that the
# same changes always produce the same diff.
git -C "$root" -c core.quotePath=false diff --cached \
  --no-color --no-ext-diff --no-textconv --no-relative --submodule=short \
  --find-renames --unified=3 --src-prefix=a/ --dst-prefix=b/ >"$out/diff.patch"
[ -s "$out/diff.patch" ] || die "nothing is staged"
tree=$(git write-tree) || die "could not read the staged changes"

# A new branch has no commits yet.
head=$(git rev-parse --verify --quiet HEAD) || head=
: >"$out/log.txt"
if [ -n "$head" ] && [ "$log" -gt 0 ]; then
  git log --max-count="$log" --no-show-signature --no-color \
    --format='%h %B' >"$out/log.txt"
fi

jq -n --arg branch "$branch" --arg head "$head" --arg tree "$tree" \
  '{branch: $branch, head: (if $head == "" then null else $head end), tree: $tree}' \
  >"$out/state.json"
