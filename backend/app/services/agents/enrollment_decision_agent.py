from __future__ import annotations

from app.core.enums import EnrollmentRecommendation
from app.schemas.enrollment import EnrollmentDecisionInput, EnrollmentDecisionOutput


def evaluate_enrollment_decision(agent_input: EnrollmentDecisionInput) -> EnrollmentDecisionOutput:
    """
    Deterministic Enrollment Decision Agent.

    Compares sign-ups to **minimum_required_students** from cost planning (break-even floor),
    not legacy teacher-entered target roster size.

    Precedence:
    1) If enrollment_count >= minimum_required_students -> OPEN (MINIMUM_MET)
    2) Else if shortfall in {1, 2} -> COMMITTEE (SHORT_BY_1_OR_2), borderline
    3) Else if enrollment_count is strictly below half of minimum -> CANCEL (BELOW_HALF_MINIMUM_REQUIRED)
    4) Else -> COMMITTEE (COMMITTEE_REMAINING_GAP), borderline
    """
    m = agent_input.minimum_required_students
    n = agent_input.enrollment_count

    metrics: dict[str, int | float] = {
        "minimum_required_students": m,
        "enrollment_count": n,
        "half_minimum_exclusive_cutoff": m / 2.0,
    }

    if m <= 0:
        raise ValueError("minimum_required_students must be positive")

    if n >= m:
        return EnrollmentDecisionOutput(
            recommended_decision=EnrollmentRecommendation.OPEN,
            reason_codes=["MINIMUM_MET"],
            borderline=False,
            metrics=metrics,
        )

    shortfall = m - n
    if shortfall in (1, 2):
        return EnrollmentDecisionOutput(
            recommended_decision=EnrollmentRecommendation.COMMITTEE,
            reason_codes=["SHORT_BY_1_OR_2"],
            borderline=True,
            metrics=metrics,
        )

    if 2 * n < m:
        return EnrollmentDecisionOutput(
            recommended_decision=EnrollmentRecommendation.CANCEL,
            reason_codes=["BELOW_HALF_MINIMUM_REQUIRED"],
            borderline=False,
            metrics=metrics,
        )

    return EnrollmentDecisionOutput(
        recommended_decision=EnrollmentRecommendation.COMMITTEE,
        reason_codes=["COMMITTEE_REMAINING_GAP"],
        borderline=True,
        metrics=metrics,
    )
