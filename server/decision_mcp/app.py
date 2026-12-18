"""Stateless Streamable HTTP transport with optional OAuth-protected tools."""

import asyncio
import base64
import hashlib
import os
import sqlite3
from contextlib import asynccontextmanager
from urllib.parse import urlsplit

import jwt
from cryptography.exceptions import InvalidTag
from mcp import types
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from mcp.server.transport_security import TransportSecuritySettings
from pydantic import ValidationError
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

from . import __version__
from .calculations import PUBLIC
from .memory import DELETE, READ, WRITE, Journal

SCOPES = {
    name: "decisions:" + action
    for action, tools in (("read", READ), ("write", WRITE), ("delete", DELETE))
    for name in tools
}
LOCAL = "http://127.0.0.1:8000/mcp"
METADATA = "/.well-known/oauth-protected-resource"


def endpoint(url):
    parts = urlsplit(url)
    if (
        not parts.hostname
        or parts.username is not None
        or parts.query
        or parts.fragment
        or '"' in url
        or any(c.isspace() for c in url)
        or (
            parts.scheme != "https"
            and not (parts.hostname == "127.0.0.1" and parts.scheme == "http")
        )
    ):
        raise ValueError("Expected HTTPS endpoint or local loopback")
    return parts


class Auth:
    def __init__(self, issuer, jwks):
        if any(endpoint(url).scheme != "https" for url in (issuer, jwks)):
            raise ValueError("HTTPS required for OAuth")
        self.issuer = issuer
        self.keys = jwt.PyJWKClient(jwks, timeout=5)

    def owner(self, header, audience, scope):
        scheme, _, token = header.partition(" ")
        if scheme.lower() != "bearer" or not token:
            raise jwt.InvalidTokenError()
        key = self.keys.get_signing_key_from_jwt(token).key
        claims = jwt.decode(
            token,
            key,
            algorithms=["RS256"],
            audience=audience,
            issuer=self.issuer,
            options={"require": ["iat", "exp", "iss", "sub", "aud"]},
        )
        scopes = claims.get("scope")
        if not claims["sub"].strip() or not isinstance(scopes, str) or scope not in scopes.split():
            raise jwt.InvalidTokenError()
        return hashlib.sha256((self.issuer + "\0" + claims["sub"]).encode()).hexdigest()


def error(message, meta=None):
    return types.CallToolResult(
        content=[types.TextContent(type="text", text=message)], isError=True, _meta=meta
    )


def execute(model, arguments, journal, owner, write):
    try:
        inputs = model.model_validate(arguments)
        if owner is None:
            return inputs.run()
        if write and not inputs.confirmed:
            return error("Explicit confirmation required for this change.")
        with journal.transaction(owner, write) as records:
            result = inputs.run(records)
            if write and "id" in result:
                return {key: result[key] for key in ("id", "revision", "kind", "expires")}
            return result
    except ValidationError as exc:
        fields = {
            str(e["loc"][0])
            for e in exc.errors(include_input=False)
            if e["loc"] and e["loc"][0] in model.model_fields
        }
        return error("Check input values and bounds. " + ", ".join(sorted(fields)))
    except (sqlite3.Error, InvalidTag):
        return error("Journal unavailable.")
    except ValueError as exc:
        # Domain errors contain fixed messages only.
        return error(str(exc))


class Transport:
    def __init__(self, manager):
        self.manager = manager

    async def __call__(self, scope, receive, send):
        await self.manager.handle_request(scope, receive, send)


