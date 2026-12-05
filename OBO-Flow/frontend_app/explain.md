Your Flask code is a great example for learning OBO because almost every important line maps directly to a setting in Microsoft Entra ID.

Let's connect the Python code → Entra App Registration → OAuth request → JWT.

The most important thing to understand is that you have two separate applications registered in Entra ID:

1. `frontend-app`: Your Flask application running on port 5000.
2. `obo-backend`: Your backend API running on port 5001.

They have different responsibilities and different permissions.

# 1. First, visualize your architecture

Frontend App Registration

# frontend-app

Flask · localhost:5000

- Client ID
- Client Secret
- Redirect URI
- Requests backend delegated scope

Authorization Code FlowUser signs in through Entra ID

Backend App Registration

# obo-backend

API · localhost:5001

- Expose an API
- `access_as_user` delegated scope
- Microsoft Graph `User.Read` permission

OBO FlowBackend exchanges incoming token

Microsoft Graph

## User.Read

Returns the signed-in user's profile

Notice something important:

Your frontend does not directly request Microsoft Graph `User.Read` in this code. It requests permission to call your backend.

Your backend is responsible for obtaining the Graph token.

# 2. Map your Python environment variables to Entra ID

Let's start with these lines:

python

```python
TENANT_ID = os.getenv("TENANT_ID")
FRONTEND_CLIENT_ID = os.getenv("FRONTEND_CLIENT_ID")
FRONTEND_CLIENT_SECRET = os.getenv("FRONTEND_CLIENT_SECRET")
FRONTEND_REDIRECT_URI = os.getenv(
    "FRONTEND_REDIRECT_URI",
    "http://localhost:5000/auth/redirect"
)
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
```

These correspond to your frontend app registration.

| Python variable | Entra ID location | Meaning |
| --- | --- | --- |
| `TENANT_ID` | Overview → Directory (tenant) ID | Which Entra tenant authenticates the user |
| `FRONTEND_CLIENT_ID` | Overview → Application (client) ID | Identifies frontend-app |
| `FRONTEND_CLIENT_SECRET` | Certificates & secrets | Proves frontend-app's identity |
| `FRONTEND_REDIRECT_URI` | Authentication → Redirect URIs | Where Entra ID sends the authorization response |
| `AUTHORITY` | Tenant-specific login endpoint | Which tenant's authorization server to use |

For example, your `.env` might look like:

env

```env
TENANT_ID=your-tenant-id

FRONTEND_CLIENT_ID=frontend-client-id
FRONTEND_CLIENT_SECRET=your-client-secret

FRONTEND_REDIRECT_URI=http://localhost:5000/auth/redirect

BACKEND_SCOPE=api://backend-client-id/access_as_user

API_BASE=http://localhost:5001
```

# 3. Understand `build_msal_app()`

Your code:

python

```python
def build_msal_app():
    return ConfidentialClientApplication(
        client_id=FRONTEND_CLIENT_ID,
        client_credential=FRONTEND_CLIENT_SECRET,
        authority=AUTHORITY,
    )
```

This creates an MSAL application object.

Think of it as your frontend introducing itself to Microsoft Entra ID.

Python configuration

`ConfidentialClientApplication(...)`

Entra ID checks

- Who are you? → `FRONTEND_CLIENT_ID`
- Can you prove your identity? → `FRONTEND_CLIENT_SECRET`
- Which tenant are you using? → `AUTHORITY`
  Frontend application identified

Why `ConfidentialClientApplication`?

Because your Flask application is a server-side web application. It can securely hold a client secret on the server.

This is different from a browser-only React application, which cannot safely store a client secret.

Entra configuration: In `frontend-app`, you need:

- A client secret under Certificates & secrets.
- A Web redirect URI of `http://localhost:5000/auth/redirect`.

# 4. The most important line: BACKEND\_SCOPE

Your code:

python

```python
BACKEND_SCOPE = os.getenv("BACKEND_SCOPE")
```

And later:

python

```python
flow = msal_app.initiate_auth_code_flow(
    scopes=[BACKEND_SCOPE],
    redirect_uri=FRONTEND_REDIRECT_URI,
)
```

This is where your two app registrations connect.

