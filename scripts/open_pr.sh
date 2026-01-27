#!/usr/bin/env bash
# Open a PR using the GitHub CLI with the prepared PR body template
BRANCH=${1:-feature/diagram-offpolicy-pref}
PR_TITLE=${2:-"docs: add off-policy RL example + preference reward; add flow diagram"}
BODY_FILE=${3:-".github/pr_templates/offpolicy_pref_pr.md"}

if ! command -v gh >/dev/null 2>&1; then
  echo "gh CLI is not installed. Install from https://github.com/cli/cli and authenticate (gh auth login)."
  exit 1
fi

echo "Creating PR from branch: $BRANCH"

gh pr create --base main --head "$BRANCH" --title "$PR_TITLE" --body-file "$BODY_FILE" --label docs --label enhancement
