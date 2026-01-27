#!/usr/bin/env bash
# Create a local branch and commit the diagram files
BRANCH_NAME="feature/diagram-offpolicy-pref"

echo "Creating branch: $BRANCH_NAME"
# create and switch to branch
git checkout -b "$BRANCH_NAME"

echo "Adding diagram files and committing"
git add docs/figures/self_evolving_flow.* docs/figures/README.md docs/SELF_EVOLVING_ML_SYSTEM.md
git commit -m "docs: add self-evolving flow diagram (svg + tex) and update docs"

echo "Done. You can push with: git push -u origin $BRANCH_NAME"