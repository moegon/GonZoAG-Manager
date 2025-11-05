# GitHub Repository Setup Guide

This document provides instructions for setting up the GitHub repository for GonZoAg-Manager.

## Prerequisites

- Git installed locally
- GitHub account
- Access to create repositories

## Step 1: Create GitHub Repository

1. Go to GitHub: https://github.com/new
2. Repository name: `GonZoAg-Manager`
3. Description: "Comprehensive observability dashboard and offline-first parts catalog system"
4. Visibility: Choose Private or Public
5. **DO NOT** initialize with README, .gitignore, or license (we already have these)
6. Click "Create repository"

## Step 2: Connect Local Repository to GitHub

After creating the repository, GitHub will show you commands. Run these:

```bash
cd /Users/mosesgonzales/Desktop/MyDealer-API

# Add remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/GonZoAg-Manager.git

# Or if using SSH:
git remote add origin git@github.com:YOUR_USERNAME/GonZoAg-Manager.git

# Verify remote
git remote -v
```

## Step 3: Initial Commit and Push

```bash
# Make initial commit
git add -A
git commit -m "chore(root): initial commit - MVP ready with 88% test coverage"

# Push to GitHub
git push -u origin develop
```

## Step 4: Create Main Branch

```bash
# Create main branch from develop
git checkout -b main
git push -u origin main

# Switch back to develop for development
git checkout develop
```

## Step 5: Set Up Branch Protection

1. Go to repository Settings → Branches
2. Add branch protection rule for `main`:
   - ✅ Require a pull request before merging
   - ✅ Require approvals (1)
   - ✅ Require status checks to pass before merging
   - ✅ Require branches to be up to date before merging
   - ✅ Require conversation resolution before merging
   - ✅ Include administrators
3. Add branch protection rule for `develop`:
   - ✅ Require a pull request before merging
   - ✅ Require status checks to pass before merging
   - ✅ Require branches to be up to date before merging

## Step 6: Configure Required Status Checks

1. Go to repository Settings → Branches
2. Edit branch protection rules
3. Under "Require status checks to pass before merging":
   - Select: `lint-and-test-backend`
   - Select: `lint-and-test-dashboard-api`
   - Select: `lint-and-test-admin-ui`
   - Select: `lint-and-test-frontend`

## Step 7: Set Up GitHub Secrets (for CI/CD)

If using GitHub Actions for releases, add secrets:

1. Go to repository Settings → Secrets and variables → Actions
2. Add secrets (if needed):
   - `DOCKER_USERNAME` (if using Docker)
   - `DOCKER_PASSWORD` (if using Docker)
   - `PYPI_TOKEN` (if publishing to PyPI)
   - `NPM_TOKEN` (if publishing to npm)

## Step 8: Verify CI/CD Workflows

1. Make a small change and push to `develop`
2. Go to Actions tab in GitHub
3. Verify workflows run successfully
4. Fix any issues that arise

## Step 9: Create Initial Release

1. Go to Releases → Create a new release
2. Tag: `v0.1.0`
3. Title: `v0.1.0 - MVP Release`
4. Description:
   ```markdown
   ## Initial MVP Release

   - ✅ 88% backend test coverage
   - ✅ Complete model sync implementation
   - ✅ Full Admin UI with error handling
   - ✅ Comprehensive API endpoints
   - ✅ Database browser and data management
   ```
5. Publish release

## Step 10: Update README Badges

Update README.md badges with your repository URL:

```markdown
[![CI Status](https://github.com/YOUR_USERNAME/GonZoAg-Manager/workflows/CI/badge.svg)](https://github.com/YOUR_USERNAME/GonZoAg-Manager/actions)
```

## Troubleshooting

### Issue: "remote origin already exists"
```bash
git remote remove origin
git remote add origin <your-url>
```

### Issue: "failed to push some refs"
```bash
# If GitHub created a README, pull first:
git pull origin develop --allow-unrelated-histories
# Resolve conflicts, then push
git push -u origin develop
```

### Issue: Workflows not running
- Check that `.github/workflows/ci.yml` exists
- Verify YAML syntax is correct
- Check Actions tab for error messages

## Next Steps

After GitHub setup:
1. ✅ Install pre-commit hooks: `pre-commit install`
2. ✅ Test CI/CD workflows
3. ✅ Update README with repository links
4. ✅ Create initial release

## References

- [GitHub Branch Protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches)
- [GitHub Actions](https://docs.github.com/en/actions)
- [Git Workflow Guide](./docs/git-workflow.md)

