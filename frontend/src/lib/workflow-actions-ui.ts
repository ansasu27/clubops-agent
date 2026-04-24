import type { WorkflowState } from "@/lib/types";

/**
 * Shallow UI hints only — backend remains source of truth (409/422 on illegal actions).
 */
export type WorkflowActionUiId =
  | "submit"
  | "committee_approve"
  | "committee_reject"
  | "authorize_enrollment"
  | "open_enrollment"
  | "close_enrollment"
  | "set_enrollment_count"
  | "run_enrollment_decision"
  | "confirm_enrollment_recommendation"
  | "resolve_committee_enrollment"
  | "generate_documents"
  | "publish_announcement"
  | "cancel_operational";

export type ActionGroup = {
  title: string;
  description?: string;
  actions: { id: WorkflowActionUiId; label: string; variant?: "primary" | "danger" | "neutral" }[];
};

export function workflowActionGroups(state: WorkflowState): ActionGroup[] {
  switch (state) {
    case "DRAFT":
    case "INCOMPLETE":
      return [
        {
          title: "Intake & submit",
          description: "Upload PDFs in the Documents section, then submit for intake.",
          actions: [{ id: "submit", label: "Submit application", variant: "primary" }],
        },
      ];
    case "READY_FOR_REVIEW":
      return [
        {
          title: "Committee review",
          description: "Record the committee decision for this proposal.",
          actions: [
            { id: "committee_approve", label: "Approve (committee)", variant: "primary" },
            { id: "committee_reject", label: "Reject (committee)", variant: "danger" },
          ],
        },
      ];
    case "REVIEW_COMPLETED":
      return [
        {
          title: "Enrollment authorization",
          description: "Allow this approved proposal to move into enrollment operations.",
          actions: [{ id: "authorize_enrollment", label: "Authorize enrollment", variant: "primary" }],
        },
      ];
    case "APPROVED_FOR_ENROLLMENT":
      return [
        {
          title: "Open enrollment window",
          actions: [{ id: "open_enrollment", label: "Open enrollment", variant: "primary" }],
        },
        {
          title: "Operational",
          description: "Irreversible terminal action.",
          actions: [{ id: "cancel_operational", label: "Cancel club", variant: "danger" }],
        },
      ];
    case "ENROLLMENT_OPEN":
      return [
        {
          title: "Enrollment window",
          description: "Update counts and close when sign-ups are finalized.",
          actions: [
            { id: "set_enrollment_count", label: "Set enrollment count", variant: "neutral" },
            { id: "close_enrollment", label: "Close enrollment", variant: "primary" },
          ],
        },
        {
          title: "Operational",
          description: "Irreversible terminal action.",
          actions: [{ id: "cancel_operational", label: "Cancel club", variant: "danger" }],
        },
      ];
    case "ENROLLMENT_CLOSED":
      return [
        {
          title: "Enrollment wrap-up",
          description:
            "The enrollment decision compares sign-ups to minimum required students from cost planning (not a separate teacher target).",
          actions: [
            { id: "set_enrollment_count", label: "Set enrollment count", variant: "neutral" },
            { id: "run_enrollment_decision", label: "Run enrollment decision", variant: "primary" },
            { id: "confirm_enrollment_recommendation", label: "Confirm recommendation", variant: "primary" },
          ],
        },
        {
          title: "Operational",
          description: "Irreversible terminal action.",
          actions: [{ id: "cancel_operational", label: "Cancel club", variant: "danger" }],
        },
      ];
    case "PENDING_COMMITTEE_DECISION":
      return [
        {
          title: "Committee enrollment decision",
          description: "Resolve how to proceed when the enrollment agent recommended committee.",
          actions: [{ id: "resolve_committee_enrollment", label: "Resolve committee decision", variant: "primary" }],
        },
        {
          title: "Operational",
          description: "Irreversible terminal action.",
          actions: [{ id: "cancel_operational", label: "Cancel club", variant: "danger" }],
        },
      ];
    case "DECISION_CONFIRMED":
      return [
        {
          title: "Communications",
          description: "Generate drafts, then publish the announcement when ready.",
          actions: [
            { id: "generate_documents", label: "Generate documents", variant: "neutral" },
            { id: "publish_announcement", label: "Publish announcement", variant: "primary" },
          ],
        },
        {
          title: "Operational",
          description: "Irreversible terminal action.",
          actions: [{ id: "cancel_operational", label: "Cancel club", variant: "danger" }],
        },
      ];
    case "ANNOUNCED":
      return [
        {
          title: "Communications",
          description: "Regenerate markdown drafts if copy needs to be refreshed.",
          actions: [{ id: "generate_documents", label: "Regenerate documents", variant: "neutral" }],
        },
        {
          title: "Operational",
          description: "Irreversible terminal action.",
          actions: [{ id: "cancel_operational", label: "Cancel club", variant: "danger" }],
        },
      ];
    default:
      return [];
  }
}

export function terminalWorkflowMessage(state: WorkflowState): string | null {
  if (state === "REJECTED") {
    return "This proposal was rejected during committee review. No further enrollment workflow actions apply.";
  }
  if (state === "CANCELLED") {
    return "This offering was operationally cancelled after enrollment (distinct from review rejection).";
  }
  if (state === "SUBMITTED") {
    return "Submitted — awaiting downstream workflow transitions from the backend (no additional admin button is wired for this state in the MVP UI).";
  }
  return null;
}
