import asyncio
import os

from anthropic import AsyncAnthropic
from anthropic.lib.tools.mcp import async_mcp_tool
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

# Model is read from the MODEL environment variable.
# Set it in your shell before running:
#
#   export MODEL="claude-haiku-4-5-20251001"   # fast, cost-efficient
#   export MODEL="claude-sonnet-4-6"            # balanced, strong reasoning
#   export MODEL="claude-opus-4-6"              # most capable (default)
#
MODEL = os.environ.get("MODEL", "claude-opus-4-6")

# The user prompt — change this to try different calendar tasks
USER_PROMPT = (
    "Schedule a 30-minute sync with alice@example.com and bob@example.com "
    "next Monday at 10am."
)


async def main():
    client = AsyncAnthropic()

    # Start the gws MCP server as a subprocess and connect over stdio.
    # gws exposes all Google Calendar API operations as MCP tools —
    # no hand-written schemas needed.
    server_params = StdioServerParameters(
        command="gws",
        args=["mcp", "-s", "calendar"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as mcp_client:
            await mcp_client.initialize()

            # Fetch available tools from the MCP server
            tools_result = await mcp_client.list_tools()
            print(f"Available tools: {[t.name for t in tools_result.tools]}\n")

            # Run the agent — tool_runner handles the agentic loop,
            # async_mcp_tool wraps each MCP tool for the Anthropic API
            final_message = await client.beta.messages.tool_runner(
                model=MODEL,
                max_tokens=4096,
                messages=[{"role": "user", "content": USER_PROMPT}],
                tools=[async_mcp_tool(t, mcp_client) for t in tools_result.tools],
            ).until_done()

            print("--- Claude's answer ---")
            for block in final_message.content:
                if block.type == "text":
                    print(block.text)


if __name__ == "__main__":
    asyncio.run(main())
