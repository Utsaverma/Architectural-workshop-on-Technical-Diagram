# AI & MCP notes

The record of the AI- and MCP-assisted work for the bonus (`assignment.md` §5.7, DEL-03). TASK-07 writes the sections "MCP setup/configuration", "Review findings" and "Limitations encountered". Later tasks add the other DEL-03 sections.

## MCP setup/configuration

| Item | Value |
|---|---|
| AI host and MCP client | Claude Code (the MCP client is built into the host) |
| MCP server | `@rtuin/mcp-mermaid-validator`, version **0.7.0** (MIT), a community Mermaid server |
| Transport | stdio: a local process started with `npx`, no hosted service and no account |
| Tool | `validateMermaid` with one parameter, `diagram` (Mermaid text). The provider's README says it validates the text with the Mermaid CLI and returns "Mermaid diagram is valid" plus a PNG, or an error message. |
| Secrets | none: the server needs no token or API key, so `env` is empty. A secret, if one is ever needed, goes in as an environment-variable placeholder, never as a value. |
| Configured | 2026-12-02T05:11:35Z (UTC) |

**Why this server.** The human chose a local community Mermaid MCP server, run with `npx` at a pinned version so the diagram sources stay on this machine (`research.md` R-09). This server validates through the Mermaid CLI, the same tool family as the project's renderer, which suits "validate or render" (AI-01). Its 0.7.0 release (2025-08-26) is the `latest` tag and is over a year old, and it has three runtime dependencies. Two other community servers were looked at through registry metadata only: `mcp-mermaid` (latest 0.4.1, renders through Playwright) and `@peng-shawn/mermaid-mcp-server` (0.3.0, released 2026-10-22, renders a PNG through Puppeteer).

**Configuration** (project scope, committed as [`.mcp.json`](../.mcp.json)):

```json
{
  "mcpServers": {
    "mermaid-validator": {
      "type": "stdio",
      "command": "npx",
      "args": [
        "-y",
        "@rtuin/mcp-mermaid-validator@0.7.0"
      ],
      "env": {}
    }
  }
}
```

**Setup steps.**

1. Read the package's registry metadata without installing it: `npm view @rtuin/mcp-mermaid-validator@0.7.0 name version description license homepage bin dependencies dist.integrity dist.unpackedSize --json`. The output, with the release dates and the `latest` tag, is in [`evidence/TASK-07-mcp-server-registry.txt`](evidence/TASK-07-mcp-server-registry.txt). The tarball integrity is `sha512-5G4h16SdZ5HFLJBTpTvfvaQUurWiPEnE/0aS9naV4N7rbglSJMcSnck1G8rp3OPHvB2x/VawLt+wqCVV3a3XNw==`.
2. Add the server to the project-scoped `.mcp.json` above. The version is pinned in the `npx` argument; `-y` skips npx's install prompt.
3. The human enables the server in the Claude Code session that drives the work (Claude Code asks before it starts a project-scoped server) and restarts the session if the host needs that. On the first start, `npx` downloads the package and its dependencies from the npm registry (network use under the human's go-ahead, log `20261202T045949Z-human-mcp-go-ahead`).
4. Check that the server is connected and the `validateMermaid` tool is loaded, then validate a core diagram through it (T034). The result is recorded here and in `docs/evidence/`.

Status: steps 1 and 2 done. Step 3 waits for the human (plan step 1a), so no MCP tool call has been made yet.

## Review findings

Not started. The AI review of the five views (T035) runs after the MCP tool call (T034).

## Limitations encountered

- **The pin covers the server only.** `npx` fixes `@rtuin/mcp-mermaid-validator` at 0.7.0, but its dependencies are ranges (`@mermaid-js/mermaid-cli ^11.4.2`, `@modelcontextprotocol/sdk ^1.10.2`, `zod ^3.24.3`). The resolved dependency tree is not locked and can change between first starts.
- **A different Mermaid CLI from the project's.** The server's range resolves to Mermaid CLI 11.x, while the project pins 12.2.0 (`package.json`). A result from the MCP tool is a second opinion; the gate's render check with the pinned renderer (contract G-8) stays authoritative.
- **Supply chain checked by metadata only.** It is a community package with one listed maintainer. This task read its registry metadata and README, not its source.
