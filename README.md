# Claude Code SDK MLflow Trace Recovery

This repo demonstrates a minimal working example of being able to recover partially-completed traces while using MLflow's built‑in Anthropic autologging for the Claude Code SDK.

## Context

While building and experimenting with custom agents using the Claude Code SDK, you may want to prematurely stop a long-running SDK run (e.g. due to unpromising logs). Normally, if you stop the process with a KeyboardInterrupt, mlflow won't log anything. The partial trace + spans can still be useful for debugging + iteration, though, and I couldn't find a way to do it with native mlflow.   

## Usage

1. Install the environment using `uv sync`.
2. Run `uv run example.py`. If the agent finishes, traces log normally. If the agent fails or you hit Ctrl+C, the recovery function uploads the trace and preserves partial spans.
3. View traces via `mlflow ui` (or point the UI at your configured tracking URI).

## Implementation Detail

**`example.py`**: Drives the Claude SDK client. Derived from the [claude code tracing example](https://mlflow.org/docs/latest/genai/tracing/integrations/listing/claude_code/#complete-example) in the mlflow documentation.
- Prompt and tools added to force the SDK into a multi-turn session (to make it easier to interrupt and still see multiple steps in the trace)
- Collect the `session_id` from the SDK's first `SystemMessage` to be used in the recovery
- Wrap the SDK client in a try/except; on any exception (KeyboardInterrupt included) we call `recover_trace_from_session()` and then re‑raise so the failure propagates

**`recover_trace.py`**: Exposes `recover_trace_from_session(session_id, …)`, which locates the transcript file (`~/.claude/projects/<normalized workspace>/<session>.jsonl`), sets the experiment, and calls MLflow’s existing `process_transcript()`.
- `mlflow.claude_code.tracing.process_transcript` is the sole method responsible for replaying a transcript into spans; it's normally invoked by the Stop hook (which isn't encountered if the SDK errors or is interrupted), so calling process_transcript manually is enough to recover partial traces.
