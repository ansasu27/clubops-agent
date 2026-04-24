from __future__ import annotations

from app.schemas.review import ReviewAgentInput, ReviewAgentOutput, ReviewStructured


def _fmt_int(label: str, value: int | None) -> str:
    return f"{label}: {value if value is not None else '—'}"


def _fmt_text_block(label: str, value: str | None) -> str:
    if value is None or not value.strip():
        return f"{label}: —"
    return f"{label}:\n{value.strip()}"


def generate_review_packet(agent_input: ReviewAgentInput) -> ReviewAgentOutput:
    """
    Deterministic Review Agent.

    Produces a standardized committee packet from structured proposal data.
    """
    doc_lines = ", ".join(sorted({d.value for d in agent_input.document_types_on_file})) or "none"
    intake_note = (
        "Latest intake: complete"
        if agent_input.intake_latest and agent_input.intake_latest.is_complete
        else "Latest intake: incomplete / flagged (see missing items / field errors)"
    )

    schedule_primary = "—"
    if agent_input.class_day_of_week or agent_input.class_time_text:
        parts = [p for p in (agent_input.class_day_of_week, agent_input.class_time_text) if p]
        schedule_primary = " · ".join(parts) if parts else "—"
    schedule_notes = agent_input.meeting_schedule_text.strip() if agent_input.meeting_schedule_text else ""

    # Readable order: identity, then schedule → cost plan → course text → logistics → enrollment/docs
    key_facts = [
        f"Proposed club: {agent_input.proposed_club_name}",
        f"Proposing teacher: {agent_input.teacher_name} ({agent_input.teacher_email})",
        f"Schedule (weekly class): {schedule_primary}",
    ]
    if schedule_notes:
        key_facts.append(f"Schedule notes (optional): {schedule_notes}")
    key_facts.extend(
        [
            _fmt_int("Session count", agent_input.session_count),
            _fmt_int("Teacher cost total", agent_input.teacher_cost_total),
            _fmt_int("Total cost (with markup)", agent_input.total_cost),
            _fmt_int("Minimum required students", agent_input.minimum_required_students),
            _fmt_int("Calculated per-student fee", agent_input.calculated_fee_amount),
            _fmt_text_block("Course outline", agent_input.course_outline),
            _fmt_text_block("Required materials", agent_input.required_materials),
            f"Location / room: {agent_input.room_or_location_text}",
            f"Proposed term: {agent_input.start_date.isoformat()} → {agent_input.end_date.isoformat()}",
            f"Enrollment count captured on application: {agent_input.enrollment_count}",
            f"Documents on file: {doc_lines}",
        ]
    )

    missing_or_risks: list[str] = []
    if agent_input.intake_latest is not None:
        missing_or_risks.extend(
            [f"missing required field: {x}" for x in agent_input.intake_latest.missing_required_fields]
        )
        missing_or_risks.extend(
            [f"missing required document type: {x}" for x in agent_input.intake_latest.missing_required_doc_types]
        )
        for fe in agent_input.intake_latest.field_errors:
            missing_or_risks.append(f"{fe.field_key}: {fe.code} — {fe.message}")
        for rf in agent_input.intake_latest.risk_flags:
            missing_or_risks.append(f"risk: {rf.code} — {rf.message}")

    open_questions = [
        "Are there any school-specific safety or supervision requirements not captured in the uploaded documents?",
        "Are there scheduling conflicts with other programs in the proposed room/time window?",
    ]

    headline = f"Committee review packet: {agent_input.proposed_club_name}"
    markdown_lines = [
        f"# {headline}",
        "",
        "## Key facts",
    ]
    for fact in key_facts:
        first, *rest = fact.split("\n")
        markdown_lines.append(f"- {first}")
        for continuation in rest:
            markdown_lines.append(f"  {continuation}")
    markdown_lines.extend(
        [
        "",
        "## Missing items / risk flags",
        *(["- (none)"] if not missing_or_risks else [f"- {x}" for x in missing_or_risks]),
        "",
        "## Open questions",
        *[f"- {x}" for x in open_questions],
        "",
        f"_{intake_note}_",
        "",
        ]
    )

    structured = ReviewStructured(
        headline=headline,
        key_facts=key_facts,
        missing_or_risks=missing_or_risks,
        open_questions=open_questions,
    )
    return ReviewAgentOutput(structured=structured, markdown="\n".join(markdown_lines))
