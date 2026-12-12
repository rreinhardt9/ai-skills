#!/usr/bin/env bash
# Appends a friction report to ~/.local/share/skill-friction/<skill>.md and
# keeps INDEX.md pointed at every skill with an open report.
#
# Usage: report_friction.sh --skill NAME --category CAT --cost COST \
#   --summary TEXT --context TEXT --workaround TEXT [--suggested-fix TEXT]

set -euo pipefail

# Keep these two lists in sync with the Fields section in ../SKILL.md.
categories="ambiguous-instruction missing-step wrong-assumption tool-gap contradicts-context too-rigid unclear-trigger too-verbose buried-info other"
costs="blocked workaround cosmetic"

skill="" category="" cost="" summary="" context="" workaround="" suggested_fix=""

while [ $# -gt 0 ]; do
  case "$1" in
    --skill) skill="$2"; shift 2 ;;
    --category) category="$2"; shift 2 ;;
    --cost) cost="$2"; shift 2 ;;
    --summary) summary="$2"; shift 2 ;;
    --context) context="$2"; shift 2 ;;
    --workaround) workaround="$2"; shift 2 ;;
    --suggested-fix) suggested_fix="$2"; shift 2 ;;
    *) echo "Unknown flag: $1" >&2; exit 1 ;;
  esac
done

for name in skill category cost summary context workaround; do
  if [ -z "${!name}" ]; then
    echo "Missing required flag: --$name" >&2
    exit 1
  fi
done

contains() {
  local needle="$1" haystack="$2" word
  for word in $haystack; do [ "$word" = "$needle" ] && return 0; done
  return 1
}

contains "$category" "$categories" || { echo "--category must be one of: $categories" >&2; exit 1; }
contains "$cost" "$costs" || { echo "--cost must be one of: $costs" >&2; exit 1; }
[[ "$skill" =~ ^[a-zA-Z0-9_-]+$ ]] || { echo "--skill must contain only letters, numbers, hyphens, and underscores" >&2; exit 1; }

dir="$HOME/.local/share/skill-friction"
mkdir -p "$dir"
file="$dir/$skill.md"
index="$dir/INDEX.md"
today=$(date +%Y-%m-%d)

entry() {
  printf '## %s\n- category: %s\n- cost: %s\n- summary: %s\n- context: %s\n- workaround: %s\n' \
    "$today" "$category" "$cost" "$summary" "$context" "$workaround"
  [ -n "$suggested_fix" ] && printf -- '- suggested_fix: %s\n' "$suggested_fix"
  return 0
}

entry_text=$(entry) || { echo "Failed to build entry text" >&2; exit 1; }

if [ -f "$file" ]; then
  # Fresh friction reopens a file a prior review had marked resolved.
  content=$(cat "$file")
  content="${content/status: resolved/status: open}"
  printf '%s\n\n%s\n' "$content" "$entry_text" > "$file"
else
  printf -- '---\nskill: %s\nstatus: open\n---\n\n%s\n' "$skill" "$entry_text" > "$file"
fi

count=$(grep -c '^## ' "$file")
noun="reports"; [ "$count" -eq 1 ] && noun="report"
line="- [$skill]($skill.md) — $count $noun, last $today"

filtered=""
[ -f "$index" ] && filtered=$(grep -Fv "[$skill](" "$index" || true)
if [ -n "$filtered" ]; then
  printf '%s\n%s\n' "$filtered" "$line" > "$index"
else
  printf '%s\n' "$line" > "$index"
fi

echo "Logged friction report for $skill ($count total, status: open)."
