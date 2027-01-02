---
name: prepare-release
description: Prepares an Aruuz Nigar release by drafting the changelog entry, validating the build inputs, and pushing the version tag that creates a draft GitHub release. Use when the user asks to prepare, cut, or start a new release.
disable-model-invocation: true
---

# Prepare a release

This skill ends at a draft GitHub release. Never publish the release; the user does that.

Use the repo's `.venv` Python if it exists, otherwise `python`.

## 1. Check the repository

- Run `git fetch origin --tags`.
- Require the `main` branch, a clean working tree, and `main` level with `origin/main`. If any check fails, stop and tell the user.
- Find the latest release with `gh release list --exclude-drafts --limit 1`. For a stable release, compare against the latest stable tag.
- Review the changes since then with `git log --no-merges <tag>..HEAD` and `git diff --stat <tag>..HEAD`. Stop if there is nothing to release.

## 2. Choose the version

- Versions look like `1.3.0` or `1.3.0-beta`, with no `v` prefix.
- Use the user's version if given. Otherwise suggest a patch bump for fixes only and a minor bump when there are new features.
- Confirm the tag does not already exist locally or on `origin`.

## 3. Draft the changelog entry

Insert it above the newest entry in `docs/CHANGELOG.md`:

```markdown
## 1.3.0 - YYYY-MM-DD

### Highlights
- The most important user-facing changes.

### Notable Changes
- Other fixes and improvements.
```

Use today's date. Write for users of the app, group related commits, and leave out purely internal churn. This section becomes the body of the GitHub release notes.

## 4. Validate

- `python scripts/release.py version <version>`
- `python -m pytest tests --ignore=tests/legacy`
- `python -m mkdocs build -f mkdocs/mkdocs.yml -d <temp dir>` using the dependencies in `mkdocs/requirements-docs.txt`.

If validation fails, report it and stop.

## 5. Get approval

Show the user the version and the changelog entry. Ask for explicit approval to commit, push `main`, and push the tag. Do not continue without it.

## 6. Commit and tag

1. Commit only `docs/CHANGELOG.md` with the message `docs: Add changelog for <version>`.
2. `git push origin main`
3. `git tag <version>`, then `git push origin <version>`.

## 7. Watch the workflow

- Find the run with `gh run list --workflow release.yml --branch <version> --limit 1` and follow it with `gh run watch <id> --exit-status`.
- If it fails, show the failing logs with `gh run view <id> --log-failed` and stop. Do not delete or move the tag without asking.

## 8. Hand back the draft

- Run `gh release view <version> --json isDraft,isPrerelease,url,assets`.
- Confirm it is a draft and contains `aruuznigar.exe`, `AruuzNigar-macos-arm64.zip`, and `Aruuz-Nigar.mcpb`.
- Give the user the draft URL and remind them that publishing a stable release also deploys the docs site.
