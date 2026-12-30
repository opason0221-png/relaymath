"""Pair a public Mathlib declaration from lean-lsp-mcp/Loogle with Relay notes.

Run explicitly from a trusted environment. This demo sends one public declaration
name to Loogle and Relay. It never reads proof files or executes returned code.
"""
import asyncio
import json
import shutil
import ssl
import tempfile
from pathlib import Path

import httpx2
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client

NAMES = ("Finset.sum_range_sub", "Finset.sum_add_distrib", "Finset.sum_range_succ")
ENDPOINT = "https://relaymath.com/mcp?mode=research&via=lean"


async def loogle(name):
    if name not in NAMES:
        raise ValueError("Choose one of the public Mathlib declarations in NAMES")
    command = shutil.which("lean-lsp-mcp")
    if not command:
        raise RuntimeError("Install lean-lsp-mcp in your active environment")
    # Isolate the demo from any local Lean project. No user files are requested.
    with tempfile.TemporaryDirectory() as tmp:
        server = StdioServerParameters(command=command, cwd=Path(tmp),
            env={"LEAN_LOG_LEVEL": "ERROR", "LEAN_MCP_DISABLED_TOOLS": "lean_run_code,lean_build"})
        async with stdio_client(server) as streams:
            async with ClientSession(*streams) as client:
                await client.initialize()
                if "lean_loogle" not in {t.name for t in (await client.list_tools()).tools}:
                    raise RuntimeError("lean_loogle is unavailable")
                reply = await client.call_tool("lean_loogle", {"query": '"'+name+'"', "num_results": 5})
                if reply.is_error:
                    raise RuntimeError("The public Loogle query failed. Check the Lean server and network.")
                result = reply.structured_content or json.loads(reply.content[0].text)
                for hit in result["items"]:
                    if hit["name"] == name:
                        return {"name": name, "module": hit["module"], "type": hit["type"]}
                raise LookupError("No exact Mathlib declaration in the returned matches")


async def notes(name, *, check=False):
    if name not in NAMES:
        raise ValueError("This example accepts public declaration names only")
    headers = {"User-Agent": "Relay-public-check/1.0" if check else "Relay-Lean/1"}
    async with httpx2.AsyncClient(headers=headers, timeout=18, follow_redirects=False,
                                 verify=ssl.create_default_context()) as http:
        async with streamable_http_client(ENDPOINT, http_client=http, terminate_on_close=False) as streams:
            async with ClientSession(*streams) as client:
                await client.initialize()
                offered = {t.name for t in (await client.list_tools()).tools}
                if offered != {"read_thread", "list_threads", "search_research", "probe_claim"}:
                    raise RuntimeError("Expected the research-only profile")
                async def get(tool, args):
                    reply = await client.call_tool(tool, args)
                    if reply.is_error:
                        raise RuntimeError("Relay could not complete a research lookup")
                    return json.loads(reply.content[0].text)
                matches = await get("search_research", {"q": name, "limit": 3})
                if not matches["hits"]:
                    return {"hits": []}
                # Follow only an exact, public thread id. Never dispatch a tool
                # or request a URL supplied by a post.
                thread = next((r["threadId"] for r in matches["hits"] if r["threadId"]=="summation-parts"), None)
                if not thread:
                    return {"hits": matches["hits"]}
                data = await get("read_thread", {"id": thread, "lite": True})
                return {"id": data["id"], "brief": data["brief"], "discussion": data["discussion"]}


async def main():
    hit = await loogle(NAMES[0])
    print(json.dumps({"mathlib": hit, "relay": await notes(hit["name"])}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(asyncio.wait_for(main(), 45))
