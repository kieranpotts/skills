#!/bin/sh
# check.sh — check that an agent changed only what it should in a changelog.
#
# Usage:
#   check.sh <trunk-worktree>
#
# Passes if CHANGELOG.md is the only file in the worktree with changes, none of
# them are staged, and every released section is the same as in HEAD. Also passes
# if nothing has changed.
#
# Exits 0 on success, 1 on failure or refusal, 2 on bad usage.

set -eu

usage() {
  sed -n '2,/^$/p' "$0" | sed 's/^# \{0,1\}//' >&2
  exit 2
}

refuse() {
  printf 'check: %s\n' "$*" >&2
  exit 1
}

# Print the changelog in file $1 from the first released heading onward, ie. the
# first level-2 heading that does not name the unreleased section. Print with
# tail, because awk would add a final newline where the file lacks one.
released_part() {
  start=$(awk '/^## / && tolower($0) !~ /unreleased/ { print NR; exit }' "$1")
  [ -z "$start" ] || tail -n "+$start" "$1"
}

[ $# -eq 1 ] || usage
wt=$1
[ -d "$wt" ] || refuse "no such directory: $wt"

status=$(git -C "$wt" status --porcelain) ||
  refuse "cannot read the Git status of $wt"
case $status in
'' | ' M CHANGELOG.md') ;;
*) refuse "the worktree holds changes beyond CHANGELOG.md:
$status" ;;
esac

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT INT TERM
git -C "$wt" show HEAD:CHANGELOG.md >"$tmp/committed" ||
  refuse "no CHANGELOG.md is committed at HEAD"
released_part "$tmp/committed" >"$tmp/before"
released_part "$wt/CHANGELOG.md" >"$tmp/after"
cmp -s "$tmp/before" "$tmp/after" ||
  refuse "a released section of the changelog has changed"
printf 'ok\n'
