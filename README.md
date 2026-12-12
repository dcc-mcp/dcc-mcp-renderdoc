# DCC Buddy for RenderDoc

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/dcc-buddy-renderdoc-dark.svg">
    <img src="docs/assets/dcc-mcp-renderdoc.svg" alt="DCC Buddy for RenderDoc" width="600">
  </picture>
</p>

<!-- dcc-mcp-coverage-pointer:start -->
<!-- Generated from dcc-mcp-catalog.yml by scripts/generate_adapter_pointer.py in dcc-mcp/dcc-mcp-core. Do not edit by hand. -->
## Part of the DCC Buddy host matrix

**dcc-mcp-renderdoc** — RenderDoc capture and replay automation for DCC Buddy.

It is one of **49 host adapters** in the DCC Buddy catalog. Every adapter speaks the
same MCP protocol and builds on the same core runtime contract; each one exposes the
tools its own host needs on top of that.

- [All host adapters and install metadata](https://dcc-mcp.github.io/ecosystem)
- [Host matrix on the core README](https://github.com/dcc-mcp/dcc-mcp-core#readme)
- [Showcase](https://dcc-mcp.github.io/showcase)

This block is generated from the catalog entry in
[`dcc-mcp-catalog.yml`](https://github.com/dcc-mcp/dcc-mcp-core/blob/main/dcc-mcp-catalog.yml).
Re-run the generator after changing the catalog.
<!-- dcc-mcp-coverage-pointer:end -->

RenderDoc capture and replay automation for the DCC Model Context Protocol ecosystem.

The adapter is headless-first: it reuses the official `renderdoccmd` executable for capture and
conversion. Delayed capture uses RenderDoc's official Target Control API through the sibling
`qrenderdoc` bundled Python runtime, without foreground focus or synthetic keyboard input.

## Install and enable

Use the official DCCMCP CLI as the standard install and enable path. It provides the
catalog-backed install plan, adapter discovery, invocation, diagnostics, and session control;
`dcc-mcp-cli` remains a compatibility alias only for existing scripts.

```bash
# Linux/macOS
curl -fL https://raw.githubusercontent.com/dcc-mcp/dcc-mcp-cli/main/scripts/install-cli.sh -o install-cli.sh
sh ./install-cli.sh

# Windows PowerShell
Invoke-WebRequest https://raw.githubusercontent.com/dcc-mcp/dcc-mcp-cli/main/scripts/install-cli.ps1 -OutFile .\install-cli.ps1
.\install-cli.ps1
```

Keep the CLI current through its official release manifest and confirm that the refreshed
catalog offers a usable install plan for this adapter:

```bash
dccmcp update
dccmcp dcc-types
dccmcp install --dcc-type renderdoc --json
dccmcp list
dccmcp doctor
```

`update` stages a verified replacement for the next launch; it does not upgrade a running
gateway or adapter process. `dcc-types` reports release-catalog support, and the plan command
shows whether catalog installation is currently available. If the plan is available, repeat
it with `--execute` after reviewing it; otherwise continue with the adapter-owned path below.
`list` shows live sessions and `doctor` checks the connection and instance readiness.
RenderDoc is headless-first: start its adapter process with the adapter-owned
`dcc-mcp-renderdoc` command when no live `renderdoc` session appears in `dccmcp list`, and use
`dccmcp wait-ready --dcc-type renderdoc` to wait for that registered session before calling
tools.

Use the official CLI for discovery, invocation, diagnostics, and session control even when
the catalog cannot yet install this adapter. Search for a tool by task, then call it through
the gateway:

```bash
dccmcp search --query "<task>" --dcc-type renderdoc
dccmcp describe <tool-slug>
dccmcp call <tool-slug> --json '{"key":"value"}'
```

For a task-scoped improvement record, attach a stable session identifier with
`--agent-session-id <task-id>` and pass bounded evidence to the
`review_skill_improvement` prompt from `dcc-mcp-skills-creator`.

Each adapter instance uses an OS-assigned MCP port and registers it for CLI discovery. Connect
through the stable gateway at `http://127.0.0.1:9765/mcp`; set
`DCC_MCP_RENDERDOC_PORT` only when a fixed direct endpoint is required.

### Adapter-owned installation

Use the adapter-owned path only for RenderDoc-specific runtime acquisition, an
operator-managed RenderDoc binary, or direct MCP clients. Install the published wheel and
follow the [Install SOP](install.md), which covers supported versions, JSON doctor/verify,
upgrades, cache integrity, uninstall, and troubleshooting.

The adapter requires Python 3.9 or newer and `dcc-mcp-core` 0.22.2 or newer.
The executable dependency bump is tracked separately in
[pull request 50](https://github.com/dcc-mcp/dcc-mcp-renderdoc/pull/50); this branch keeps its
documentation and control path aligned with that reviewed baseline.

```bash
python -m pip install dcc-mcp-renderdoc
export DCC_MCP_RENDERDOC_CMD=/opt/renderdoc/bin/renderdoccmd
dcc-mcp-renderdoc install --json
dcc-mcp-renderdoc install --json --yes
dcc-mcp-renderdoc status --json
dcc-mcp-renderdoc doctor --json
dcc-mcp-renderdoc verify --json
```

On Windows, set `DCC_MCP_RENDERDOC_CMD` to `renderdoccmd.exe`. `doctor` is a compatibility
preflight. `install`, `status`, `verify`, `uninstall`, and `upgrade` use the receipt-backed
Install SOP v1 contract; mutating verbs plan unless `--yes` is supplied.

## Agent workflows

- Launch a game or test executable under RenderDoc and wait for a typed `.rdc` capture.
- Trigger a capture through official Target Control after a configurable delay.
- Inject into a process that had to be launched by a platform client, then trigger and collect a capture.
- Reject no-work captures with actionable diagnostics while preserving the `.rdc` artifact.
- Inspect capture driver, machine identity, chunk version, frame-work and Present counts, and representative calls.
- Export a capture thumbnail for visual review.
- Export Chrome trace JSON for timeline tooling.
- Convert a capture to RenderDoc XML or Chrome trace JSON for downstream tooling.
- Report which RenderDoc backends are reachable — the `renderdoccmd` baseline and the deep
  `renderdoc.pyd` replay backend driven through `qrenderdoc` — and which capabilities they unlock.
- Inspect a capture through deep replay: describe it, search and page the action tree, inspect one
  event, enumerate resources and their usage, and read pipeline state, shader reflection, shader
  source and disassembly, constant buffer values, and texture and buffer contents.

The capture tool launches only the explicit executable and arguments supplied by the caller; it
never invokes a shell. Analysis and replay read the `.rdc` input. Use a separate output path to
avoid overwriting an input capture. Deep replay runs inside an isolated RenderDoc profile and
reports how to enable the backend when `qrenderdoc` is absent.

Besides capture files, tools can write caller-specified outputs: `export_thumbnail`,
`export_timeline`, `convert_capture`, `export_drawcall_resources`, and `export_mesh` export files;
`get_texture_data` and `get_buffer_data` write when `output_file` is supplied; and `diff_draws`,
`diff_captures`, `assert_pixels`, and `analyze_overdraw` can write heatmaps via `output_file`.
Replay and comparison also use temporary files internally.

Pass `trigger_after_secs` to `capture_program` for a Target Control trigger. This requires
`qrenderdoc` beside `renderdoccmd`. The official RenderDoc runtime supports Windows and Linux;
macOS is covered only by this project's Python unit tests. Linux Target Control requires an X or
Wayland display, so headless hosts must run under Xvfb (or explicitly configure a working Qt
platform). The official Linux archive does not bundle Qt's `offscreen` platform plugin. Each
sidecar uses an isolated Qt data profile with RenderDoc analytics explicitly opted out, preventing
the first-run consent dialog without reading or changing the user's qrenderdoc configuration.

When a launcher creates the rendered child process, set `hook_children=true` and pass
`trigger_process_name`. The adapter first checks the launched target itself; if its name does not
match, it follows only that target's official `NewChild` messages to find a unique named child. A
child name without child hooking fails before launch. Use `capture_process` only when the target is
already running; late injection may not capture graphics devices created before RenderDoc was
attached.

## Real CI

CI downloads only the repository-pinned Linux RenderDoc archive and verifies its SHA-256 before
extraction. It compiles a small OpenGL program, requests a real frame through Target Control under
Xvfb using Qt's bundled `xcb` platform, asserts the structured trigger mode, calls the MCP analysis
tool against the resulting `.rdc`, and verifies thumbnail and timeline exports. CI also validates
all standard lifecycle receipts against the Install SOP v1 JSON schema, proves stable failure exits
without downloading, and exercises install/status/verify/uninstall around the real pinned runtime.

## Development

```bash
uv sync --extra dev
uv run python -m pytest
uv run ruff check src tests tools
uv run python tools/lint_skills.py
```

RenderDoc is an MIT-licensed graphics debugger maintained independently at
[renderdoc.org](https://renderdoc.org/). This adapter is not affiliated with the RenderDoc project.
