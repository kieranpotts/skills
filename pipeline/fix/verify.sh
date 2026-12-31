#!/bin/sh
# verify.sh — check that a regression test passes with a fix, and fails without
# it. A test that passes either way proves nothing about the fix.
#
# Usage:
#   verify.sh [--keep <path>]... -- <command> [<arg>...]
#
# <command>  Runs the regression test. It must exit with 0 if the test passes.
# --keep     An uncommitted file or directory that isn't part of the fix, such as
#            the test itself. It stays in place throughout. Relative to the
#            current directory.
#
# Run from inside the worktree that holds the uncommitted fix. Everything that
# differs from HEAD counts as the fix, including untracked files, unless it is
# ignored by Git or named with --keep.
#
# Runs the command, takes the fix out of the worktree, runs the command again,
# then puts the fix back. The index and HEAD don't change. Files that the command
# creates are left alone. Don't edit the worktree while this runs.
#
# Before it changes anything, prints the ID of a Git tree that holds a copy of
# the worktree's files, in case the script is killed before it can restore them.
#
# Exits 0 if the test passes with the fix and fails without it, 1 if not or on
# any failure, 2 on bad usage.

set -eu

usage() {
  sed -n '2,/^$/p' "$0" | sed 's/^# \{0,1\}//' >&2
  exit 2
}

say() {
  printf 'verify: %s\n' "$*" >&2
}

die() {
  say "$@"
  exit 1
}

command -v git >/dev/null 2>&1 || die "git is not installed"
root=$(git rev-parse --show-toplevel 2>/dev/null) ||
  die "not inside a Git worktree"
head=$(git rev-parse --verify --quiet HEAD) || die "there are no commits yet"

# Use a separate index, to leave the user's alone.
tmp=$(mktemp -d)
applied=1
# Succeed if no file differs from the separate index. Refresh it first, to ignore
# files that were only touched.
unchanged() {
  GIT_INDEX_FILE=$tmp/index git -C "$root" update-index -q --refresh >/dev/null ||
    return 1
  GIT_INDEX_FILE=$tmp/index git -C "$root" diff-files --quiet
}
restore() {
  [ "$applied" = 0 ] || return 0
  if GIT_INDEX_FILE=$tmp/index git -C "$root" read-tree --reset -u "$fixed" &&
    unchanged; then
    applied=1
  else
    say "could not put the fix back; recover the files from tree $fixed"
    return 1
  fi
}
finish() {
  status=$?
  trap - EXIT
  restore || status=1
  rm -rf "$tmp"
  exit "$status"
}
trap finish EXIT
trap 'exit 1' HUP INT TERM

# Start from HEAD, and add each file to keep.
GIT_INDEX_FILE=$tmp/index git read-tree "$head"
while [ $# -gt 0 ]; do
  case $1 in
  --keep)
    [ $# -ge 2 ] || usage
    GIT_INDEX_FILE=$tmp/index git add --all -- "$2" ||
      die "could not read $2"
    shift 2
    ;;
  --)
    shift
    break
    ;;
  *) usage ;;
  esac
done
[ $# -gt 0 ] || usage
unfixed=$(GIT_INDEX_FILE=$tmp/index git write-tree)

GIT_INDEX_FILE=$tmp/index git -C "$root" add --all
fixed=$(GIT_INDEX_FILE=$tmp/index git write-tree)
[ "$fixed" != "$unfixed" ] || die "there is no uncommitted fix to check"

say "running the test with the fix"
"$@" || die "the test fails with the fix"

# The test may have changed a file, which would then be lost.
unchanged ||
  die "the test changed files in the worktree"

say "taking the fix out; a copy of the files is in tree $fixed"
applied=0
GIT_INDEX_FILE=$tmp/index git -C "$root" read-tree -m -u "$fixed" "$unfixed" ||
  die "could not take the fix out"

say "running the test without the fix"
status=0
"$@" || status=$?

restore || exit 1
say "the fix is back in place"

case $status in
0) die "the test passes without the fix, so it doesn't prove anything" ;;
126 | 127) die "the command could not be run without the fix" ;;
esac
say "the test passes with the fix, and fails without it"
