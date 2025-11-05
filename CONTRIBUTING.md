# Contributing Guide

## Code Standards

- Follow the style guides enforced by pre-commit hooks (Black for Python, ESLint for TypeScript/JavaScript)
- Write self-documenting code with clear variable names
- Add comments for complex logic
- Keep functions focused and small

## Review Process

1. Create a feature branch from `develop`: `git checkout -b feature/your-feature develop`
2. Make your changes following Conventional Commits
3. Run `make verify` locally to ensure all checks pass
4. Push your branch and open a PR to `develop`
5. Address review feedback
6. Once approved, squash and merge

## Definition of Done

- [ ] Code follows style guidelines
- [ ] Tests added/updated and passing
- [ ] Documentation updated if needed
- [ ] No linting errors
- [ ] Type checking passes
- [ ] PR approved by at least one reviewer
- [ ] CI/CD pipeline passes

## Commit Messages

We use [Conventional Commits](https://www.conventionalcommits.org/):

- `feat(scope): description` - New feature
- `fix(scope): description` - Bug fix
- `docs(scope): description` - Documentation changes
- `style(scope): description` - Code style changes (formatting)
- `refactor(scope): description` - Code refactoring
- `test(scope): description` - Test changes
- `chore(scope): description` - Build process or auxiliary tool changes

Example: `feat(admin-ui): add trace explorer filter by status`

