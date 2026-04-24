from app.core.enums import WorkflowState
from app.core.exceptions import AppError


def parse_workflow_state(value: str) -> WorkflowState:
    try:
        return WorkflowState(value)
    except ValueError as exc:
        raise AppError(
            "INVALID_WORKFLOW_STATE",
            "Application has an unrecognized workflow_state value in the database.",
            status_code=500,
            details={"workflow_state": value},
        ) from exc
