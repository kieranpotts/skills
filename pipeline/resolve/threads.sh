#!/bin/sh
# threads.sh — list, reply to, and resolve GitHub pull request review
# threads. This GitHub-only script requires an authenticated `gh` CLI.
#
# Usage:
#   threads.sh list <pr-number>
#   threads.sh reply <thread-id> <body-file>
#   threads.sh resolve <thread-id>
#
# `list` prints one JSON object per unresolved thread, with the keys id, path,
# startLine, line, originalLine, isOutdated, url, author, and body. The last
# three fields describe the first comment. startLine is null for a single-line
# comment. line can be null for an outdated thread or one about a whole file.
# Exits 0 on success, 1 on failure, 2 on bad usage.

set -eu

usage() {
  sed -n '2,/^$/p' "$0" | sed 's/^# \{0,1\}//' >&2
  exit 2
}

die() {
  printf 'threads: %s\n' "$*" >&2
  exit 1
}

command -v gh >/dev/null 2>&1 || die "the gh CLI is not installed"

cmd=${1:-}
[ -n "$cmd" ] || usage
shift

case $cmd in
list)
  [ $# -eq 1 ] || usage
  case $1 in
  '' | *[!0-9]*) die "pull request number must be numeric: $1" ;;
  esac
  repo=$(gh repo view --json owner,name --jq '.owner.login + "/" + .name') ||
    die "cannot determine the repository from the current directory"
  owner=${repo%%/*}
  name=${repo#*/}
  # shellcheck disable=SC2016  # $-variables belong to GraphQL, not the shell.
  gh api graphql --paginate \
    -F owner="$owner" -F name="$name" -F number="$1" \
    -f query='
      query($owner:String!, $name:String!, $number:Int!, $endCursor:String) {
        repository(owner:$owner, name:$name) {
          pullRequest(number:$number) {
            reviewThreads(first:100, after:$endCursor) {
              pageInfo { hasNextPage endCursor }
              nodes {
                id isResolved isOutdated path startLine line originalLine
                comments(first:1) { nodes { url body author { login } } }
              }
            }
          }
        }
      }' \
    --jq '.data.repository.pullRequest.reviewThreads.nodes[]
      | select(.isResolved == false)
      | {id, path, startLine, line, originalLine, isOutdated,
         url: .comments.nodes[0].url,
         author: .comments.nodes[0].author.login,
         body: .comments.nodes[0].body}' ||
    die "could not list threads for pull request $1"
  ;;
reply)
  [ $# -eq 2 ] || usage
  [ -f "$2" ] || die "body file not found: $2"
  # shellcheck disable=SC2016
  url=$(gh api graphql -F threadId="$1" -F body=@"$2" -f query='
    mutation($threadId:ID!, $body:String!) {
      addPullRequestReviewThreadReply(
        input:{pullRequestReviewThreadId:$threadId, body:$body}) {
        comment { url }
      }
    }' --jq '.data.addPullRequestReviewThreadReply.comment.url // empty') ||
    die "could not reply to thread $1"
  # GitHub accepts a blank body without an error, but posts no reply.
  [ -n "$url" ] || die "no reply was posted to thread $1; is $2 blank?"
  printf '%s\n' "$url"
  ;;
resolve)
  [ $# -eq 1 ] || usage
  # shellcheck disable=SC2016
  gh api graphql -F threadId="$1" -f query='
    mutation($threadId:ID!) {
      resolveReviewThread(input:{threadId:$threadId}) {
        thread { isResolved }
      }
    }' --jq '.data.resolveReviewThread.thread.isResolved' ||
    die "could not resolve thread $1"
  ;;
*)
  usage
  ;;
esac
