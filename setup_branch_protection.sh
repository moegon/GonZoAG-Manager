#!/bin/bash
# Branch Protection Setup Script for GonZoAG-Manager
# This script sets up branch protection rules for main and develop branches

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== GitHub Branch Protection Setup ===${NC}\n"

# Check if GITHUB_TOKEN is set
if [ -z "$GITHUB_TOKEN" ]; then
    echo -e "${YELLOW}GITHUB_TOKEN is not set.${NC}"
    echo "Please set it with: export GITHUB_TOKEN=\"ghp_...\""
    echo ""
    echo "To get a token:"
    echo "1. Go to https://github.com/settings/tokens"
    echo "2. Click 'Generate new token (classic)'"
    echo "3. Give it a name like 'branch-protection-setup'"
    echo "4. Select scopes: repo (all), admin:repo_hook (optional)"
    echo "5. Click 'Generate token' and copy it"
    exit 1
fi

REPO="moegon/GonZoAG-Manager"
BASE_URL="https://api.github.com/repos/${REPO}/branches"

# Status check contexts from CI workflow
# These match the job IDs in .github/workflows/ci.yml
STATUS_CHECKS='["lint-and-test-backend","lint-and-test-dashboard-api","lint-and-test-admin-ui","lint-and-test-frontend"]'

echo -e "${GREEN}Setting up branch protection for: ${REPO}${NC}\n"

# Function to set branch protection
set_branch_protection() {
    local BRANCH=$1
    local BRANCH_NAME=$2
    
    echo -e "${YELLOW}Protecting ${BRANCH_NAME} branch...${NC}"
    
    RESPONSE=$(curl -s -w "\n%{http_code}" -X PUT \
        -H "Authorization: token ${GITHUB_TOKEN}" \
        -H "Accept: application/vnd.github+json" \
        -H "X-GitHub-Api-Version: 2022-11-28" \
        "${BASE_URL}/${BRANCH}/protection" \
        -d "{
            \"required_status_checks\": {
                \"strict\": true,
                \"contexts\": ${STATUS_CHECKS}
            },
            \"enforce_admins\": true,
            \"required_pull_request_reviews\": {
                \"required_approving_review_count\": 1,
                \"dismiss_stale_reviews\": true,
                \"require_code_owner_reviews\": false,
                \"require_last_push_approval\": false
            },
            \"restrictions\": null,
            \"required_conversation_resolution\": true,
            \"lock_branch\": false,
            \"allow_fork_syncing\": false,
            \"allow_deletions\": false,
            \"allow_force_pushes\": false
        }")
    
    HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
    BODY=$(echo "$RESPONSE" | sed '$d')
    
    if [ "$HTTP_CODE" = "200" ]; then
        echo -e "${GREEN}✅ Successfully protected ${BRANCH_NAME} branch${NC}"
    else
        echo -e "${RED}❌ Failed to protect ${BRANCH_NAME} branch${NC}"
        echo "HTTP Status: $HTTP_CODE"
        echo "Response: $BODY"
        exit 1
    fi
}

# Protect main branch
set_branch_protection "main" "main"

echo ""

# Protect develop branch (with slightly different settings)
echo -e "${YELLOW}Protecting develop branch...${NC}"

RESPONSE=$(curl -s -w "\n%{http_code}" -X PUT \
    -H "Authorization: token ${GITHUB_TOKEN}" \
    -H "Accept: application/vnd.github+json" \
    -H "X-GitHub-Api-Version: 2022-11-28" \
    "${BASE_URL}/develop/protection" \
    -d "{
        \"required_status_checks\": {
            \"strict\": true,
            \"contexts\": ${STATUS_CHECKS}
        },
        \"enforce_admins\": false,
        \"required_pull_request_reviews\": {
            \"required_approving_review_count\": 0,
            \"dismiss_stale_reviews\": false,
            \"require_code_owner_reviews\": false,
            \"require_last_push_approval\": false
        },
        \"restrictions\": null,
        \"required_conversation_resolution\": false,
        \"lock_branch\": false,
        \"allow_fork_syncing\": false,
        \"allow_deletions\": false,
        \"allow_force_pushes\": false
    }")

HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | sed '$d')

if [ "$HTTP_CODE" = "200" ]; then
    echo -e "${GREEN}✅ Successfully protected develop branch${NC}"
else
    echo -e "${RED}❌ Failed to protect develop branch${NC}"
    echo "HTTP Status: $HTTP_CODE"
    echo "Response: $BODY"
    exit 1
fi

echo ""
echo -e "${GREEN}=== Branch Protection Setup Complete ===${NC}"
echo ""
echo "Protected branches:"
echo "  - main (strict: requires PR, 1 approval, status checks)"
echo "  - develop (strict: requires PR, status checks, no approval required)"
echo ""
echo "View protected branches at:"
echo "  https://github.com/${REPO}/settings/branches"

