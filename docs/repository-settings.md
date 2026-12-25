# Repository settings

This repository defines its GitHub settings in `.github/settings.yml`. The
"Apply Settings" workflow applies them on each push to the default branch.

## Setting up the admin token

The workflow needs a token with admin-level access. GitHub's built-in
`GITHUB_TOKEN` lacks the `Administration` scope needed to change repository
settings.

1.  Create a fine-grained personal access token in a GitHub account associated
    with a code owner of this repository. Set the following scopes:

    - **Administration**: write

    - **Contents**: read

    - Write access to whichever sections are defined in `settings.yml`, eg.
      **Issues** (for labels, milestones), **Environments**, **Pages**,
      **Actions**, **Actions variables**, **Repository hooks**, **Secrets**,
      **Dependabot secrets**, **Codespaces secrets**, **Repository custom properties**,
      **Secret scanning alerts**. Grant only what the file actually uses.

2.  Add the token as a repository secret named `ADMIN_TOKEN`.

3.  Trigger the workflow and confirm it applies cleanly.

Until you add the secret, each workflow run reports an error.
