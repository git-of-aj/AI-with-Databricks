## To run
```py
uv run python -m uvicorn app:app --reload --port 8000
uvicorn app:app --reload --port 8000
```
# Learn:
- Pydantic
- asynchronous 
- multi-thread coding 

# Azure Config
### ACA:
- FOllow [DOCS](https://learn.microsoft.com/en-us/azure/developer/azure-mcp-server/how-to/deploy-remote-mcp-server-on-behalf-of?tabs=csharp)

- After creation 
```txt
--transport, http, --outgoing-auth-strategy, UseOnBehalfOf, --mode, consolidated, --namespace, compute, --namespace, appservice, --namespace, functionapp, --namespace, acr, --namespace, applicationinsights, --namespace, appconfig, --namespace, monitor, --namespace, role, --namespace, pricing, --namespace, optimization, --namespace, subscription, --namespace, group, --namespace, resourcehealth, --namespace, insights, --namespace, storage
```

----------- OBO research =----------
need access to backend_API

- OAuth delegation works well when an application directly calls a backend API.
- OBO is a way to preserve the user’s identity while reissuing a token that is valid for a different resource and constrained to what both the user and the calling service are allowed to do.
- The classic OBO is impersonation; the agent OBO is delegation. OAuth 2.0 Token Exchange RFC spec describe it very clear. 

> My App Flow is: frontend app ==> backend app ==> Azure API

- In an On-Behalf-Of (OBO) authentication flow, a user assertion is the proof or token representing the signed-in user that a middle-tier service or client presents to an authorization server to obtain a new, delegated token for a downstream resource. It proves who the original user is and what delegated context applies without exposing the user's credential

### My notes on OBO based on tutorial : ms docs
- ACA that runs MCP server <==> azure mcp server app registration (API)
- MCP server app registration has federated cred linked to ACA managed identity
- MCP Server has below API permissions: 
Azure Service Management => user_impersonation => Delegated => consent granted 
Azure Storage ==> user_impersonation ==> Delegated ==> consent granted 
- MCP Server exposed scope => Mcp.Tools.ReadWrite
- MCP Server app registration authorized => Client app registration

**MCP Client**
- It has redirect URI from Foundry custom MCP tool
- API permissions ==> MCP Server App registration => Mcp.Tools.ReadWrite => Admin consent 
- Client is NOT Exposed as API
- List of all namespace available in az mcp server: https://learn.microsoft.com/en-us/azure/developer/azure-mcp-server/tools/

==================================== 