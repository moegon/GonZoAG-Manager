# Branch Protection Setup Commands

## Prerequisites

1. **Get a GitHub Personal Access Token:**
   - Go to: https://github.com/settings/tokens
   - Click "Generate new token (classic)"
   - Name: "branch-protection-setup"
   - Select scopes: `repo` (all permissions)
   - Click "Generate token" and copy it

2. **Set the token:**
   ```bash
   export GITHUB_TOKEN="ghp_YOUR_TOKEN_HERE"
   ```

## Protect Main Branch

```bash
curl -X PUT \
  -H "Authorization: token $GITHUB_TOKEN" \
  -H "Accept: application/vnd.github+json" \
  -H "X-GitHub-Api-Version: 2022-11-28" \
  https://api.github.com/repos/moegon/GonZoAG-Manager/branches/main/protection \
  -d '{
    "required_status_checks": {
      "strict": true,
      "contexts": [
        "lint-and-test-backend",
        "lint-and-test-dashboard-api",
        "lint-and-test-admin-ui",
        "lint-and-test-frontend"
      ]
    },
    "enforce_admins": true,
    "required_pull_request_reviews": {
      "required_approving_review_count": 1,
      "dismiss_stale_reviews": true,
      "require_code_owner_reviews": false
    },
    "required_conversation_resolution": true,
    "allow_deletions": false,
    "allow_force_pushes": false
  }'
```

## Protect Develop Branch

```bash
curl -X PUT \
  -H "Authorization: token $GITHUB_TOKEN" \
  -H "Accept: application/vnd.github+json" \
  -H "X-GitHub-Api-Version: 2022-11-28" \
  https://api.github.com/repos/moegon/GonZoAG-Manager/branches/develop/protection \
  -d '{
    "required_status_checks": {
      "strict": true,
      "contexts": [
        "lint-and-test-backend",
        "lint-and-test-dashboard-api",
        "lint-and-test-admin-ui",
        "lint-and-test-frontend"
      ]
    },
    "enforce_admins": false,
    "required_pull_request_reviews": {
      "required_approving_review_count": 0,
      "dismiss_stale_reviews": false,
      "require_code_owner_reviews": false
    },
    "required_conversation_resolution": false,
    "allow_deletions": false,
    "allow_force_pushes": false
  }'
```

## One-Line Commands (for copy-paste)

### Main Branch:
```bash
curl -X PUT -H "Authorization: token $GITHUB_TOKEN" -H "Accept: application/vnd.github+json" -H "X-GitHub-Api-Version: 2022-11-28" https://api.github.com/repos/moegon/GonZoAG-Manager/branches/main/protection -d '{"required_status_checks":{"strict":true,"contexts":["lint-and-test-backend","lint-and-test-dashboard-api","lint-and-test-admin-ui","lint-and-test-frontend"]},"enforce_admins":true,"required_pull_request_reviews":{"required_approving_review_count":1,"dismiss_stale_reviews":true,"require_code_owner_reviews":false},"required_conversation_resolution":true,"allow_deletions":false,"allow_force_pushes":false}'
```

### Develop Branch:
```bash
curl -X PUT -H "Authorization: token $GITHUB_TOKEN" -H "Accept: application/vnd.github+json" -H "X-GitHub-Api-Version: 2022-11-28" https://api.github.com/repos/moegon/GonZoAG-Manager/branches/develop/protection -d '{"required_status_checks":{"strict":true,"contexts":["lint-and-test-backend","lint-and-test-dashboard-api","lint-and-test-admin-ui","lint-and-test-frontend"]},"enforce_admins":false,"required_pull_request_reviews":{"required_approving_review_count":0,"dismiss_stale_reviews":false,"require_code_owner_reviews":false},"required_conversation_resolution":false,"allow_deletions":false,"allow_force_pushes":false}'
```

## Verification

After running the commands, verify the protection is set up:

1. Go to: https://github.com/moegon/GonZoAG-Manager/settings/branches
2. You should see both `main` and `develop` listed as protected branches

## What Each Setting Does

### Main Branch:
- ✅ **Requires PR**: All changes must go through a pull request
- ✅ **1 Approval Required**: At least one reviewer must approve
- ✅ **Status Checks Required**: All 4 CI jobs must pass
- ✅ **Strict Status Checks**: Branch must be up to date
- ✅ **Conversation Resolution**: All conversations must be resolved
- ✅ **Admin Enforcement**: Even admins must follow these rules
- ❌ **No Force Push**: Prevents force pushes
- ❌ **No Deletions**: Prevents branch deletion

### Develop Branch:
- ✅ **Requires PR**: All changes must go through a pull request
- ❌ **No Approval Required**: Faster iteration for development
- ✅ **Status Checks Required**: All 4 CI jobs must pass
- ✅ **Strict Status Checks**: Branch must be up to date
- ❌ **No Conversation Resolution**: Faster merge for development
- ❌ **No Admin Enforcement**: Admins can bypass for urgent fixes
- ❌ **No Force Push**: Prevents force pushes
- ❌ **No Deletions**: Prevents branch deletion

