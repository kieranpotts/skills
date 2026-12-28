#!/usr/bin/env bash

#
# Validate a skill directory against the canonical Agent Skills spec and this
# repo's additional conventions.
#
# If installed, `skills-ref` checks front-matter, naming, and required fields.
# The repository's own checks always run.
#

set -euo pipefail

usage() {
  cat <<'EOF'
Usage: teach-validate.sh <skill_dir>

Validate a skill directory containing a SKILL.md.

Arguments:
  <skill_dir>   Path to a skill directory (must contain SKILL.md).

Exit codes:
  0   All available checks passed.
  1   One or more checks failed, or invalid invocation.
EOF
}

main() {
  local skill_dir="${1:-}"

  if [[ $# -ne 1 || -z "${skill_dir}" ]]; then
    usage >&2
    exit 1
  fi

  if [[ "${skill_dir}" == "-h" || "${skill_dir}" == "--help" ]]; then
    usage
    exit 0
  fi

  if [[ ! -d "${skill_dir}" ]]; then
    printf "Error: not a directory: %s\n" "${skill_dir}" >&2
    exit 1
  fi

  skill_dir="$(CDPATH='' cd -- "${skill_dir}" && pwd)"
  local skill_md="${skill_dir}/SKILL.md"

  if [[ ! -f "${skill_md}" ]]; then
    printf "Error: SKILL.md not found at %s\n" "${skill_md}" >&2
    exit 1
  fi

  local errors=0

  run_skills_ref "${skill_dir}" || errors=$(( errors + 1 ))
  run_repo_checks "${skill_dir}" "${skill_md}" || errors=$(( errors + 1 ))

  printf "\n"
  if (( errors > 0 )); then
    printf "Validation FAILED.\n" >&2
    exit 1
  fi
  printf "Validation PASSED.\n" >&2
}

run_skills_ref() {
  local skill_dir="$1"

  printf "== Canonical checks (skills-ref) ==\n" >&2

  if ! command -v skills-ref >/dev/null 2>&1; then
    printf "  skills-ref not installed — skipping canonical checks.\n" >&2
    printf "  Install with: pipx install skills-ref\n" >&2
    return 0
  fi

  if skills-ref validate "${skill_dir}"; then
    return 0
  fi
  return 1
}

# A shorter fence inside an example cannot close the enclosing block.
# Use the same parser for structure checks and language checks. Skip the
# front matter, where a YAML comment would look like a heading.
scan_markdown() {
  awk -v mode="$2" '
    # Find the first comment marker that is not quoted in a code span. A span
    # closes at the next run of backticks of the same length as its opening run.
    function comment_start(text,    pos, ticks, rest, offset) {
      pos = 1
      while (match(substr(text, pos), /`+|<!--/)) {
        pos += RSTART - 1
        if (substr(text, pos, 1) == "<") return pos
        ticks = RLENGTH
        pos += ticks
        offset = pos
        rest = substr(text, offset)
        while (match(rest, /`+/)) {
          offset += RSTART + RLENGTH - 1
          if (RLENGTH == ticks) { pos = offset; break }
          rest = substr(text, offset)
        }
      }
      return 0
    }
    NR == 1 && $0 == "---" { in_front_matter = 1; next }
    in_front_matter { if ($0 == "---") in_front_matter = 0; next }
    # Author notes must not supply missing sections or requirement levels.
    !width {
      while (comment || (start = comment_start($0))) {
        if (!comment) {
          prefix = substr($0, 1, start - 1)
          $0 = substr($0, start + 4)
          comment = 1
        }
        stop = index($0, "-->")
        if (!stop) { $0 = prefix; prefix = ""; break }
        $0 = prefix substr($0, stop + 3)
        comment = 0
      }
    }
    match($0, /^[[:space:]]*(```+|~~~+)/) {
      marker = substr($0, 1, RLENGTH)
      sub(/^[[:space:]]*/, "", marker)
      rest = substr($0, RLENGTH + 1)
      if (!width) {
        width = length(marker)
        char = substr(marker, 1, 1)
        sub(/^[[:space:]]*/, "", rest)
        sub(/[[:space:]].*$/, "", rest)
        if (mode == "languages") print (rest == "" ? "[missing language]" : rest)
      } else if (substr(marker, 1, 1) == char && length(marker) >= width &&
                 rest ~ /^[[:space:]]*$/) {
        width = 0
      }
      next
    }
    !width && mode == "prose" { print }
    END { if (width && mode == "languages") print "[unclosed fence]" }
  ' "$1"
}

strip_fences() {
  scan_markdown "$1" prose
}

section_names() {
  strip_fences "$1" | sed -nE '/^## +/ { s/^## +//; s/[[:space:]]+$//; p; }'
}

# Ignore horizontal rules outside the opening YAML block.
front_matter() {
  awk 'NR == 1 { if ($0 != "---") exit; next }
       /^---$/ { printf "%s", block; exit }
       { block = block $0 ORS }' "$1"
}

run_repo_checks() {
  local skill_dir="$1"
  local skill_md="$2"
  local failed=0

  printf "\n== Repo-specific checks ==\n" >&2

  # Sibling README.md is required (see the success criteria in teach/SKILL.md).
  if [[ -f "${skill_dir}/README.md" ]]; then
    printf "  [PASS] README.md present\n" >&2
    check_readme_sections "${skill_dir}/README.md" || failed=1
    check_fence_languages "${skill_dir}/README.md" || failed=1
  else
    printf "  [FAIL] Missing sibling README.md\n" >&2
    failed=1
  fi

  # Count the final line even if it has no trailing newline.
  local line_count
  line_count=$(awk 'END {print NR}' "${skill_md}")
  if (( line_count <= 500 )); then
    printf "  [PASS] SKILL.md is %d lines (<= 500)\n" "${line_count}" >&2
  else
    printf "  [FAIL] SKILL.md is %d lines (exceeds 500-line limit)\n" "${line_count}" >&2
    failed=1
  fi

  local found
  found="$(section_names "${skill_md}")"
  if grep -qxE 'Step-by-step instructions|Rules' <<<"${found}"; then
    printf "  [PASS] Has '## Step-by-step instructions' and/or '## Rules'\n" >&2
  else
    printf "  [FAIL] Missing both '## Step-by-step instructions' and '## Rules'\n" >&2
    failed=1
  fi

  if grep -qxF 'Success criteria' <<<"${found}"; then
    printf "  [PASS] Has '## Success criteria' section\n" >&2
  else
    printf "  [FAIL] Missing '## Success criteria' section\n" >&2
    failed=1
  fi

  if grep -qxF 'Parameters' <<<"${found}"; then
    printf "  [PASS] Has '## Parameters' section\n" >&2
  else
    printf "  [FAIL] Missing '## Parameters' section\n" >&2
    failed=1
  fi

  # Check all four fields even when skills-ref is unavailable.
  local fm_field front
  front="$(front_matter "${skill_md}")"
  for fm_field in name description license compatibility; do
    if grep -qE "^${fm_field}:[[:space:]]*[^[:space:]]" <<<"${front}"; then
      printf "  [PASS] Front-matter declares '%s'\n" "${fm_field}" >&2
    else
      printf "  [FAIL] Front-matter is missing '%s'\n" "${fm_field}" >&2
      failed=1
    fi
  done

  # Check the name even when skills-ref is unavailable.
  local name
  name="$(front_matter "${skill_md}" | sed -nE 's/^name:[[:space:]]*//p' | head -1)"
  name="$(sed -E "s/[[:space:]]+#.*$//; s/[[:space:]]+$//; s/^['\"]|['\"]$//g" <<<"${name}")"
  if [[ "${name}" != "${skill_dir##*/}" ]]; then
    printf "  [FAIL] Skill name '%s' must match directory '%s'\n" \
      "${name}" "${skill_dir##*/}" >&2
    failed=1
  fi

  # The body should open with a level 1 heading matching the skill name in
  # sentence case, hyphens replaced by spaces — 'review-docs' -> 'Review docs'.
  # Advisory only: this derivation is wrong for acronyms ('APT'), all-caps
  # headings ('RFC'), and correctly-hyphenated compounds ('cross-references'),
  # so a mismatch here is not necessarily a defect — read the actual heading
  # before assuming it needs changing.
  local expected_h1 actual_h1
  expected_h1="$(tr '-' ' ' <<<"${name}")"
  expected_h1="${expected_h1^}"
  actual_h1="$(strip_fences "${skill_md}" | sed -nE 's/^# +//p' | head -1)"
  if [[ "${actual_h1}" == "${expected_h1}" ]]; then
    printf "  [PASS] H1 matches the skill name ('%s')\n" "${expected_h1}" >&2
  else
    printf "  [WARN] H1 is '%s'; expected '%s'\n" "${actual_h1}" "${expected_h1}" >&2
  fi

  # Sections must appear in the canonical template order, with no headings
  # outside that set. This subsumes the rule that '## Parameters' and
  # '## Success criteria' lead the body.
  local canonical unknown
  canonical="$(printf '%s\n' \
    'Parameters' \
    'Success criteria' \
    'Step-by-step instructions' \
    'Rules' \
    'Edge cases' \
    'Examples' \
    'Assets' \
    'References')"

  unknown="$(grep -vxF -f <(printf '%s\n' "${canonical}") <<<"${found}" || true)"
  if [[ -n "${unknown}" ]]; then
    printf "  [FAIL] SKILL.md has unrecognized section(s): %s\n" \
      "$(tr '\n' '/' <<<"${unknown}")" >&2
    failed=1
  elif [[ "${found}" == "$(grep -xF -f <(printf '%s\n' "${found}") <<<"${canonical}")" ]]; then
    printf "  [PASS] SKILL.md sections are in canonical order\n" >&2
  else
    printf "  [FAIL] SKILL.md sections are out of order: %s\n" \
      "$(tr '\n' '/' <<<"${found}")" >&2
    failed=1
  fi

  # There must be no separate output section — it is absorbed by the
  # success criteria. Capture the prose first: `grep -q` exits at a match, and in
  # a pipeline that would kill the writer, which pipefail reports as no match.
  local prose
  prose="$(strip_fences "${skill_md}")"
  if grep -qE '^## +Output\b|^\*\*Output\*\*:' <<<"${prose}"; then
    printf "  [FAIL] Has an output section; fold it into '## Success criteria'\n" >&2
    failed=1
  else
    printf "  [PASS] No separate output section\n" >&2
  fi

  # Inline bold is reserved for the '## Parameters' leads. Flag bold-lead
  # bullets appearing anywhere after the success criteria heading.
  local bold_after
  bold_after="$(strip_fences "${skill_md}" \
    | awk '/^## +Success criteria/{f=1} f && /^- +\*\*/{c++} END{print c+0}')"
  if [ "${bold_after}" -eq 0 ]; then
    printf "  [PASS] No bold bullet labels after '## Parameters'\n" >&2
  else
    printf "  [FAIL] %d bold-lead bullet(s) after '## Success criteria'\n" "${bold_after}" >&2
    printf "         Rules, criteria, edge cases, and examples are plain prose\n" >&2
    failed=1
  fi

  check_parameters "${skill_md}" || failed=1
  check_requirements "${skill_md}" || failed=1

  # Step-by-step instructions are all expected to be followed, so they
  # generally carry no requirement level. Advisory only: a step may
  # legitimately quote a keyword, eg. one that edits another document's rules.
  local step_keywords

  # The backticks in the pattern are literal: a keyword quoted as code is not
  # a requirement level.
  # shellcheck disable=SC2016
  step_keywords="$(strip_fences "${skill_md}" | awk '
      /^## +Step-by-step instructions[[:space:]]*$/ { in_section = 1; next }
      /^## +/ { in_section = 0; next }
      in_section
    ' | grep -cE '(^|[^A-Za-z`])(MUST|SHOULD|REQUIRED|RECOMMENDED|OPTIONAL|MAY)([^A-Za-z`]|$)' || true)"
  if [[ "${step_keywords}" -eq 0 ]]; then
    printf "  [PASS] Step-by-step instructions carry no RFC 2119 keywords\n" >&2
  else
    printf "  [WARN] %d line(s) of step-by-step instructions carry an RFC 2119 keyword\n" \
      "${step_keywords}" >&2
    printf "         Steps are all expected to be followed; move hard constraints to '## Rules'\n" >&2
  fi

  check_compatibility_tools "${skill_md}"
  check_bundled_resources "${skill_dir}" "${skill_md}" || failed=1
  check_fence_languages "${skill_md}" || failed=1

  return "${failed}"
}

# The first paragraph of '## Parameters' declares the interactivity mode, using
# the wording in the skill template. More sentences may follow it. Each
# parameter is labeled either REQUIRED or OPTIONAL, with no other qualifiers.
check_parameters() {
  if strip_fences "$1" | awk '
    function finish_block() {
      if (block == "") return
      if (!preamble) {
        preamble = 1
        if (index(block " ", interactive " ") != 1 &&
            index(block " ", unattended " ") != 1) {
          print "  [FAIL] Parameters must open with a preamble from the skill template"
          failed = 1
        }
      } else if (block ~ /^- / &&
                 block !~ /^- \*\*[^*]+ \((REQUIRED|OPTIONAL)\)\*\* — [^ ]/) {
        printf "  [FAIL] Parameter must look like \"- **Name (REQUIRED)** — …\": %.80s\n", block
        failed = 1
      }
      block = ""
    }
    BEGIN {
      lead = "Infer the inputs from the conversation, working directory, and environment. "
      interactive = lead "Ask the user if a required input is missing or ambiguous."
      unattended = lead "Do not prompt the user. If a required input is missing or ambiguous, stop and report what you need."
    }
    /^## +/ {
      finish_block()
      in_section = /^## +Parameters[[:space:]]*$/
      next
    }
    !in_section { next }
    /^[[:space:]]*$/ { finish_block(); next }
    /^- / { finish_block() }
    { sub(/^[[:space:]]+/, ""); block = (block == "" ? $0 : block " " $0) }
    END { finish_block(); exit failed }
  ' >&2; then
    printf "  [PASS] Parameters use a template preamble and valid labels\n" >&2
  else
    return 1
  fi
}

# Fold continuation lines into their bullet. A keyword in the following
# heading or in a different rule cannot satisfy the current item.
check_requirements() {
  if strip_fences "$1" | awk '
    function finish_item() {
      if (item != "" && item !~ /(^|[^A-Za-z])(MUST|SHOULD|REQUIRED|RECOMMENDED|OPTIONAL|MAY)([^A-Za-z]|$)/) {
        printf "  [FAIL] Missing requirement level in %s: %.80s\n", section, item
        failed = 1
      }
      item = ""
    }
    function finish_section() {
      finish_item()
      if (section && !count) {
        printf "  [FAIL] %s needs at least one bullet\n", section
        failed = 1
      }
      count = 0
    }
    /^## +/ {
      finish_section()
      section = /^## +(Rules|Success criteria)[[:space:]]*$/ ? $0 : ""
      next
    }
    !section { next }
    /^### +/ { finish_item(); next }
    /^- / { finish_item(); item = $0; count++; next }
    item != "" { item = item " " $0 }
    END { finish_section(); exit failed }
  ' >&2; then
    printf "  [PASS] Every rule and criterion carries a requirement level\n" >&2
  else
    return 1
  fi
}

# Use a language identifier even for plain text, for which the convention is
# `plaintext` rather than `text`.
check_fence_languages() {
  local file="$1"
  local known=" sh bash zsh shell plaintext md markdown mermaid json \
    yaml yml toml xml html css scss less js jsx ts tsx json5 python py rust \
    rs go java c cpp csharp cs ruby rb php kotlin kt swift sql graphql gql \
    diff patch dockerfile makefile ini adoc asciidoc "
  local unknown

  unknown="$(scan_markdown "${file}" languages |
    awk -v known="${known}" 'index(known, " " $0 " ") == 0' | sort -u)"

  if [[ -z "${unknown}" ]]; then
    printf "  [PASS] Fenced code blocks use known languages\n" >&2
    return 0
  else
    printf "  [FAIL] Invalid code fence(s) in %s: %s\n" \
      "$(basename "${file}")" "$(tr '\n' ' ' <<<"${unknown}")" >&2
    printf "         Check the language identifier and closing fence\n" >&2
    return 1
  fi
}

# 'compatibility' names the agent tools a skill needs. External commands are
# not agent tools: they belong in a parenthetical after Bash, eg.
# 'Bash (git diff)'. Advisory for now — some skills still name a bare command.
check_compatibility_tools() {
  local skill_md="$1"
  local allowed=" Agent Bash Edit Glob Grep Read WebFetch WebSearch Write "
  local compat tool unknown=""

  # Capture the value, following YAML folded-scalar continuation lines.
  compat="$(front_matter "${skill_md}" | awk '
      /^compatibility:/ {
        v = $0
        sub(/^compatibility:[[:space:]]*/, "", v)
        if (v == ">-" || v == ">" || v == "|" || v == "|-") v = ""
        grab = 1
        next
      }
      grab && /^[[:space:]]+[^[:space:]]/ {
        line = $0
        sub(/^[[:space:]]+/, "", line)
        v = (v == "" ? line : v " " line)
        next
      }
      grab { grab = 0 }
      END { print v }
    ')"

  # Drop the 'requires' lead and any parenthetical qualifiers, then split.
  compat="${compat/#requires/}"
  compat="$(sed -E 's/\([^)]*\)//g; s/ (or|and) /, /g' <<<"${compat}")"

  while IFS= read -r tool; do
    [[ -z "${tool}" ]] && continue
    [[ "${allowed}" == *" ${tool} "* ]] || unknown+=" ${tool}"
  done < <(tr ',' '\n' <<<"${compat}" | sed -E 's/^[[:space:]]+//; s/[[:space:]]+$//')

  if [[ -z "${unknown}" ]]; then
    printf "  [PASS] 'compatibility' names known agent tools\n" >&2
  else
    printf "  [WARN] 'compatibility' names non-tool value(s):%s\n" "${unknown}" >&2
    printf "         Put external commands in a parenthetical, eg. 'Bash (git diff)'\n" >&2
  fi
}

# Bundled resources under assets/, references/, and scripts/ are merged into
# one shared directory per agent when a skill is compiled for flat-file
# targets such as Copilot and Cursor. Two skills shipping the same path there
# collide, the second silently overwriting the first. So every immediate
# child of those directories must be namespaced to the skill — either a
# directory named after it, or a name prefixed with it.
#
# Each immediate child must also be reachable from SKILL.md, carrying the
# condition under which the agent loads or runs it. Nesting below that level
# is the skill's own business; only the entry point needs naming.
check_bundled_resources() {
  local skill_dir="$1"
  local skill_md="$2"
  local failed=0
  local name subdir child base found_any=0

  name="$(basename "${skill_dir}")"

  for subdir in assets references scripts; do
    [[ -d "${skill_dir}/${subdir}" ]] || continue
    for child in "${skill_dir}/${subdir}"/*; do
      [[ -e "${child}" ]] || continue
      base="$(basename "${child}")"
      found_any=1

      if [[ "${base}" != "${name}" && "${base}" != "${name}"[.-]* ]]; then
        printf "  [FAIL] %s/%s must use '%s' as its name or start with '%s-' or '%s.'\n" \
          "${subdir}" "${base}" "${name}" "${name}" "${name}" >&2
        failed=1
      fi

      # Match on the path, not the bare name. A directory named after the
      # skill would otherwise match trivially, the skill's own name being
      # all over its SKILL.md.
      if ! awk -v path="${subdir}/${base}" '
        {
          while ((pos = index($0, path))) {
            before = substr($0, 1, pos - 1)
            $0 = substr($0, pos + length(path))
            if (before !~ /[[:alnum:]_.-]$/ && $0 !~ /^[[:alnum:]_.-]/) found = 1
          }
        }
        END { exit !found }
      ' "${skill_md}"; then
        printf "  [FAIL] %s/%s is not referenced from SKILL.md\n" \
          "${subdir}" "${base}" >&2
        failed=1
      fi
    done
  done

  if (( found_any == 0 )); then
    printf "  [PASS] No bundled resources to check\n" >&2
  elif (( failed == 0 )); then
    printf "  [PASS] Bundled resources are namespaced and referenced\n" >&2
  fi

  return "${failed}"
}

# The human-facing README.md carries a fixed set of sections, in a fixed
# order. 'Interactivity', 'How to invoke', 'Outcomes', and 'Recommended
# models' are required — every skill has an interactivity mode, an invocation,
# an outcome, and a model class. 'Examples', 'Suggested workflows', 'Related
# skills', and 'References' are contingent on the skill, so they are optional,
# but must sit in their canonical positions when present.
check_readme_sections() {
  local readme="$1"
  local failed=0
  local canonical section found

  canonical="$(printf '%s\n' \
    'Interactivity' \
    'How to invoke' \
    'Outcomes' \
    'Examples' \
    'Recommended models' \
    'Suggested workflows' \
    'Related skills' \
    'References')"

  found="$(section_names "${readme}")"

  for section in 'Interactivity' 'How to invoke' 'Outcomes' 'Recommended models'; do
    if grep -qxF "${section}" <<<"${found}"; then
      printf "  [PASS] README.md has '## %s'\n" "${section}" >&2
    else
      printf "  [FAIL] README.md is missing '## %s'\n" "${section}" >&2
      failed=1
    fi
  done

  # Every section must be a known one, and the sections that are present must
  # appear in canonical order. Filtering the canonical list down to what was
  # found gives the expected order to compare against.
  local unknown
  unknown="$(grep -vxF -f <(printf '%s\n' "${canonical}") <<<"${found}" || true)"
  if [[ -n "${unknown}" ]]; then
    printf "  [FAIL] README.md has unrecognized section(s): %s\n" \
      "$(tr '\n' '/' <<<"${unknown}")" >&2
    failed=1
  elif [[ "${found}" == "$(grep -xF -f <(printf '%s\n' "${found}") <<<"${canonical}")" ]]; then
    printf "  [PASS] README.md sections are in canonical order\n" >&2
  else
    printf "  [FAIL] README.md sections are out of order: %s\n" \
      "$(tr '\n' '/' <<<"${found}")" >&2
    failed=1
  fi

  return "${failed}"
}

main "$@"
