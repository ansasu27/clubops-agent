from enum import StrEnum


class WorkflowState(StrEnum):
    """
    Workflow states for a club application (proposal → offering by state).

    Review vs operations:
    - REJECTED: committee did not approve the proposal during **review** (terminal for that proposal).
    - CANCELLED: **operational** cancellation after enrollment / decision phase (not a review rejection).
    """

    DRAFT = "DRAFT"
    SUBMITTED = "SUBMITTED"
    INCOMPLETE = "INCOMPLETE"
    READY_FOR_REVIEW = "READY_FOR_REVIEW"
    REVIEW_COMPLETED = "REVIEW_COMPLETED"
    REJECTED = "REJECTED"
    APPROVED_FOR_ENROLLMENT = "APPROVED_FOR_ENROLLMENT"
    ENROLLMENT_OPEN = "ENROLLMENT_OPEN"
    ENROLLMENT_CLOSED = "ENROLLMENT_CLOSED"
    PENDING_COMMITTEE_DECISION = "PENDING_COMMITTEE_DECISION"
    DECISION_CONFIRMED = "DECISION_CONFIRMED"
    ANNOUNCED = "ANNOUNCED"
    CANCELLED = "CANCELLED"


class DocType(StrEnum):
    SYLLABUS_PDF = "SYLLABUS_PDF"
    DEGREE_CERTIFICATE_PDF = "DEGREE_CERTIFICATE_PDF"
    SAFETY_PLAN_PDF = "SAFETY_PLAN_PDF"
    BROCHURE = "BROCHURE"
    ANNOUNCEMENT = "ANNOUNCEMENT"
    TEACHER_STATUS_EMAIL = "TEACHER_STATUS_EMAIL"


class CommitteeDecision(StrEnum):
    APPROVE = "APPROVE"
    REJECT = "REJECT"


class EnrollmentRecommendation(StrEnum):
    OPEN = "OPEN"
    CANCEL = "CANCEL"
    COMMITTEE = "COMMITTEE"


class EnrollmentHumanResolution(StrEnum):
    OPEN = "OPEN"
    CANCEL = "CANCEL"


class WorkflowEventType(StrEnum):
    SUBMIT = "SUBMIT"
    INTAKE_RERUN = "INTAKE_RERUN"
    COMMITTEE_CONFIRM = "COMMITTEE_CONFIRM"
    AUTHORIZE_ENROLLMENT = "AUTHORIZE_ENROLLMENT"
    OPEN_ENROLLMENT = "OPEN_ENROLLMENT"
    CLOSE_ENROLLMENT = "CLOSE_ENROLLMENT"
    SET_ENROLLMENT_COUNT = "SET_ENROLLMENT_COUNT"
    RUN_ENROLLMENT_DECISION = "RUN_ENROLLMENT_DECISION"
    CONFIRM_ENROLLMENT_RECOMMENDATION = "CONFIRM_ENROLLMENT_RECOMMENDATION"
    RESOLVE_COMMITTEE_ENROLLMENT = "RESOLVE_COMMITTEE_ENROLLMENT"
    GENERATE_DOCUMENTS = "GENERATE_DOCUMENTS"
    PUBLISH_ANNOUNCEMENT = "PUBLISH_ANNOUNCEMENT"
    CANCEL_OPERATIONAL = "CANCEL_OPERATIONAL"


REQUIRED_APPLICATION_FIELD_KEYS: tuple[str, ...] = (
    "season_id",
    "proposed_club_name",
    "teacher_name",
    "teacher_email",
    "class_day_of_week",
    "class_time_text",
    "room_or_location_text",
    "start_date",
    "end_date",
    "session_count",
    "course_outline",
    "required_materials",
)

REQUIRED_DOCUMENT_TYPES: tuple[DocType, ...] = (
    DocType.SYLLABUS_PDF,
    DocType.DEGREE_CERTIFICATE_PDF,
)
