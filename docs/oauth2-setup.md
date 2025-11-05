# OAuth2 Setup Guide

This guide explains how to enable OAuth2 authentication for the Dashboard API.

## Overview

By default, the Dashboard API runs with authentication disabled (`AUTH_MODE=none`). To enable OAuth2 authentication, you'll need to:

1. Set up an OAuth2 provider (Auth0, Okta, Keycloak, etc.)
2. Configure the Dashboard API with your provider's credentials
3. Set `AUTH_MODE=oauth2` in your environment

## OAuth2 Provider Setup

### Option 1: Auth0

1. **Create an Auth0 Account**: Sign up at https://auth0.com

2. **Create an Application**:
   - Go to Applications → Applications
   - Click "Create Application"
   - Choose "Regular Web Application"
   - Name it (e.g., "GonZoAg Manager Dashboard API")

3. **Configure Application Settings**:
   - **Allowed Callback URLs**: `http://localhost:9000/auth/callback`
   - **Allowed Logout URLs**: `http://localhost:9000`
   - **Allowed Web Origins**: `http://localhost:9000`

4. **Get Credentials**:
   - Note your **Domain** (e.g., `your-tenant.auth0.com`)
   - Note your **Client ID**
   - Note your **Client Secret**

### Option 2: Okta

1. **Create an Okta Account**: Sign up at https://developer.okta.com

2. **Create an Application**:
   - Go to Applications → Applications
   - Click "Create App Integration"
   - Choose "OIDC - OpenID Connect"
   - Choose "Web Application"
   - Name it (e.g., "GonZoAg Manager Dashboard API")

3. **Configure Application Settings**:
   - **Sign-in redirect URIs**: `http://localhost:9000/auth/callback`
   - **Sign-out redirect URIs**: `http://localhost:9000`
   - **Grant types**: Authorization Code, Refresh Token

4. **Get Credentials**:
   - Note your **Issuer** (e.g., `https://your-tenant.okta.com/oauth2/default`)
   - Note your **Client ID**
   - Note your **Client Secret**

### Option 3: Keycloak

1. **Install Keycloak**: Follow the [Keycloak installation guide](https://www.keycloak.org/docs/latest/getting_started/)

2. **Create a Realm** (optional):
   - Go to Administration Console
   - Create a new realm (e.g., "mydealer")

3. **Create a Client**:
   - Go to Clients → Create
   - **Client ID**: `mydealer-dashboard-api`
   - **Client Protocol**: `openid-connect`
   - **Access Type**: `confidential`
   - **Valid Redirect URIs**: `http://localhost:9000/auth/callback`

4. **Get Credentials**:
   - Note your **Issuer URL** (e.g., `http://localhost:8080/realms/mydealer`)
   - Go to Clients → your-client → Credentials
   - Note your **Client ID**
   - Note your **Client Secret**

## Dashboard API Configuration

Once you have your OAuth2 provider credentials, configure the Dashboard API:

### Environment Variables

Create or update your `.env` file in the `dashboard-api` directory:

```bash
# Authentication
AUTH_MODE=oauth2

# OAuth2 Configuration
OAUTH2_ISSUER_URL=https://your-tenant.auth0.com  # or your Okta/Keycloak issuer
OAUTH2_CLIENT_ID=your-client-id
OAUTH2_CLIENT_SECRET=your-client-secret
OAUTH2_REDIRECT_URI=http://localhost:9000/auth/callback
OAUTH2_SCOPES=openid profile email
```

### Example Configurations

#### Auth0
```bash
AUTH_MODE=oauth2
OAUTH2_ISSUER_URL=https://your-tenant.auth0.com
OAUTH2_CLIENT_ID=abc123xyz
OAUTH2_CLIENT_SECRET=def456uvw
OAUTH2_REDIRECT_URI=http://localhost:9000/auth/callback
OAUTH2_SCOPES=openid profile email
```

#### Okta
```bash
AUTH_MODE=oauth2
OAUTH2_ISSUER_URL=https://your-tenant.okta.com/oauth2/default
OAUTH2_CLIENT_ID=abc123xyz
OAUTH2_CLIENT_SECRET=def456uvw
OAUTH2_REDIRECT_URI=http://localhost:9000/auth/callback
OAUTH2_SCOPES=openid profile email
```

#### Keycloak
```bash
AUTH_MODE=oauth2
OAUTH2_ISSUER_URL=http://localhost:8080/realms/mydealer
OAUTH2_CLIENT_ID=mydealer-dashboard-api
OAUTH2_CLIENT_SECRET=your-secret-key
OAUTH2_REDIRECT_URI=http://localhost:9000/auth/callback
OAUTH2_SCOPES=openid profile email
```

## Testing OAuth2

1. Restart the Dashboard API:
```bash
cd dashboard-api
uvicorn main:app --reload --host 0.0.0.0 --port 9000
```

2. Try accessing an endpoint without authentication:
```bash
curl http://localhost:9000/api/services
```

You should receive a `401 Unauthorized` response.

3. Access the login endpoint (if implemented):
```bash
# The exact endpoint will depend on your OAuth2 implementation
# Typically: http://localhost:9000/auth/login
```

## Security Considerations

1. **Never commit credentials**: Keep `.env` files out of version control
2. **Use HTTPS in production**: OAuth2 requires HTTPS for production deployments
3. **Rotate secrets**: Regularly rotate your OAuth2 client secrets
4. **Limit scopes**: Only request the OAuth2 scopes you actually need
5. **Validate tokens**: Ensure the Dashboard API validates JWT tokens from your OAuth2 provider

## Troubleshooting

### "Invalid redirect URI" error
- Ensure the redirect URI in your OAuth2 provider matches exactly what's in your `.env` file
- Check for trailing slashes and protocol (http vs https)

### "Invalid client" error
- Verify your Client ID and Client Secret are correct
- Check that the client is enabled in your OAuth2 provider

### "Token validation failed" error
- Ensure the issuer URL is correct and accessible
- Check that the OAuth2 provider is returning valid JWT tokens
- Verify the token audience matches your client ID

## Additional Resources

- [Auth0 Documentation](https://auth0.com/docs)
- [Okta Developer Documentation](https://developer.okta.com/docs/)
- [Keycloak Documentation](https://www.keycloak.org/documentation)
- [OAuth 2.0 Specification](https://oauth.net/2/)

