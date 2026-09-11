"""chatbot/middleware.py – Composable pre/post hook pipeline.

New hooks can be registered without touching the chain invocation logic.
Each hook receives the current context dict and may mutate it or raise
an exception to short-circuit the pipeline.

Hook signature:
    def my_hook(ctx: dict) -> None:
        ...

ctx keys (pre-hooks):  input, session_id, temperature, rag_context
ctx keys (post-hooks): input, session_id, temperature, rag_context,
                       output, latency_ms, token_usage
"""

from __future__ import annotations

import logging
import time
from typing import Callable

logger = logging.getLogger("chatbot.middleware")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)

Hook = Callable[[dict], None]


class MiddlewarePipeline:
    """Runs ordered pre-hooks → chain → post-hooks."""

    def __init__(self) -> None:
        self.pre_hooks: list[Hook] = []
        self.post_hooks: list[Hook] = []

    def add_pre_hook(self, hook: Hook) -> "MiddlewarePipeline":
        self.pre_hooks.append(hook)
        return self

    def add_post_hook(self, hook: Hook) -> "MiddlewarePipeline":
        self.post_hooks.append(hook)
        return self

    def run(self, ctx: dict, chain_fn: Callable[[dict], str]) -> str:
        """Execute the full pipeline and return the final output string."""
        # Pre-hooks
        for hook in self.pre_hooks:
            hook(ctx)  # may raise to short-circuit

        # Core chain invocation
        start = time.perf_counter()
        output = chain_fn(ctx)
        ctx["latency_ms"] = round((time.perf_counter() - start) * 1000, 1)
        ctx["output"] = output

        # Post-hooks
        for hook in self.post_hooks:
            hook(ctx)

        return output


# ── Built-in hooks ────────────────────────────────────────────────────────────

def logging_hook(ctx: dict) -> None:
    """Log each completed turn to the console / log file."""
    # Only runs as a post-hook (needs latency_ms & output)
    if "latency_ms" not in ctx:
        return  # skip if called as pre-hook

    token_info = ctx.get("token_usage", "N/A")
    logger.info(
        "session=%s | latency=%sms | tokens=%s | input_len=%d | output_len=%d",
        ctx.get("session_id", "unknown"),
        ctx.get("latency_ms"),
        token_info,
        len(ctx.get("input", "")),
        len(ctx.get("output", "")),
    )


def build_default_pipeline() -> MiddlewarePipeline:
    """Return a pipeline wired with the default logging post-hook."""
    pipeline = MiddlewarePipeline()
    pipeline.add_post_hook(logging_hook)
    return pipeline
