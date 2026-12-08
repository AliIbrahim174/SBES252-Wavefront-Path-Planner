# GitHub setup — coordinator only

> [!IMPORTANT]
> Historical development document.
>
> This file describes the original repository initialization
> procedure. The repository has already been initialized and
> all project components have been integrated.
>
> For installation and execution of the completed project,
> follow the [Quick Start instructions](../README.md#quick-start).


The connected account is `AliIbrahim174`. The GitHub connector can write files/branches/PRs in existing accessible repositories but cannot create repositories or configure branch protection. The downloadable package is prepared locally; no remote repository, protection, invites or PRs have been created. This guide is the fallback.

## Fastest setup (GitHub CLI)

1. Extract the full starter ZIP into a clean folder. Keep the project private. Install Git and [GitHub CLI](https://cli.github.com/) if needed. In Windows use Git Bash; Linux/macOS use Bash.
2. Run `gh auth login` and authenticate as `AliIbrahim174`. If necessary set Git name/email using `git config --global user.name "YOUR NAME"` and `git config --global user.email "YOUR GITHUB EMAIL"`. GitHub Actions workflow pushes may require `gh auth refresh -h github.com -s workflow`.
3. In the extracted project root, run:

```bash
bash scripts/bootstrap-github.sh
```

The script checks the login, refuses an existing local or visible remote repo, creates one private repo and one initial commit, pushes main, creates four feature branches, disables auto-merge, and attempts to apply one-review PR protection (including admins, no force pushes/deletion, resolved conversations). The initial commit is the sole planned direct main push. It does not open empty PRs or invite collaborators. It will stop on errors; do not blindly rerun after partial success. Inspect `git status`, `git remote -v` and `gh repo view` and complete missing steps only. No remote test was possible in this environment.

## Manual fallback

Create a new private repo named `SBES252-Wavefront-Path-Planner` at https://github.com/new (under AliIbrahim174); leave README/license/gitignore unchecked for local push. In the extracted root:

```bash
git init -b main
git add -- .
git commit -m "chore: initialize project scaffold"
git remote add origin https://github.com/AliIbrahim174/SBES252-Wavefront-Path-Planner.git
git push -u origin main
for branch in feature/grid-planner feature/bfs-wavefront feature/trajectory-validation feature/visualization-benchmark; do
  git push origin "main:refs/heads/$branch"
done
```

If the remote was initialized with a README, clone it into a new folder and copy the starter files into it (never overwrite unseen changes); use a reviewed setup PR or initial commit as appropriate. No force-push.

## Required protection and access

In the new repository Settings > Branches > Add classic branch protection rule (or equivalent ruleset), match `main`. Require a pull request before merging, require one approval, dismiss stale approvals, require conversation resolution, apply restrictions to administrators, disable force pushes and deletion. Disable repository auto-merge in Settings > General. The JSON in `scripts/main-protection.json` can configure these via:

```bash
gh api --method PUT repos/AliIbrahim174/SBES252-Wavefront-Path-Planner/branches/main/protection --input scripts/main-protection.json
```

Enable required `python-checks` status check once it exists and the implementation is integrated; the initial four contract/fixture checks do not test algorithms, so green compile/CI alone is insufficient. In Settings > Collaborators invite the other three confirmed GitHub usernames with write access; names are not supplied and no invitations are preconfigured. Assign each to M1–M4 separately. Request `@AliIbrahim174` review and keep all merges manual; the coordinator must have another eligible reviewer for their own PR. CODEOWNERS requests review but does not guarantee owner approval; the generic review requirement avoids blocking the coordinator's own PR. Personal repositories with write collaborators can allow another collaborator to merge approved PRs, so exact owner-only merging is not enforced by this setup. For stronger server-side enforcement, use an eligible organization with merge/update restrictions configured by its admin; do not bypass PR rules. GitHub Free private repos may not support classic branch protection; GitHub Pro or eligible organization plan is needed. Keep repo private and verify protection before relying on it.

References: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches and https://docs.github.com/en/rest/branches/branch-protection .
