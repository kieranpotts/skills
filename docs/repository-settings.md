# Repository settings

This repository defines its GitHub settings in `.github/settings.yml`. The
"Apply GitHub Settings as Code" workflow applies them on each push to
`latest/dev` that changes the file. You do not need to make a release.

GitHub runs scheduled workflows from the default branch, `latest/release`.
Changes to those workflows take effect only after the next
[release](./releasing.md).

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
      **Dependabot secrets**, **Codespaces secrets**,
      **Repository custom properties**, **Secret scanning alerts**. Grant only
      what the file actually uses.

2.  Add the token as a repository secret named `ADMIN_TOKEN`.

3.  Trigger the workflow and confirm it applies cleanly.

Until you add the secret, each workflow run reports an error.

## Setting up the release deploy key

The "Release trunk" ruleset stops everyone from updating `latest/release`,
except through a deploy key. The GitHub Actions release workflow needs such
a key, because the built-in `GITHUB_TOKEN` cannot bypass rulesets.

1.  Generate a key pair with no passphrase.

    ```sh
    ssh-keygen -t ed25519 -N '' -C 'skills release workflow' -f release-key
    ```

2.  Add the public key to the repository as a deploy key with write access.

    ```sh
    gh repo deploy-key add release-key.pub --repo kieranpotts/skills \
      --title 'Release workflow' --allow-write
    ```

3.  Add the private key as a repository secret named `RELEASE_DEPLOY_KEY`.

    ```sh
    gh secret set RELEASE_DEPLOY_KEY --repo kieranpotts/skills < release-key
    ```

4.  Delete both local key files.

The ruleset lets _any_ deploy key with write access update `latest/release`.
Do not add another one to this repository for a different purpose.

Until you add the secret, releases fail and `latest/release` does not move.
