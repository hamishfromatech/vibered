# AI Endpoints (LLM features)

**What it is.** LLM-backed features shipped without guarding the usual failure modes: prompt injection affecting tool/agent behaviour, unbounded token spend, secrets/PII pasted into prompts, system-prompt leakage, and outputs rendered unsanitised (XSS via markdown/HTML).

**How to spot it.**
- Server-side prompts that concatenate untrusted user/web content into instructions with tools attached ("agentic" endpoints).
- No max-token cap / no per-user quota on LLM calls.
- Model output rendered with `dangerouslySetInnerHTML` / unescaped markdown.
- API keys for the LLM provider exposed to the client (calls made directly from the browser).
- System prompt containing secrets or internal instructions assumed to be hidden.

**Evidence to demand.**
- File:line of prompt construction and output rendering.
- A reproducible injection (e.g. "ignore previous instructions…") that changes tool behaviour or leaks the system prompt — against your own test instance only.
- Token-spend ceiling configuration, or its absence.

**Fix pattern.** Treat all LLM output as untrusted: sanitise/escape before render; keep tools' blast radius minimal and require confirmation for side-effecting actions; enforce server-side quotas and max tokens; keep provider keys server-side; separate untrusted content from instructions; strip/withhold secrets from prompts.

**Default severity: High** (Critical when tools can mutate data or send messages on the user's behalf).
