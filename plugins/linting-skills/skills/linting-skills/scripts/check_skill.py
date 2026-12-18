#!/usr/bin/env python3
"""Mechanical checks for a Claude Agent Skill, against Anthropic's published
skill-authoring best practices. Judgment calls (description quality,
conciseness, degrees-of-freedom matching) are out of scope on purpose -
those need a read, not a regex. See references/checklist.md for those.

Usage: python3 check_skill.py <skill-dir>
"""
import re
import sys
from pathlib import Path

MAX_NAME_LEN = 64
MAX_DESCRIPTION_LEN = 1024
MAX_BODY_LINES = 500
LONG_REFERENCE_LINES = 100
RESERVED_WORDS = ("anthropic", "claude")
VAGUE_STEMS = {
    "doc", "doc1", "doc2", "file", "file1", "file2", "notes", "misc",
    "temp", "stuff", "helper", "helpers", "utils", "util", "tools", "tool",
    "data", "documents",
}
PRONOUN_PATTERN = re.compile(r"\b(I'm|I'll|I|We're|We'll|We|Our|You're|You|Your)\b", re.IGNORECASE)
WINDOWS_PATH_PATTERN = re.compile(r"[A-Za-z0-9_]+\\[A-Za-z0-9_]+\.(md|py|rb|js|ts|json)")
MD_LINK_PATTERN = re.compile(r"\[[^\]]+\]\(([^)\s]+\.md)\)")
TOC_HEADING_PATTERN = re.compile(r"^#+\s*(table of )?contents\b", re.IGNORECASE)

FAIL, WARN, OK = "FAIL", "WARN", "OK "


def report(results, level, check, message):
    results.append((level, check, message))


def parse_frontmatter(text):
    """Returns (fields dict, body str, error str or None). Only handles
    simple `key: value` scalars - good enough for name/description, which
    are the only fields these checks validate."""
    if not text.startswith("---"):
        return {}, text, "No YAML frontmatter found (file must start with '---')."
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text, "Frontmatter opened with '---' but never closed."
    frontmatter_text, body = parts[1], parts[2]
    fields = {}
    for line in frontmatter_text.splitlines():
        match = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):\s*(.*)$", line)
        if match:
            key, value = match.groups()
            fields[key] = value.strip().strip('"').strip("'")
    return fields, body, None


def check_frontmatter(fields, error, skill_dir, results):
    if error:
        report(results, FAIL, "frontmatter", error)
        return

    name = fields.get("name")
    if not name:
        report(results, FAIL, "frontmatter.name", "Missing 'name' field.")
    else:
        if name != skill_dir.name:
            report(results, FAIL, "frontmatter.name",
                   f"name '{name}' does not match folder name '{skill_dir.name}'. "
                   "The spec requires them to match.")
        if len(name) > MAX_NAME_LEN:
            report(results, FAIL, "frontmatter.name",
                   f"'{name}' is {len(name)} chars, over the {MAX_NAME_LEN} limit.")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
            report(results, FAIL, "frontmatter.name",
                   f"'{name}' must be lowercase letters, numbers, and hyphens only.")
        for word in RESERVED_WORDS:
            if word in name.lower():
                report(results, FAIL, "frontmatter.name",
                       f"'{name}' contains the reserved word '{word}'.")

    description = fields.get("description")
    if not description:
        report(results, FAIL, "frontmatter.description", "Missing or empty 'description' field.")
    else:
        if len(description) > MAX_DESCRIPTION_LEN:
            report(results, FAIL, "frontmatter.description",
                   f"description is {len(description)} chars, over the {MAX_DESCRIPTION_LEN} limit.")
        if "<" in description and ">" in description:
            report(results, WARN, "frontmatter.description",
                   "description may contain an XML/HTML tag, which the spec disallows.")
        pronouns = sorted(set(PRONOUN_PATTERN.findall(description)))
        if pronouns:
            report(results, WARN, "frontmatter.description",
                   f"found first/second-person pronoun(s) {pronouns} - best practice is "
                   "third person ('Processes X', not 'I can help with X').")
        if len(description) < 40:
            report(results, WARN, "frontmatter.description",
                   f"only {len(description)} chars - likely too short to carry both "
                   "what the skill does and when to use it.")

    if not name and not description:
        report(results, FAIL, "frontmatter",
               f"Available top-level fields found: {sorted(fields.keys()) or 'none'}.")
    elif name and description:
        report(results, OK, "frontmatter", f"name '{name}', description {len(description)} chars.")


