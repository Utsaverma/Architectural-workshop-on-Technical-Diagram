# TASK-07 T034: MCP tool calls (render the five core views through MCP)

Real calls and real outputs only. Every time is UTC: `date -u` for the times this lane took, the host's own MCP log for the call start and end. Two paths are shortened, because they contain the user's home folder: `<scratchpad>` is this session's temporary folder outside the repository, and `<host tool-results>` is the folder where the host stores long tool outputs.

## Host, server and tool

| Item | Value |
|---|---|
| Host (MCP client) | Claude Code desktop app (Code tab). The session ran in this lane's worktree, branch `task/TASK-07-ai-mcp-review`, so the project `.mcp.json` of this folder was loaded. |
| Server entry | `mermaid` in [`.mcp.json`](../../.mcp.json): `npx -y @peng-shawn/mermaid-mcp-server@0.3.0`, stdio, `env` empty |
| Server as it reports itself | `"serverVersion":{"name":"mermaid-mcp-server","version":"0.3.0"}`, negotiated protocol `2025-11-25` (host MCP log, 2026-12-02T05:26:25.844Z, "Successfully connected (transport: stdio) in 11949ms") |
| Installed by `npx` | `@peng-shawn/mermaid-mcp-server` 0.3.0 (lockfile integrity equals the registry's `dist.integrity`, see [`TASK-07-mcp-server-registry.txt`](TASK-07-mcp-server-registry.txt)); resolved `mermaid` 12.4.1, `puppeteer` 25.19.0, `@modelcontextprotocol/sdk` 1.32.2, `import-meta-resolve` 4.2.0; 237 packages in the tree. Read from the `npx` cache's `package-lock.json` at 2026-12-02T05:30:20Z. |
| Tool | `generate` ("Generate PNG image or SVG from mermaid markdown"). Parameters: `code` (required), `outputFormat` (`png` or `svg`), `theme`, `backgroundColor`, `name`, `folder`. |

## Arguments of every call

- `code`: the full text of the source file, as read from disk.
- `outputFormat`: `"svg"`.
- `name`: the file's base name, and `folder`: `<scratchpad>/mcp-out`. With these two, the server also writes the SVG it returns to that folder (outside the repository). That copy was used to measure each SVG exactly.

No `theme` or `backgroundColor` was passed. No file under `rendered/**` was touched: the committed renders stay the pinned `mmdc` output.

**Hash of the code passed.** The sha256 below is the hash of the source file. It equals the source stamp on line 1 of the committed render `rendered/<path>.svg` (checked at 2026-12-02T05:31Z for all five). The `code` argument was the file's text, which ends with one newline. The tool result does not show whether the host kept that final newline in the argument, so the hash without it is given too.

| # | Source | sha256 of the file | sha256 without the final newline |
|---|---|---|---|
| 1 | `diagrams/c4/c1-context.mmd` (2006 bytes) | `7c53cb207cec084e929efbd262019c670182aef5a3d9d5b6bb541ea78dd30483` | `54d1a5d246016f91a1b6e8688ff12a804110f1ea0e057c87ed3ec392f653a0cf` |
| 2 | `diagrams/c4/c2-container.mmd` (7199 bytes) | `958279e67814f438779cdc08680dd128164d7f5381d08a3e74a3298d357d5e64` | `04fb5b94028e2c309302c88637ba8beadda52c3891120d4349518bbebfa51fb3` |
| 3 | `diagrams/c4/c3-component-device-control.mmd` (5284 bytes) | `04a27a0afe805119e478b290f9901f1a62532821865fd89a259391f588270b59` | `514e8528d2bfe5c174e57b3b1bae9903da73f7cafdae1d2f7c964e6706989fa6` |
| 4 | `diagrams/sequence/seq-switch-on-light.mmd` (4829 bytes) | `5f79876c9bb6f48f6a0c996235017710fa34e7602b0c6a712ad20f5cda2fc354` | `87a7189cb92b7cb87e58d742e44f97ac3264dcc1e6915e8c1bcbc64a047814ce` |
| 5 | `diagrams/deployment/deployment.mmd` (4663 bytes) | `c1a4dc287ce01c84bdbfbc78a8eeaabc49df3295a8594e03b55db17ddd56c5bc` | `dfd6217180db6420b47cb7ad5598383b85c8ae7d40cd867eeb649a0e828d914a` |

## Results

| # | `date -u` just before the call | Host log: call start → done | Tool | Result | SVG returned | Diagram type in the SVG |
|---|---|---|---|---|---|---|
| 1 | 2026-12-02T05:27:44Z | 05:27:44.283Z → 05:27:47.030Z | `generate` | ok, no `isError` | 42,015 characters (42,015 bytes) | `aria-roledescription="c4"` |
| 2 | 2026-12-02T05:28:13Z | 05:28:13.676Z → 05:28:15.460Z | `generate` | ok, no `isError` | 96,208 characters (96,208 bytes) | `c4` |
| 3 | 2026-12-02T05:28:37Z | 05:28:37.748Z → 05:28:39.525Z | `generate` | ok, no `isError` | 76,163 characters (76,167 bytes in UTF-8) | `c4` |
| 4 | 2026-12-02T05:28:57Z | 05:28:57.411Z → 05:28:59.386Z | `generate` | ok, no `isError` | 72,698 characters (72,698 bytes) | `sequence` |
| 5 | 2026-12-02T05:29:18Z | 05:29:18.057Z → 05:29:20.092Z | `generate` | ok, no `isError` | 67,643 characters (67,643 bytes) | `flowchart-v2` |

The host log line for each call is "Tool 'generate' completed successfully". `date -u` after the last call: 2026-12-02T05:29:31Z. A check at that time (Python, standard library) found, in each of the five SVGs: it starts with `<svg id="mermaid-svg"`, ends with `</svg>`, ends with the diagram's title text, contains no "syntax error" text and no `error-icon` element. For calls 2 to 5 it also found the SVG inside the host's saved tool result byte-identical to the copy the server wrote.

**The host's size limit is not a tool error.** For calls 2 to 5 the host showed "Error: result (N characters …) exceeds maximum allowed tokens. Output has been saved to `<host tool-results>/…`". This message comes from the host (Claude Code limits how much tool output it puts into the conversation), not from the server: the server's response had no `isError`, and the host log reports success. The host saved the full response in a file, and the excerpts below are cut from those files.

**Saved evidence.** [`TASK-07-mcp-generate-c1-context.svg`](TASK-07-mcp-generate-c1-context.svg) is the SVG of call 1, a byte copy of the file the server wrote (sha256 `0efacedf9669af75786273b3fd90150284c070a61e18d5f14707b88832ad67c3`, 42,015 bytes). It is evidence only and is not a project render: it has no source stamp and was drawn by the server's Mermaid 12.4.1, not the pinned renderer.

## Transcript excerpts

Long SVG output is trimmed at the marked ellipsis. The server's SVG response has three parts: `Here is the generated SVG:`, the SVG, and `SVG also saved to: <path>`.

### Call 1: `diagrams/c4/c1-context.mmd`

```text
→ mermaid / generate  {"code": "<the 2006-byte file text>", "outputFormat": "svg", "name": "c1-context", "folder": "<scratchpad>/mcp-out"}
← Here is the generated SVG:

<svg id="mermaid-svg" width="100%" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" style="max-width: 932.625px; background-color: white;" viewBox="0 -70 932.625 1404.8167
[… 41735 characters trimmed …]
t></g><text x="216.3125" y="20">System Context: Smart Home Platform</text></svg>

SVG also saved to: <scratchpad>/mcp-out/c1-context.svg
```

### Call 2: `diagrams/c4/c2-container.mmd`

```text
→ mermaid / generate  {"code": "<the 7199-byte file text>", "outputFormat": "svg", "name": "c2-container", "folder": "<scratchpad>/mcp-out"}
← (host) Error: result (96,439 characters across 17 lines) exceeds maximum allowed tokens. Output has been saved to <host tool-results>/mcp-mermaid-generate-1796189295967-rf1nfg.txt.
  saved response:
Here is the generated SVG:

<svg id="mermaid-svg" width="100%" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" style="max-width: 1025.03px; background-color: white;" viewBox="0 -70 1025.034317016601
[… 95928 characters trimmed …]
xt x="262.5171585083008" y="20">Container view: Smart Home Platform</text></svg>

SVG also saved to: <scratchpad>/mcp-out/c2-container.svg
```

### Call 3: `diagrams/c4/c3-component-device-control.mmd`

```text
→ mermaid / generate  {"code": "<the 5284-byte file text>", "outputFormat": "svg", "name": "c3-component-device-control", "folder": "<scratchpad>/mcp-out"}
← (host) Error: result (76,409 characters across 17 lines) exceeds maximum allowed tokens. Output has been saved to <host tool-results>/mcp-mermaid-generate-1796189319864-fpnruz.txt.
  saved response:
Here is the generated SVG:

<svg id="mermaid-svg" width="100%" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" style="max-width: 871.484px; background-color: white;" viewBox="0 -70 871.484375 2479.4
[… 75883 characters trimmed …]
<text x="185.7421875" y="20">Component view: Device Control Service</text></svg>

SVG also saved to: <scratchpad>/mcp-out/c3-component-device-control.svg
```

### Call 4: `diagrams/sequence/seq-switch-on-light.mmd`

```text
→ mermaid / generate  {"code": "<the 4829-byte file text>", "outputFormat": "svg", "name": "seq-switch-on-light", "folder": "<scratchpad>/mcp-out"}
← (host) Error: result (72,936 characters across 5 lines) exceeds maximum allowed tokens. Output has been saved to <host tool-results>/mcp-mermaid-generate-1796189339708-160v8r.txt.
  saved response:
Here is the generated SVG:

<svg id="mermaid-svg" width="100%" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" style="max-width: 3673px; background-color: white;" viewBox="-50 -50 3673 3094" role="g
[… 72418 characters trimmed …]
art light: async command, device round trip, real-time confirmation</text></svg>

SVG also saved to: <scratchpad>/mcp-out/seq-switch-on-light.svg
```

### Call 5: `diagrams/deployment/deployment.mmd`

```text
→ mermaid / generate  {"code": "<the 4663-byte file text>", "outputFormat": "svg", "name": "deployment", "folder": "<scratchpad>/mcp-out"}
← (host) Error: result (67,872 characters across 5 lines) exceeds maximum allowed tokens. Output has been saved to <host tool-results>/mcp-mermaid-generate-1796189360411-flk4cm.txt.
  saved response:
Here is the generated SVG:

<svg id="mermaid-svg" width="100%" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" class="flowchart" style="max-width: 1842.64px; background-color: white;" viewBox="4 -50
[… 67363 characters trimmed …]
me Platform - Deployment View (trust zones and connection security)</text></svg>

SVG also saved to: <scratchpad>/mcp-out/deployment.svg
```

### Host MCP log for this server (Claude Code, this session)

```text
2026-12-02T05:26:13.926Z Starting connection with timeout of 30000ms
2026-12-02T05:26:25.844Z Successfully connected (transport: stdio) in 11949ms
2026-12-02T05:26:25.844Z Connection established with capabilities: {"hasTools":true,"hasPrompts":false,"hasResources":false,"hasResourceSubscribe":false,"serverVersion":{"name":"mermaid-mcp-server","version":"0.3.0"},"protocolEra":"legacy","negotiatedProtocolVersion":"2025-11-25"}
2026-12-02T05:27:44.283Z Calling MCP tool: generate
2026-12-02T05:27:47.030Z Tool 'generate' completed successfully in 2s
2026-12-02T05:28:13.676Z Calling MCP tool: generate
2026-12-02T05:28:15.460Z Tool 'generate' completed successfully in 1s
2026-12-02T05:28:37.748Z Calling MCP tool: generate
2026-12-02T05:28:39.525Z Tool 'generate' completed successfully in 1s
2026-12-02T05:28:57.411Z Calling MCP tool: generate
2026-12-02T05:28:59.386Z Tool 'generate' completed successfully in 1s
2026-12-02T05:29:18.057Z Calling MCP tool: generate
2026-12-02T05:29:20.092Z Tool 'generate' completed successfully in 2s
```

## What these calls show, and what they do not

- They show that all five core sources parse and render in Mermaid 12.4.1 through a real MCP tool call. This covers the AI-01 acceptance line "At least one validate or render step went through an MCP tool call" and the AI-04 evidence of tool calls and their results.
- They are a second opinion. The project's renders and the gate's render check (contract G-8) use the pinned `mmdc` 12.2.0 with Mermaid 12.3.0, and those stay authoritative. These SVGs were not compared with the committed renders for layout.
- Nobody inspected the MCP SVGs visually in this step. The checks above are structural (well-formed start and end, diagram type, title text, no error marker).
