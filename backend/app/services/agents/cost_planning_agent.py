from __future__ import annotations

import math
from dataclasses import dataclass

PER_SESSION_TEACHER_COST = 450
TOTAL_COST_MARKUP_NUMERATOR = 13
TOTAL_COST_MARKUP_DENOMINATOR = 10
BREAK_EVEN_DENOMINATOR = 1000


@dataclass(frozen=True, slots=True)
class CostPlanningResult:
    teacher_cost_total: int
    total_cost: int
    minimum_required_students: int
    calculated_fee_amount: int


def compute_cost_planning(session_count: int) -> CostPlanningResult:
    """
    Deterministic rule-based cost planning from session count.

    - teacher_cost_total = 450 * session_count
    - total_cost = ceil(teacher_cost_total * 1.3)  (13/10)
    - minimum_required_students = ceil(total_cost / 1000)
    - calculated_fee_amount = ceil(total_cost / minimum_required_students)
    """
    if session_count < 1:
        raise ValueError("session_count must be at least 1")

    teacher_cost_total = PER_SESSION_TEACHER_COST * session_count
    total_cost = (teacher_cost_total * TOTAL_COST_MARKUP_NUMERATOR + TOTAL_COST_MARKUP_DENOMINATOR - 1) // (
        TOTAL_COST_MARKUP_DENOMINATOR
    )
    minimum_required_students = math.ceil(total_cost / BREAK_EVEN_DENOMINATOR)
    if minimum_required_students < 1:
        minimum_required_students = 1
    calculated_fee_amount = math.ceil(total_cost / minimum_required_students)
    return CostPlanningResult(
        teacher_cost_total=teacher_cost_total,
        total_cost=total_cost,
        minimum_required_students=minimum_required_students,
        calculated_fee_amount=calculated_fee_amount,
    )


def clear_cost_planning_fields(application: object) -> None:
    """Clear persisted cost columns when session_count is absent or invalid."""
    application.teacher_cost_total = None
    application.total_cost = None
    application.minimum_required_students = None
    application.calculated_fee_amount = None


def apply_cost_planning_to_application(application: object) -> None:
    """
    Persist cost planning on a ClubApplication ORM instance from its session_count.

    When session_count is None or < 1, derived cost columns are cleared.
    """
    session_count = getattr(application, "session_count", None)
    if session_count is None or session_count < 1:
        clear_cost_planning_fields(application)
        return

    result = compute_cost_planning(session_count)
    application.teacher_cost_total = result.teacher_cost_total
    application.total_cost = result.total_cost
    application.minimum_required_students = result.minimum_required_students
    application.calculated_fee_amount = result.calculated_fee_amount
