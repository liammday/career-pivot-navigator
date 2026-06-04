# Artifact (publish-from-server)

The artifact is a self-contained HTML page that the user's Claude presents after
baking in the data. Because in-iframe `callMcpTool` is broken on the current
build, the artifact makes no MCP or network calls: the data is baked in.

The renderer (template plus logic) lives in the server, not here, because
rendering is deterministic and is exposed as the `cpn_render_plan` MCP tool
(`src/cpn/lmi/render.py`). The flow is: Claude assembles a `TransitionPlan`,
calls `cpn_render_plan` to get inert HTML, and shows it as an artifact.

- `examples/` — rendered sample artifacts, for review. They are static HTML you
  can open directly in a browser.