Let's say your backend has:

- Client ID: `21764100-4871-4735-b89d-7ca4312b28ab`
- Exposed API scope: `access_as_user`

Your frontend requests:

text

```text
api://21764100-4871-4735-b89d-7ca4312b28ab/access_as_user
```

What does this mean?

Break it into three parts:

## api://21764100-4871-4735-b89d-7ca4312b28ab/access\_as\_user

api://

Identifies the API resource.

21764100-4871-4735-b89d-7ca4312b28ab

Identifies which application owns the API.

access\_as\_user

Identifies the delegated permission (scope) exposed by that API.

This string must match your backend's Entra registration.

### Where do you configure this?

Go to:

Entra ID → App registrations → obo-backend → Expose an API

You should see something like:

Expose an API

Application ID URI

`api://21764100-4871-4735-b89d-7ca4312b28ab`

Scopes defined by this API

`access_as_user`

Enabled

Who can consent?

`Admins and users` (or your chosen consent policy)

Admin consent display name

`Access backend API as the signed-in user`

Your frontend is asking Entra ID:

> Please issue me an access token that allows me to call obo-backend as the signed-in user.

That is the purpose of `BACKEND_SCOPE`.

### Don't confuse these two permissions

| Permission | Configured in | Purpose |
| --- | --- | --- |
| `access_as_user` | obo-backend → Expose an API | Frontend calls backend |
| `User.Read` | obo-backend → API permissions → Microsoft Graph | Backend calls Graph |

These permissions are for different API resources.

# 5. What happens when the user clicks Sign in?

Your route:

python

```python
@app.get("/login")
def login():
    msal_app = build_msal_app()

    flow = msal_app.initiate_auth_code_flow(
        scopes=[BACKEND_SCOPE],
        redirect_uri=FRONTEND_REDIRECT_URI,
    )

    session["auth_flow"] = flow

    return redirect(flow["auth_uri"])
```

Let's visualize it.

Step 1 — Flask

User clicks Sign in.

Step 2 — MSAL

`initiate_auth_code_flow()` creates an authorization request.

Step 3 — Entra ID

Shows the Microsoft sign-in screen and processes the requested scope.

Step 4 — Redirect

Entra ID sends the browser to:

`http://localhost:5000/auth/redirect`

With an authorization code (assuming successful authentication).

An important detail: the authorization code is not an access token.

It is a temporary credential that your Flask application exchanges for tokens.

Your `initiate_auth_code_flow()` also manages important protocol details such as state and PKCE, so retain the flow information for the callback.

# 6. What happens in `/auth/redirect`?

Your code:

python

```python
@app.get("/auth/redirect")
def auth_redirect():
    flow = session.get("auth_flow", {})

    msal_app = build_msal_app()

    result = msal_app.acquire_token_by_auth_code_flow(
        flow,
        request.args
    )

    if "access_token" not in result:
        return jsonify({"error": "login failed", "detail": result}), 400

    session["user_at"] = result["access_token"]

    return redirect(url_for("call_api"))
```

This is where the authorization code gets exchanged for tokens.

MSAL sends a request to Entra ID's token endpoint using:

- Frontend client ID.
- Frontend client secret.
- Authorization code.
- Redirect URI.
- Requested scope.

Entra ID returns an access token for the backend API.

What your frontend receives

Access token## Audience = obo-backend

This is the token that your backend will validate and use as its OBO assertion.

Example decoded claims

json

```json
{
  "aud": "api://backend-client-id",
  "scp": "access_as_user",
  "tid": "your-tenant-id",
  "oid": "user-object-id"
}
```

Remember: this token is not a Microsoft Graph token yet.

It is a token for your own backend.

# 7. How does Flask call your backend?

Your code:

python

```python
@app.get("/call")
def call_api():
    user_at = session.get("user_at")

    if not user_at:
        return redirect(url_for("login"))

    resp = requests.get(
        f"{API_BASE}/api/me",
        headers={
            "Authorization": f"Bearer {user_at}"
        }
    )

    session["me_json"] = resp.json()

    return redirect(url_for("index"))
```

This is the bridge between the frontend and backend.

Your Flask application sends:

http

