# PowerShell helper: create branch and commit diagram files
$branch = 'feature/diagram-offpolicy-pref'
Write-Host "Creating branch: $branch"
git checkout -b $branch
Write-Host "Adding files and committing"
git add docs/figures/self_evolving_flow.* docs/figures/README.md docs/SELF_EVOLVING_ML_SYSTEM.md
git commit -m "docs: add self-evolving flow diagram (svg + tex) and update docs"
Write-Host "Done. To push: git push -u origin $branch"