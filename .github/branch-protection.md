# Recommended branch-protection configuration

These are recommended settings to enforce pre-commit and CI checks for `main` and `develop` branches. A repository administrator can apply them in the GitHub UI or via the REST API / Terraform.

Required status checks (protects merge unless green):
- lint (pre-commit / ruff / black)
- backend-tests (pytest + smoke)
- frontend-tests (if `frontend/package.json` exists)

Other recommended settings:
- Require pull request reviews before merge (1 or 2 approvals)
- Dismiss stale pull request approvals when new commits are pushed
- Require linear history (no merge commits) — optional
- Require signed commits — optional

Example GitHub API payload (PATCH /repos/{owner}/{repo}/branches/{branch}/protection):

```json
{
  "required_status_checks": {
    "strict": true,
    "contexts": ["lint", "backend-tests", "frontend-tests"]
  },
  "enforce_admins": true,
  "required_pull_request_reviews": {
    "dismiss_stale_reviews": true,
    "required_approving_review_count": 1
  },
  "restrictions": null
}
```

If you want, I can add an admin-facing GitHub Action that will apply this configuration via a PAT — otherwise apply via the UI under Settings → Branches → Branch protection rules.
