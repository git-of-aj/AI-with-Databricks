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
