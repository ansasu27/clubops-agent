def maybe_polish_markdown(markdown: str, *, polish_requested: bool) -> str:
    """
    Reserved hook for optional LLM polish.

    MVP contract: **no-op**. Workflow correctness and state transitions must never depend on
    polish; `polish_requested` does not change output today.
    """
    _ = polish_requested
    return markdown
