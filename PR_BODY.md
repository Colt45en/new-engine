## Summary

- Enforce pre-commit (black/ruff) in CI and add a `lint` job that runs before tests.
- Add Dependabot config + opt-in automerge and a Dependabot annotator that posts required CI jobs on Dependabot PRs.
- Add branch-protection check workflow and documentation for repo admins.
- Add `SKILL.md` schema test and provide `skill-authoring` documentation + generator.

## Why
Prevents formatting/type regressions, automates safe dependency updates, and adds a minimal skill-authoring spec to improve developer experience.

## Verification
- Run `pre-commit` locally and ensure no failures.
- Run `pytest -q backend/tests/test_skills_schema.py` and confirm the new skill passes schema checks.

## Notes
- Dependabot automerge is opt-in via the `automerge` label. Repository admins must enable "Allow auto-merge" in repo settings for auto-merge to work.
