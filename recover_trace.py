"""Utility to recover Claude Code traces after abrupt termination."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys

import mlflow
from mlflow.claude_code.tracing import process_transcript


def recover_trace_from_session(
    session_id: str,
    transcript_path: str | Path | None = None,
    workspace_path: str | Path | None = None,
    experiment_name: str | None = None,
) -> mlflow.entities.Trace | None:
    """Replay a Claude transcript to persist partial traces.

    Args:
        session_id: Claude session identifier (matches the transcript filename).
        transcript_path: Optional explicit path to the transcript JSONL file. If omitted,
            the path is inferred as ``~/.claude/projects/<normalized workspace>/<session_id>.jsonl``.
        workspace_path: Optional workspace root to use when inferring transcript path. Defaults
            to the current working directory.
        experiment_name: Optional experiment name to set before logging the trace.
    """

    transcript = _resolve_transcript_path(session_id, transcript_path, workspace_path)
    if experiment_name:
        mlflow.set_experiment(experiment_name)

    return process_transcript(str(transcript), session_id=session_id)


def _resolve_transcript_path(
    session_id: str, transcript_path: str | Path | None, workspace_path: str | Path | None
) -> Path:
    if transcript_path:
        transcript = Path(transcript_path)
    else:
        normalized_workspace = _normalize_workspace_path(workspace_path)
        transcript = Path.home() / ".claude" / "projects" / normalized_workspace / f"{session_id}.jsonl"

    if not transcript.exists():
        raise FileNotFoundError(f"Transcript file not found: {transcript}")
    return transcript


def _normalize_workspace_path(workspace_path: str | Path | None) -> str:
    workspace = Path(workspace_path or os.getcwd()).resolve()
    normalized = workspace.as_posix().replace("/", "-")
    if not normalized.startswith("-"):
        normalized = f"-{normalized}"
    return normalized
