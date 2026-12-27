#!/usr/bin/env bash

# This is a template for a script to bundle with a new skill.
set -euo pipefail

if [[ $# -ne 1 ]]; then
  printf 'Usage: %s <file>\n' "${0##*/}" >&2
  exit 2
fi

if [[ ! -f $1 || ! -r $1 ]]; then
  printf 'Expected a readable file: %s\n' "$1" >&2
  exit 1
fi

wc -l < "$1"
