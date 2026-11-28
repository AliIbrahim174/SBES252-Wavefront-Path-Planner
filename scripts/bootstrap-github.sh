#!/usr/bin/env bash
# Owner-only, run ONCE from a fresh extracted starter. No credentials stored.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
repo="AliIbrahim174/SBES252-Wavefront-Path-Planner"
command -v gh >/dev/null || { echo "Install GitHub CLI (gh) first." >&2; exit 1; }
command -v git >/dev/null || { echo "Install Git first." >&2; exit 1; }
gh auth status
login="$(gh api user --jq .login)"
[[ "$login" == "AliIbrahim174" ]] || { echo "Wrong GitHub account: $login" >&2; exit 1; }
[[ ! -e .git ]] || { echo "Existing local Git repository: stop and inspect, do not overwrite." >&2; exit 1; }
if gh repo view "$repo" >/dev/null 2>&1; then
  echo "Repository already exists; stop rather than overwrite. See docs/GITHUB_SETUP.md." >&2
  exit 1
fi
git var GIT_AUTHOR_IDENT >/dev/null
git init -b main
# Initial scaffold only, from a fresh trusted extracted archive.
git add -- .
git commit -m "chore: initialize approved project contracts and starter files"
gh repo create "$repo" --private --source=. --remote=origin --push --description "SBES252 Project 01: Wavefront path planning, four-member team"
gh repo edit "$repo" --enable-auto-merge=false
for branch in feature/grid-planner feature/bfs-wavefront feature/trajectory-validation feature/visualization-benchmark; do
  git push origin "main:refs/heads/$branch"
done
if gh api --method PUT "repos/$repo/branches/main/protection" --input scripts/main-protection.json >/dev/null; then
  echo "Branch protection API accepted. Verify settings below:"
  gh api "repos/$repo/branches/main/protection" --jq '{required_approvals: .required_pull_request_reviews.required_approving_review_count, enforce_admins: .enforce_admins.enabled, force_pushes: .allow_force_pushes.enabled, deletions: .allow_deletions.enabled, conversations: .required_conversation_resolution.enabled}'
else
  echo "WARNING: repository/branches may be created, but main protection was NOT confirmed. Check plan and permissions; do not claim main is protected." >&2
  exit 2
fi
gh repo view "$repo" --json url,visibility,defaultBranchRef
printf 'Next: invite teammates, assign member roles, and verify review rules. No collaborator invitations were sent.
'