```http
GET http://localhost:5001/api/me

Authorization: Bearer <frontend-access-token>
```

The backend receives the token and should validate it.

It should check:

- Signature: Was the token issued by a trusted Entra ID signing key?
- Issuer: Is it from the expected tenant?
- Audience: Is it intended for `obo-backend`?
- Scope: Does it contain `access_as_user`?
- Expiration: Is it still valid?

Only after validation should your backend use the token in an OBO exchange.

## 8. Now connect this to your original AADSTS65001 issue

Here is where your previous problem fits into the architecture.

Your two app registrations should look like this:

App registration 1: frontend-app

Client applicationAPI permissions

`obo-backend`

Delegated

`access_as_user`

App registration 2: obo-backend

Resource API and OBO clientExpose an API

`access_as_user`

API permissions

`Microsoft Graph`

Delegated

`User.Read`

Consent granted

The relationship is:

1. `frontend-app` requests `access_as_user` from `obo-backend`.
2. `obo-backend` requests `User.Read` from Microsoft Graph.
3. Entra ID issues the first access token to the frontend.
4. The backend exchanges that token for a Graph access token.
5. Graph accepts the new token if its claims and permissions are valid.

This explains why granting `User.Read` fixed your earlier error: it established the downstream delegated permission grant required by the OBO exchange.

# 9. Complete mapping: Python code vs Entra settings

Use this as your reference when configuring the two registrations.

| Your Python code | Entra app registration |
| --- | --- |
| `TENANT_ID` | Frontend tenant ID |
| `FRONTEND_CLIENT_ID` | frontend-app → Application ID |
| `FRONTEND_CLIENT_SECRET` | frontend-app → Certificates & secrets |
| `FRONTEND_REDIRECT_URI` | frontend-app → Authentication → Web redirect URI |
| `BACKEND_SCOPE` | obo-backend → Expose an API → Scope |
| `API_BASE` | Your backend server address |
| `ConfidentialClientApplication` | Frontend is a confidential web client |
| `initiate_auth_code_flow()` | Authorization Code Flow |
| `acquire_token_by_auth_code_flow()` | Exchange authorization code for tokens |
| `Authorization: Bearer user_at` | Frontend sends backend access token |

There is one more important configuration that isn't visible in your frontend code:

The backend's MSAL OBO configuration.

That is where `obo-backend` uses its own client credentials and requests the Graph `User.Read` scope.

# 10. Two things I would improve in your code

Your code is good for learning, but there are two security considerations.

### A. Don't store access tokens in Flask's default session

You currently have:

python

```python
session["user_at"] = result["access_token"]
```

By default, Flask stores session data in a client-side cookie.

The cookie is signed to prevent tampering, but it is not encrypted. This means the access token can be readable by the browser user.

For a safer implementation:

- Use server-side sessions with Redis or another session store.
- Keep access tokens in a server-side MSAL token cache.
- Store only a session identifier in the browser cookie.

### B. Don't use a development secret in production

You currently have:

python

```python
app.secret_key = os.getenv("FLASK_SECRET", "dev-secret")
```

Remove the fallback in production. Use a strong random secret stored securely, disable Flask debug mode, and use HTTPS.

# 11. Test your understanding

Let's see if the relationships are clear.

OBO knowledge check

0/4 answered

1. Which permission does your frontend request when executing initiate\_auth\_code\_flow()?

Microsoft Graph User.Read

obo-backend access\_as\_user

Azure Key Vault access

2. What should the audience (aud) of user\_at identify?

Microsoft Graph

frontend-app

obo-backend

3. Where is Microsoft Graph User.Read configured?

frontend-app → API permissions

obo-backend → API permissions

frontend-app → Redirect URIs

4. Which token does the backend use as its OBO assertion?

Frontend ID token

Frontend access token for obo-backend

Graph access token

 Check my answers

My recommendation: Learn this architecture in this order:

1. Understand the frontend app registration.
2. Understand `access_as_user` and the incoming JWT.
3. Understand how the backend validates that JWT.
4. Understand how the backend uses OBO.
5. Understand why Graph requires a separate `User.Read` delegated permission and a separate access token.

Once you understand the distinction between the two app registrations and the two access tokens, OBO becomes much easier to reason about.