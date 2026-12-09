# API demonstration and screenshot guide

## Architecture

```mermaid
flowchart LR
    U[API client or Swagger UI] --> F[FastAPI]
    F --> A[Session-aware Groq agent loop]
    A --> M[MCP client and tool bridge]
    M --> S[Jira MCP tools]
    S --> J[Jira Cloud API]
    J --> S
    S --> A
    A --> F
    F --> U
```

## Capture real API screenshots

Start the app using the [main README](../README.md), using a test Jira project and your own environment credentials.

1. `swagger.png` — FastAPI docs at `http://127.0.0.1:8000/docs`.
2. `health.png` — successful `GET /health`.
3. `tools.png` — discovered tool names from `GET /tools`.
4. `chat.png` — `POST /chat` response using a fictional Jira issue.
5. `workflow.png` — high-level architecture or a sanitized terminal walkthrough.

Keep these images under `docs/screenshots/` and link them from the README when captured.

## Verification

The included workflow currently performs **Python syntax compilation only**. It does not demonstrate that the MCP server starts with real credentials or that Jira calls succeed. Validate `GET /health`, `GET /tools` and `POST /chat` locally before claiming an end-to-end demo.

## Operational limitations

Chat history uses process memory keyed by session ID. Restarting the API loses history. Use a test Jira instance; do not include tokens or proprietary issues in screenshots. Adding mocked API tests and authenticated deployment safeguards remains future work.
