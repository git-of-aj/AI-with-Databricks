Based on our troubleshooting, this is the final Dockerfile I recommend. It preserves Microsoft's original executable and entrypoint, uses namespace mode, and explicitly configures HTTP to listen on all interfaces at port 8000.

## 1. Final Dockerfile

dockerfile

```dockerfile

FROM mcr.microsoft.com/azure-sdk/azure-mcp:latest

# Bind ASP.NET Core to all container interfaces
ENV ASPNETCORE_URLS=http://0.0.0.0:8000

# Override the image's default HTTP port
ENV ASPNETCORE_HTTP_PORTS=8000

# Azure MCP HTTP port
EXPOSE 8000

# Preserve the original image ENTRYPOINT:
# ./server-binary server start
# Only override its arguments.
CMD ["--transport", "http", "--mode", "namespace"]
```

Why this configuration works:

- Preserves the original `ENTRYPOINT=["./server-binary","server","start"]`.
- Uses `--mode namespace`.
- Uses HTTP transport rather than STDIO.
- Explicitly binds to `0.0.0.0:8000`.
- Overrides the default HTTP port of 8080.

This matches the .NET hosting configuration documented by Microsoft.

Microsoft Learn

+1

## 2. Build the image

bash

```bash
docker build --no-cache -t azure-mcp-http:latest .
```

## 3. Run the container

bash

```bash
docker rm -f azure-mcp-server 2>/dev/null || true

docker run -d \
  --name azure-mcp-server \
  --restart unless-stopped \
  -p 8000:8000 \
  --env-file /home/aj/mcp-code/.env \
  azure-mcp-http:latest
```

## 4. Verify the configuration

bash

```bash
docker inspect azure-mcp-server \
  --format 'Entrypoint={{json .Config.Entrypoint}} Cmd={{json .Config.Cmd}}'
```

Expected:

text

```text
Entrypoint=["./server-binary","server","start"]
Cmd=["--transport","http","--mode","namespace"]
```

Check the listener:

bash

```bash
docker exec azure-mcp-server sh -c \
  'cat /proc/net/tcp'
```

Expected listener:

text

```text
00000000:1F40
```

## 5. Connect your MCP client

Azure MCP Server

HTTP

MCP endpoint

`http://localhost:8000/mcp`

Copy URL

| Configuration | Value |
| --- | --- |
| Transport | HTTP |
| Mode | Namespace |
| Container port | 8000 |
| Host port | 8000 |
| Authentication | Microsoft Entra |

Important: The listener configuration is verified from your previous output, but successful MCP initialization and authentication still need to be tested. Keep incoming authentication enabled.

You can inspect startup logs with:

bash

```bash
docker logs -f azure-mcp-server
```

This is the Dockerfile I would keep as your baseline.