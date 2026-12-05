Suppose 100 requests arrive at your FastAPI application.

The event loop can manage many concurrent asynchronous tasks.

- CPU: Used when Python executes actual instructions.
- Memory: Used to maintain application state, request data, task objects, buffers, etc.
- Waiting: When tasks wait for database or network responses, they generally don't continuously consume CPU.

This is why asynchronous programming is particularly useful for I/O-intensive application

| Concept | Restaurant Analogy |
|----------|-------------------|
| Process | Restaurant building |
| Thread | Worker inside the restaurant |
| Event Loop | Manager deciding which task should be handled next |
| Async Task | Orders being processed |
| CPU | The actual work being performed |

```
PID: 12345
Process: Python / Uvicorn
Memory: Allocated
CPU: Used when executing instructions

uvicorn main:app --host 0.0.0.0 --port 8000
     |
     V
Operating System
    |
    └── Python Process (PID 12345)
            |
            ├── Main Thread
            |      |
            |      └── Event Loop
            |              |
            |              ├── Task A
            |              ├── Task B
            |              └── Task C
            |
            └── Other threads (if created)
```

- `from __future__ import annotations` – Allows type hints to be evaluated lazily, supporting forward references.
```py
class Employee:
    def get_manager(self) -> Manager:
        pass

class Manager:
    pass
# This can cause a NameError because Python encounters Manager before it has been defined.
# --------------
from __future__ import annotations

class Employee:
    def get_manager(self) -> Manager:
        pass

class Manager:
    pass
```
- `json` – Converts Python objects to JSON and parses JSON data.
- `os` – Interacts with the operating system, including environment variables and file paths.
- `uuid` – Generates unique identifiers (UUIDs).
- `Path` – Provides an object-oriented way to work with file and directory paths.
- `Any` – Allows a variable or parameter to accept any data type.
- `logging` – Records application events, warnings, and errors.

- `httpx2` – Handles HTTP requests and communication with web APIs (assuming this is a custom or third-party module). Supports both Sync + Async
> Yes! requests and httpx2 do essentially the same job: they allow Python applications to communicate with other servers over HTTP.
- The main difference is that HTTPX2 supports asynchronous HTTP requests natively, while the popular requests library is synchronous.
- `msal` – Microsoft Authentication Library; handles authentication with Microsoft identity services.
- `load_dotenv` – Loads environment variables from a `.env` file.
#### FastAPI Sub modules: 
- `FastAPI` – Creates APIs and web applications using Python.
- `HTTPException` – Raises HTTP errors with specific status codes and messages.
- `Request` – Provides access to incoming HTTP request data.
- `run_in_threadpool` – Runs synchronous functions in a separate thread without blocking the asynchronous event loop.
> A thread is the smallest unit of execution within a process. In simple words, a thread is like a worker inside a running application (process) who performs a particular task.

| Programming Concept | Restaurant Example |
|---------------------|--------------------|
| Process | Restaurant |
| Thread | Waiter |
| Task | Taking an order |
| Multiple Threads | Multiple waiters working simultaneously |

**Example**:

| Waiter | Responsibility |
|---------|---------------|
| Waiter 1 | Takes orders |
| Waiter 2 | Serves food |
| Waiter 3 | Collects payments |

**Explanation:**  
All three waiters work independently within the same restaurant, just as multiple threads operate independently within the same process.
-  MSAL is synchronous, so execute it outside the event-loop thread to avoid blocking
- A process can have multiple threads working on different tasks.

- `FileResponse` – Sends files as HTTP responses.
- `RedirectResponse` – Redirects users to another URL.
- `BaseModel` – Defines and validates data models using Pydantic.
- `Field` – Defines additional validation rules and metadata for Pydantic model fields.
- `SessionMiddleware` – Manages user sessions using cookies.
- `AsyncOpenAI` – Provides asynchronous access to OpenAI APIs.
- `ClientSession` – Manages a client connection and communication session with an MCP server.
- `streamable_http_client` – Establishes an MCP client connection over HTTP using streamable HTTP transport.

---

- errors are structural mistakes (like syntax issues) that stop a program before it even runs, while exceptions are runtime issues that occur during execution and can be caught and handled
- Exception: ZeroDivisionError, TypeError, KeyError, FileNotFoundError
- Error: SyntaxError, IndentationError, TabError

```py
from starlette.middleware.sessions import SessionMiddleware

app.add_middleware(
    SessionMiddleware,
    secret_key="your-secret-key"
)
```
- [docs](https://starlette.dev/middleware/) SessionMiddleware in Starlette is used to maintain user session data across multiple HTTP requests.
> The problem is that HTTP is stateless. By default, the server does not automatically remember that the second request came from an authenticated user
Let's understand why we need it and what it actually does in a FastAPI application.

The problem: HTTP is stateless
1. Suppose a user logs into your application.
2. User sends username and password.
3. Your application validates the credentials.

- The user moves to another page and sends another request.

- Session management using signed cookies stores session payload data directly in the browser cookie along with a cryptographic signature (such as an HMAC or JWT signature) generated with a server-side secret key. On each request, the server verifies the signature to confirm the payload was not tampered with, avoiding a database lookup for basic session state


- MSAL Python (Microsoft Authentication Library), the decision between `ConfidentialClientApplication` and `PublicClientApplication` depends primarily on one question:
> Can your application securely store credentials that prove its identity to Microsoft Entra ID?
[MS Docs](https://learn.microsoft.com/en-us/python/api/msal/msal.application?view=msal-py-latest)
- My recommendation: For a FastAPI application where users log in through their Microsoft organizational accounts, use ConfidentialClientApplication with Authorization Code Flow.
- `PublicClientApplication`: Cannot securely protect a client secret or certificate.
- `ConfidentialClientApplication`: Can securely protect a client secret or certificate on a trusted server.

- API SCOPE:: 
In OAuth 2.0 and OpenID Connect (OIDC), `offline_access` is a scope that lets an application get a refresh token so it can obtain new access tokens without the user logging in again or being actively present.

- httpx.timeout in my code : 30 = Default timeout for all operations. || 300 = Special, extended timeout specifically for reading response data.