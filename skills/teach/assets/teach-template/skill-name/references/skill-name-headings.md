# Heading checks

Apply only checks the project's guide calls for. Ignore heading examples
inside code blocks.

- If the guide requires one title, count the level 1 headings. Report a
  missing title even when the file is empty. For duplicates, give the line
  numbers of the extra headings.

- If the guide forbids skipped levels, check each move to a deeper level.
  Going from level 2 to level 4 skips level 3. Returning from level 4 to
  level 2 closes subsections and is valid.