def tool_server(url, auth, journal):
    # Only the dedicated process transport may use a single local owner.
    local = url is None and journal is not None
    origin = url.removesuffix("/mcp") if url else None
    server = Server("pm-decision-intelligence", version=__version__)
    models = PUBLIC | READ | WRITE | DELETE if journal else PUBLIC

    @server.list_tools()
    async def tools():
        result = []
        for name, model in models.items():
            schemes = [
                {"type": "oauth2", "scopes": [SCOPES[name]]}
                if name in SCOPES and not local
                else {"type": "noauth"}
            ]
            result.append(
                types.Tool(
                    name=name,
                    description=model.__doc__,
                    inputSchema=model.model_json_schema(),
                    annotations=types.ToolAnnotations(
                        readOnlyHint=name in PUBLIC or name in READ,
                        destructiveHint=name in DELETE,
                        idempotentHint=name not in WRITE,
                        openWorldHint=False,
                    ),
                    securitySchemes=schemes,
                    _meta={"securitySchemes": schemes},
                )
            )
        return result

    @server.call_tool(validate_input=False)
    async def call(name: str, arguments: dict):
        if name not in models:
            return error("Tool unavailable.")
        owner = None
        if name in SCOPES and local:
            owner = "local"
        elif name in SCOPES:
            header = server.request_context.request.headers.get("authorization", "")
            scope = SCOPES[name]
            try:
                owner = await asyncio.to_thread(auth.owner, header, url, scope)
            except (jwt.PyJWTError, ValueError, TypeError, OverflowError):
                challenge = f'Bearer resource_metadata="{origin}{METADATA}/mcp", scope="{scope}"'
                return error(
                    "Sign in with the required permission.", {"mcp/www_authenticate": [challenge]}
                )
        return await asyncio.to_thread(
            execute, models[name], arguments, journal, owner, name in WRITE or name in DELETE
        )

    return server


@asynccontextmanager
async def retention(journal):
    async def cleanup():
        while True:
            await asyncio.sleep(3600)
            await asyncio.to_thread(journal.purge)

    async with asyncio.TaskGroup() as jobs:
        if journal:
            await asyncio.to_thread(journal.purge)
            task = jobs.create_task(cleanup())
        try:
            yield
        finally:
            if journal:
                task.cancel()


async def run_stdio(journal=None):
    server = tool_server(None, None, journal)
    async with retention(journal), stdio_server() as (reader, writer):
        await server.run(reader, writer, server.create_initialization_options())


def create_app(url=LOCAL, auth=None, journal=None):
    parts = endpoint(url)
    if parts.path != "/mcp" or bool(auth) != bool(journal):
        raise ValueError("Use /mcp and configure auth and storage together")
    origin = url.removesuffix("/mcp")
    server = tool_server(url, auth, journal)
    manager = StreamableHTTPSessionManager(
        app=server,
        stateless=True,
        json_response=True,
        max_request_body_size=131072,
        security_settings=TransportSecuritySettings(
            enable_dns_rebinding_protection=True,
            allowed_hosts=[parts.netloc],
            allowed_origins=[origin],
        ),
    )

    @asynccontextmanager
    async def lifespan(app):
        async with manager.run(), retention(journal):
            yield

    async def metadata(request):
        return JSONResponse(
            {
                "resource": url,
                "authorization_servers": [auth.issuer],
                "scopes_supported": sorted(set(SCOPES.values())),
                "bearer_methods_supported": ["header"],
            }
        )

    async def health(request):
        return JSONResponse({"status": "ok", "version": __version__})

    routes = [Route("/mcp", Transport(manager)), Route("/health", health)]
    if auth:
        routes.extend([Route(METADATA, metadata), Route(METADATA + "/mcp", metadata)])
    return Starlette(routes=routes, lifespan=lifespan)


def configured_app():
    url = os.getenv("PM_MCP_URL", LOCAL)
    required = ("PM_ISSUER", "PM_JWKS_URL", "PM_DATABASE", "PM_DATA_KEY")
    if not any(key in os.environ for key in (*required, "PM_RETENTION_DAYS")):
        return create_app(url)
    if not all(os.getenv(key) for key in required) or not os.path.isabs(os.environ["PM_DATABASE"]):
        raise ValueError("Set issuer, JWKS URL, absolute database path and data key together")
    auth = Auth(os.environ["PM_ISSUER"], os.environ["PM_JWKS_URL"])
    journal = Journal(
        os.environ["PM_DATABASE"],
        base64.b64decode(os.environ["PM_DATA_KEY"], validate=True),
        int(os.getenv("PM_RETENTION_DAYS", "365")),
    )
    return create_app(url, auth, journal)
