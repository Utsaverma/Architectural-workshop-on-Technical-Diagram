# AI & MCP notes

The record of the AI- and MCP-assisted work for the bonus (`assignment.md` §5.7, DEL-03). TASK-07 writes the sections "MCP setup/configuration", "Review findings" and "Limitations encountered". Later tasks add the other DEL-03 sections.

## MCP setup/configuration

| Item | Value |
|---|---|
| AI host and MCP client | Claude Code desktop app, Code tab (the MCP client is built into the host) |
| MCP server | `@peng-shawn/mermaid-mcp-server`, version **0.3.0** (MIT), a community Mermaid server. It reports itself as `mermaid-mcp-server` 0.3.0 when the host connects. |
| Chosen by | the human (log `20261202T051944Z-human-TASK-07-blocker-1`) |
| Transport | stdio: a local process started with `npx`, no hosted service and no account |
| Tool | `generate`: renders Mermaid code to SVG or PNG with the Mermaid library it bundles, in a headless Chrome driven by Puppeteer. Parameters: `code` (required), `outputFormat` (`png` or `svg`), `theme`, `backgroundColor`, `name`, `folder`. Its source (`dist/index.js`) returns a Mermaid parse or render failure as a tool error (`isError`) with the text "Mermaid syntax error: …". |
| Secrets | none: the server needs no token or API key, so `env` is empty. A secret, if one is ever needed, goes in as an environment-variable placeholder, never as a value. |
| Configured | 2026-12-02T05:20:06Z (UTC), commit `d9677ab`. First connection: 2026-12-02T05:26:25Z. |

**Why this server.** The human chose a local community Mermaid MCP server, run with `npx` at a pinned version so the diagram sources stay on this machine (`research.md` R-09), and then picked this one. It renders with Mermaid 12.x, the same major version as the project's renderer, and returns Mermaid parse errors, so it can both render and validate (AI-01). Its 0.3.0 release (2026-10-22) is the `latest` tag.

**Considered and not chosen.** The lane's first pick at T033 was `@rtuin/mcp-mermaid-validator` 0.7.0 (configured at 2026-12-02T05:11:35Z, replaced in commit `d9677ab`). It validates through Mermaid CLI `^11.4.2`, a major version behind the project's pinned CLI 12.2.0, and its last release is from 2025-08-26. Its registry metadata stays in the evidence file, labelled. `mcp-mermaid` (latest 0.4.1, renders through Playwright) was also looked at at T033, through registry metadata only.

**Configuration** (project scope, committed as [`.mcp.json`](../.mcp.json)):

```json
{
  "mcpServers": {
    "mermaid": {
      "type": "stdio",
      "command": "npx",
      "args": [
        "-y",
        "@peng-shawn/mermaid-mcp-server@0.3.0"
      ],
      "env": {}
    }
  }
}
```

**Setup steps actually used.**

1. T033: the lane read the registry metadata of `@rtuin/mcp-mermaid-validator@0.7.0` without installing it and configured it in `.mcp.json`. The run paused at plan step 1a, because no MCP tools were loaded in the session that drove the lane.
2. The human chose `@peng-shawn/mermaid-mcp-server@0.3.0` instead, and chose to run the tool-call step in a separate Claude Code session started in the lane's folder, so that the host loads that folder's `.mcp.json` (log `20261202T051944Z-human-TASK-07-blocker-1`). The driving session changed `.mcp.json` to the configuration above (commit `d9677ab`). The version is pinned in the `npx` argument; `-y` skips npx's install prompt.
3. A new Claude Code session started in the lane folder. The host started the project server `mermaid`: `npx` downloaded the package and its dependencies from the npm registry into the npx cache (network use under the human's go-ahead, log `20261202T045949Z-human-mcp-go-ahead`). The host's MCP log shows the stdio connection at 2026-12-02T05:26:25Z, after 11.9 s, with `"serverVersion":{"name":"mermaid-mcp-server","version":"0.3.0"}`.
4. Checked that the `generate` tool was loaded, then called it through MCP on the five core sources (T034, 2026-12-02T05:27:44Z to 05:29:20Z). All five calls returned an SVG, none returned `isError`. Times, hashes of the code passed, results and transcript excerpts: [`evidence/TASK-07-mcp-tool-calls.md`](evidence/TASK-07-mcp-tool-calls.md). One returned SVG is kept as evidence: [`evidence/TASK-07-mcp-generate-c1-context.svg`](evidence/TASK-07-mcp-generate-c1-context.svg). Nothing in `rendered/**` was replaced.
5. Read the registry metadata of the chosen version and the versions `npx` resolved (2026-12-02T05:30Z): [`evidence/TASK-07-mcp-server-registry.txt`](evidence/TASK-07-mcp-server-registry.txt). The tarball integrity `sha512-CcJV+IcW5YSUj55wfoKFGYtjazzKHJGgxbp4j84x53uzC25BBhYeRSkRbw7k6gcILE83bBz98pUUay6R+8jH6A==` in the npx lockfile equals the registry's.

Status: T033 and T034 done. The AI review of the five views (T035) comes next.

## Review findings

Not started. The AI review of the five views (T035) runs after the MCP tool call (T034).

## Limitations encountered

- **A different Mermaid from the project's.** The server's range `mermaid ^12.2.0` resolved to Mermaid **12.4.1**, while the project pins Mermaid CLI 12.2.0 with Mermaid **12.3.0** (`package.json`, `package-lock.json`). An MCP result is a second opinion. The project's own render (`scripts/render.py` with the pinned `mmdc`) and the gate's render check (contract G-8) stay authoritative, so the MCP SVGs are not committed as renders.
- **The pin covers the server only.** `npx` fixes `@peng-shawn/mermaid-mcp-server` at 0.3.0, but its dependencies are ranges (`mermaid ^12.2.0`, `puppeteer ^25.15.0`, `@modelcontextprotocol/sdk ^1.6.1`, `import-meta-resolve ^4.1.0`). On this start they resolved to 12.4.1, 25.19.0, 1.32.2 and 4.2.0 (237 packages). No lockfile fixes that tree, so it can change on a later fresh start.
- **Puppeteer may download its own Chrome.** The server renders in a headless Chrome driven by Puppeteer, which can download a Chrome build into `~/.cache/puppeteer`, outside the repository and with network use. That folder held Chrome builds 157.0.8103.50 (created 2026-12-01T10:02:28Z) and 158.0.8127.88 (created 2026-12-02T05:01:47Z), both before this session's `npx` install (2026-12-02T05:26:16Z), so no new build folder appeared during T034. This lane did not trace which install fetched which build.
- **The host caps tool output in the conversation.** Four of the five SVGs (67,643 to 96,208 characters) were over Claude Code's limit. For those, the host showed "Error: result … exceeds maximum allowed tokens" and saved the full response to a file. That is the host's message, not a tool error (the host's MCP log reports success), but a reader of a transcript can mistake it for a failed call.
- **The exact argument is not echoed.** The tool result does not repeat the code it received. The evidence gives each source file's sha256, with and without its final newline, because whether the host kept that newline cannot be seen from the result.
- **Checked by structure, not by eye.** The returned SVGs were checked for a well-formed start and end, the diagram type, the title text and the absence of an error marker. Nobody compared them visually with the committed renders.
- **Supply chain checked lightly.** It is a community package with one listed maintainer. This task read its registry metadata and the request handler in its installed `dist/index.js`, not its README or its dependencies.
