# Maintainer playbook

This page is for project maintainers.

## Release checklist

1. Bump the version in `pyproject.toml` and `rtlguard/__init__.py`.
2. Update [`CHANGELOG.md`](../CHANGELOG.md) with the new version.
3. Open a PR titled `release: vX.Y.Z`.
4. Once green, merge and tag:
   ```bash
   git tag -a vX.Y.Z -m "vX.Y.Z"
   git push origin vX.Y.Z
   ```
5. The `release` GitHub Action builds the sdist + wheel and attaches
   them to the GitHub Release.
6. Announce on the project's social channels (see
   `docs/social_post_template.md`).

## Dependency upgrades

```bash
pip install -U -r requirements-dev.txt
pytest -q
ruff check rtlguard tests scripts
mypy rtlguard
```

If everything is green, open a PR with the changes to
`requirements.txt`, `requirements-dev.txt`, and `pyproject.toml`.

## Triage

* Label every new issue within 48 hours.
* Use the *needs-triage* label as a parking space.
* Convert feature requests to issues with the *enhancement* label.
* Close stale issues after 90 days of inactivity with a polite note.

## Hotfix process

1. Branch from `main` using `hotfix/<short-name>`.
2. Apply minimal fix + tests.
3. Open a PR; require **one** approval.
4. Tag a patch release (e.g. `v0.1.1`).
5. Backport to any supported release branches.

## Security disclosures

* Forward private reports to `security@rtlguard.dev`.
* Follow the 90-day coordinated disclosure policy in
  [`SECURITY.md`](../SECURITY.md).
