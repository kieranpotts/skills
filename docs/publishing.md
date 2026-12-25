# Publishing to skills.sh

[skills.sh](https://www.skills.sh/) is a public directory and leaderboard for
agent skills, backed by the [`vercel-labs/skills`](https://github.com/vercel-labs/skills)
package.

There is no submission form. A repository appears on the skills.sh leaderboard
as soon as someone installs a skill from it using `npx skills add`, which sends
anonymous telemetry.

## Requirements

- The repository must be public on GitHub.

- The `skills` CLI must be able to find each skill. It looks for a `SKILL.md`
  at the root or a `skills/` directory that follows the
  [Agent Skills](https://agentskills.io/) conventions.

- Each `SKILL.md` needs YAML front matter with at least `name` (lowercase,
  hyphens) and `description`.

The CLI installs from the repository's default branch, `latest/release`. New and
changed skills on `latest/dev` reach users only after the next
[release](./releasing.md).

Run this command to check which skills the CLI can find in the latest release.

```sh
npx skills add kieranpotts/skills --list
```

`--list` previews what would be installed. If a skill is missing, the cause is
almost always a `SKILL.md` front-matter mismatch.

## skills.sh.json

The `skills.sh.json` file at the repository root sets the order and grouping of
skills on the skills.sh directory page. Without it, skills appear in a single
ungrouped list.

```json
{
  "$schema": "https://skills.sh/schemas/skills.sh.schema.json",
  "notGrouped": "bottom",
  "groupings": [
    {
      "title": "Group title",
      "description": "Group description.",
      "skills": ["skill-a", "skill-b"]
    }
  ]
}
```

- `notGrouped`. Where skills not assigned to any group appear. The value
  `"bottom"` pushes them below the defined groups.

- `groupings`. Ordered list of display groups, each with a `title`,
  `description`, and array of skill `name` values matching the `name` field in
  each `SKILL.md` file's front matter.
