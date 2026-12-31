#!/bin/sh
# collect.sh — gather the input for triage: one GitHub issue, and the other open
# issues that it might duplicate.
#
# Usage:
#   collect.sh [--known <n>] <issue-number> <out-dir>
#
# --known  The most open issues to list, newest first. The default is 100. Use 0
#          to list none.
#
# Run from inside a worktree of the issue's repository. Requires `jq` and an
# authenticated `gh` CLI. Refuses a closed issue, or a pull request.
#
# Writes to <out-dir>:
#   issue.md         The issue and its comments, for the agent.
#   known-issues.md  The other open issues, each cut to 500 characters, for the
#                    agent.
#   issue.json       The same issue, for `check.py` and `apply.py`.
#   known.json       The numbers of the known issues, for `check.py`.
# Deletes instructions.json from <out-dir>, so that instructions from an earlier
# run can't be used by mistake.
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

known=100
if [ "${1:-}" = --known ]; then
  [ $# -ge 2 ] || usage
  known=$2
  shift 2
fi
[ $# -eq 2 ] || usage
numeric "$known" || usage
numeric "$1" || usage
number=$1
out=$2

for tool in gh jq; do
  command -v "$tool" >/dev/null 2>&1 || die "$tool is not installed"
done

issue=$(gh issue view "$number" \
  --json number,title,body,state,url,author,createdAt,labels,comments) ||
  die "could not read issue $number"

# `gh issue view` also accepts the number of a pull request.
case $(printf '%s' "$issue" | jq -r .url) in
*/pull/*) die "$number is a pull request" ;;
esac
state=$(printf '%s' "$issue" | jq -r .state)
[ "$state" = OPEN ] || die "issue $number is not open"

others='[]'
if [ "$known" -gt 0 ]; then
  others=$(gh issue list --state open --limit "$known" \
    --json number,title,body,url) || die "could not list the open issues"
  others=$(printf '%s' "$others" |
    jq --argjson number "$number" 'map(select(.number != $number))')
fi

mkdir -p "$out"
rm -f "$out/instructions.json"
printf '%s\n' "$issue" >"$out/issue.json"
printf '%s' "$others" | jq 'map(.number)' >"$out/known.json"

printf '%s' "$issue" | jq -r '
  def text: if (. // "") == "" then "(none)" else . end;
  "# \(.title)",
  "",
  "- Issue: #\(.number), \(.url)",
  "- Reporter: \(.author.login // "unknown")",
  "- Opened: \(.createdAt)",
  "- Labels: \([.labels[].name] | join(", ") | text)",
  "",
  "## Description",
  "",
  (.body | text),
  "",
  "## Comments, oldest first",
  "",
  if .comments == [] then "(none)" else
    (.comments[] |
      "### \(.author.login // "unknown") (\(.authorAssociation)), \(.createdAt)",
      "",
      (.body | text),
      "")
  end' >"$out/issue.md"

printf '%s' "$others" | jq -r '
  "# Known issues",
  "",
  if . == [] then "(none)" else
    (.[] |
      "## #\(.number) \(.title)",
      "",
      ((.body // "") | if length > 500 then .[0:500] + "…" else . end),
      "")
  end' >"$out/known-issues.md"
