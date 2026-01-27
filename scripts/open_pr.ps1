# PowerShell helper to open a PR using GitHub CLI
param(
  [string]$branch = 'feature/diagram-offpolicy-pref',
  [string]$body = '.github/pr_templates/offpolicy_pref_pr.md',
  [string]$title = 'docs: add off-policy RL example + preference reward; add flow diagram'
)

if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
  Write-Host "gh CLI is not installed. Install from https://github.com/cli/cli and authenticate (gh auth login)."
  exit 1
}

gh pr create --base main --head $branch --title $title --body-file $body --label docs --label enhancement