def check_body_length(body, results):
    line_count = len(body.splitlines())
    if line_count > MAX_BODY_LINES:
        report(results, WARN, "body.length",
                f"SKILL.md body is {line_count} lines, over the {MAX_BODY_LINES}-line "
                "guideline. Split detail into a linked reference file.")
    else:
        report(results, OK, "body.length", f"{line_count} lines.")


def check_windows_paths(body, results):
    matches = [(i + 1, m.group(0)) for i, line in enumerate(body.splitlines())
               for m in WINDOWS_PATH_PATTERN.finditer(line)]
    if matches:
        locations = ", ".join(f"line {ln} ({path})" for ln, path in matches)
        report(results, WARN, "paths.separator",
               f"Windows-style backslash path(s) found: {locations}. Use forward slashes.")
    else:
        report(results, OK, "paths.separator", "no backslash paths found.")


def check_references(body, skill_dir, results):
    linked_files = list(dict.fromkeys(MD_LINK_PATTERN.findall(body)))
    if not linked_files:
        report(results, OK, "references", "no linked reference files.")
        return

    issues_before = len(results)
    for rel_path in linked_files:
        ref_path = (skill_dir / rel_path).resolve()
        if not ref_path.exists():
            report(results, FAIL, "references.exists",
                   f"SKILL.md links to '{rel_path}', which does not exist.")
            continue

        stem = ref_path.stem.lower()
        if stem in VAGUE_STEMS:
            report(results, WARN, "references.naming",
                   f"'{rel_path}' has a generic name - use something that names its content, "
                   "e.g. 'form_validation_rules.md' instead of 'notes.md'.")

        ref_text = ref_path.read_text(errors="replace")
        ref_line_count = len(ref_text.splitlines())

        further_links = [p for p in MD_LINK_PATTERN.findall(ref_text) if p != "SKILL.md"]
        if further_links:
            report(results, WARN, "references.nesting",
                   f"'{rel_path}' links to further local file(s) {further_links} - this is a "
                   "second hop from SKILL.md. Keep references one level deep; link all of "
                   "them directly from SKILL.md instead.")

        if ref_line_count > LONG_REFERENCE_LINES:
            has_toc = any(TOC_HEADING_PATTERN.match(line)
                          for line in ref_text.splitlines()[:15])
            if not has_toc:
                report(results, WARN, "references.toc",
                       f"'{rel_path}' is {ref_line_count} lines with no table-of-contents "
                       "heading in its first 15 lines. Partial reads won't show its full scope.")

    if len(results) == issues_before:
        report(results, OK, "references", f"{len(linked_files)} linked file(s) checked, no issues.")


def main():
    if len(sys.argv) != 2:
        print(f"Usage: python3 {sys.argv[0]} <skill-dir>", file=sys.stderr)
        sys.exit(1)

    skill_dir = Path(sys.argv[1]).resolve()
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        print(f"No SKILL.md found at '{skill_md}'. Checked for exactly this path - "
              "pass the skill's directory, not a parent or a different filename.",
              file=sys.stderr)
        sys.exit(1)

    text = skill_md.read_text(errors="replace")
    fields, body, fm_error = parse_frontmatter(text)

    results = []
    check_frontmatter(fields, fm_error, skill_dir, results)
    check_body_length(body, results)
    check_windows_paths(body, results)
    check_references(body, skill_dir, results)

    fails = [r for r in results if r[0] == FAIL]
    warns = [r for r in results if r[0] == WARN]

    print(f"Mechanical check: {skill_dir.name}")
    print(f"{len(fails)} FAIL, {len(warns)} WARN, {len(results) - len(fails) - len(warns)} OK\n")
    for level, check, message in results:
        print(f"[{level}] {check}: {message}")

    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
