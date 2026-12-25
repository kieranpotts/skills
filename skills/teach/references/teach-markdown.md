# Markdown conventions

Read this guide before writing or editing Markdown in a skill, including
`SKILL.md`, the readme, and any bundled references and assets.

This guide covers a subset of the rules in
[TS-27 Markdown](https://kieranpotts.com/standards/027/AGENTS.md).
Interpret capitalized requirement keywords as defined in IETF RFC 2119.

## Markdown dialects

- Target [CommonMark](https://commonmark.org/).

- You MAY use [GitHub Flavored Markdown](https://github.github.com/gfm/)
  extensions, such as tables and task lists, sparingly and only when the
  target platform supports them.

- Use the `.md` extension.

- `SKILL.md` files MUST have a YAML front-matter block. The opening `---` MUST
  be the first line of the file. Other Markdown files MAY include YAML front
  matter only if a specific tool requires it.

## Headings

- Use ATX headings (`#`), never setext underlines. Put one space after the
  number signs. Leave a blank line before and after each heading.

- Use a single level 1 heading as the document title.

- Increase heading levels one step at a time. Never skip a level.

- Give each heading unique, descriptive text. Keep it on one line.

- Use sentence case. Preserve the spelling of proper names and acronyms.

## Lists

- Start each unordered list item with a hyphen followed by one space.

- Align nested items and continuation blocks with the first character of the
  parent item's text. Use the same indentation for fenced code blocks.

- Leave a blank line between items written as full sentences. You may omit
  blank lines between short items.

- Number short, stable ordered lists sequentially (`1.`, `2.`, `3.`, etc.).
  Readers should be able to follow the sequence in plain text without relying
  on the renderer to supply numbers.

## Example requests

Use a separate block quote for each request in the readme. Prefix each line
with `>` and a space. Keep the marker on blank lines inside a single request.
Leave an unquoted blank line between requests.

## Code

- Use single backticks for inline code. Use double backticks when the code
  itself contains a backtick.

- Use fenced code blocks with a language identifier, or `plaintext` where none
  applies.

- When showing a fenced block inside another, use a longer outer fence.
  For example, wrap a triple-backtick example in four backticks.

## Tables

- Put a pipe at the start and end of each row, and keep each row on one source
  line.

- Escape a literal pipe in a cell as `\|`, including inside inline code.

## Inline content

- Apply emphasis to words or short phrases, not whole paragraphs.
  Use underscores for italics and double asterisks for bold.

- Enclose placeholders in angle brackets in code and square brackets in prose.

- Use a hard line break only when it affects meaning, as in an address. End the
  line with a backslash. Avoid two trailing spaces because
  formatters can strip them.

- Follow the collection's line wrapping conventions. If none are specified,
  wrap prose at 80 characters. Keep links, code spans, and emphasized text on
  one line.

## Links

- Use descriptive link text. Enclose bare URLs in angle brackets.

- Use explicit file paths, including file extensions. Minimize parent
  directory traversal.

- Resolve relative links from the document containing them. When adapting a
  template, check each destination from the finished skill directory.

- Encode spaces in link destinations as `%20`.

- Verify links to headings whenever you rename a heading.

- Provide alternative text for every image.
