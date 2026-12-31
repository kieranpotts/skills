# Fix pipeline

The [**`fix`**](../../skills/fix/) skill repairs a problem, and leaves the
repair uncommitted. If there is a regression test, the agent checks that it
passes. The `verify.sh` script also checks that the test fails without the fix.
A test that passes either way proves nothing.

A comment at the top of the script describes its arguments and exit codes. It
needs only Git.

## Verifying a fix

1.  Commit the failing regression test, so that the worktree is clean.

2.  Run the **`fix`** skill. Its report gives the command that runs the test.

3.  Run the script from the same worktree, before you commit the fix. In this
    example, `skills` is the path to a clone of this repository.

    ```sh
    sh "$skills/pipeline/fix/verify.sh" -- npm test -- cache.tenant-isolation
    ```

    The script runs the test, takes the fix out, runs the test again, and puts
    the fix back.

4.  If it exits with status 0, review the fix and commit it.

If you didn't commit the test first, name it with `--keep`. Otherwise, the
script treats it as part of the fix, and takes it out too.

```sh
sh "$skills/pipeline/fix/verify.sh" --keep test/cache.test.ts -- npm test
```

## Limitations

- The script can't tell why the test failed. Read the output, and check that it
  shows the bug and not, for example, a build error.

- Ignored files, such as installed packages and build output, stay as they are.
  If the test runs compiled code, have the command build it first.

- The worktree changes while the script runs. Don't edit files or run anything
  else there until it finishes.

## Recovery

The script puts the fix back even if you interrupt it. If it is killed outright,
use the tree ID that it printed to recover the files:

```sh
git restore --source=<tree> --worktree -- .
```

This doesn't delete files that the fix had deleted. Delete those again yourself.
