# Git Workflow Guide

This document outlines the git workflow, branching model, and commit conventions used in this project.

## Branching Model

### Main Branches

- **`main`**: Production-ready code. Protected branch requiring PR reviews.
- **`develop`**: Integration branch for ongoing development. Protected branch requiring PR reviews.

### Feature Branches

Create feature branches from `develop`:

```bash
git checkout develop
git pull origin develop
git checkout -b feature/your-feature-name
```

**Naming Convention**: `feature/<scope>` or `feature/<description>`

Examples:
- `feature/backend-add-cache-layer`
- `feature/admin-ui-trace-timeline`
- `feature/frontend-offline-sync`

### Fix Branches

Create fix branches from `develop`:

```bash
git checkout develop
git pull origin develop
git checkout -b fix/your-fix-name
```

**Naming Convention**: `fix/<scope>` or `fix/<description>`

Examples:
- `fix/backend-db-connection`
- `fix/admin-ui-chart-rendering`

### Chore Branches

For maintenance tasks:

```bash
git checkout develop
git pull origin develop
git checkout -b chore/your-chore-name
```

Examples:
- `chore/update-dependencies`
- `chore/ci-workflow-improvements`

## Conventional Commits

We follow the [Conventional Commits](https://www.conventionalcommits.org/) specification.

### Format

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

### Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, missing semicolons, etc.)
- `refactor`: Code refactoring
- `perf`: Performance improvements
- `test`: Test changes
- `chore`: Build process or auxiliary tool changes
- `ci`: CI/CD changes
- `build`: Build system changes

### Scope

The scope should indicate which part of the codebase is affected:

- `backend`: Backend API changes
- `dashboard-api`: Dashboard API changes
- `admin-ui`: Admin UI changes
- `frontend`: Frontend PWA changes
- `docs`: Documentation changes
- `ci`: CI/CD changes
- `root`: Root-level changes

### Examples

```bash
feat(backend): add model search endpoint
fix(admin-ui): correct trace timeline rendering
docs(oauth2-setup): add Auth0 configuration example
refactor(dashboard-api): simplify metrics calculation
chore(root): update dependencies
```

## Pull Request Process

1. **Create Feature Branch**: From `develop`
2. **Make Changes**: Write code, tests, and documentation
3. **Run Local Checks**: `make verify`
4. **Commit Changes**: Use conventional commit messages
5. **Push Branch**: `git push origin feature/your-feature`
6. **Create PR**: Open a PR to `develop`
7. **Fill PR Template**: Include description, scope, testing, etc.
8. **Wait for Review**: At least one approval required
9. **Squash and Merge**: Use "Squash and merge" with conventional commit title

### PR Title Format

PR titles should follow conventional commits format:

```
feat(scope): description
```

### PR Description Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests added/updated
- [ ] Manual testing performed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests added/updated
```

## Release Process

1. **Merge to `main`**: After PR approval, merge `develop` to `main`
2. **Version Bump**: Update `VERSION` file
3. **Update Changelog**: Add entry to `CHANGELOG.md`
4. **Create Tag**: GitHub Actions will create a release tag automatically
5. **Release Notes**: GitHub Actions will create a release with changelog

### Version Format

We follow [Semantic Versioning](https://semver.org/):

- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

Example: `0.1.0` → `0.2.0` → `1.0.0`

## Pre-commit Hooks

Pre-commit hooks run automatically before each commit:

- **Formatting**: Black (Python), Prettier (TypeScript/JavaScript)
- **Linting**: Flake8 (Python), ESLint (TypeScript/JavaScript)
- **Type Checking**: mypy (Python), tsc (TypeScript)
- **Secrets Scanning**: Detects potential secrets in code

### Bypassing Hooks (Not Recommended)

Only bypass hooks if absolutely necessary:

```bash
git commit --no-verify -m "feat(scope): description"
```

## Best Practices

1. **Small, Focused Commits**: Each commit should represent a single logical change
2. **Write Clear Messages**: Commit messages should be self-explanatory
3. **Test Before Committing**: Run `make verify` locally
4. **Keep Branches Up to Date**: Regularly merge `develop` into your feature branch
5. **Review Your Own Code**: Self-review before requesting review
6. **Respond to Feedback**: Address review comments promptly
7. **Keep PRs Small**: Easier to review and merge

## Common Workflows

### Starting a New Feature

```bash
git checkout develop
git pull origin develop
git checkout -b feature/my-feature
# Make changes
git add .
git commit -m "feat(scope): description"
git push origin feature/my-feature
# Create PR
```

### Updating Your Feature Branch

```bash
git checkout feature/my-feature
git fetch origin
git merge origin/develop
# Resolve conflicts if any
git push origin feature/my-feature
```

### After PR Approval

```bash
# The PR will be merged automatically via squash and merge
# Delete your local branch
git checkout develop
git pull origin develop
git branch -d feature/my-feature
```

## Troubleshooting

### Merge Conflicts

1. Fetch latest changes: `git fetch origin`
2. Merge develop: `git merge origin/develop`
3. Resolve conflicts in your editor
4. Commit: `git commit -m "chore(scope): resolve merge conflicts"`
5. Push: `git push origin feature/your-feature`

### Accidentally Committed to Wrong Branch

```bash
# Create a new branch from current state
git branch feature/correct-branch
# Reset current branch
git reset --hard origin/develop
# Switch to correct branch
git checkout feature/correct-branch
```

### Undo Last Commit (Keep Changes)

```bash
git reset --soft HEAD~1
```

### Undo Last Commit (Discard Changes)

```bash
git reset --hard HEAD~1
```

