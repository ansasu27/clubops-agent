import { cn } from "@/lib/utils";
import type { WorkflowState } from "@/lib/types";

/** Pure display mapping — API values stay SCREAMING_SNAKE_CASE. */
const WORKFLOW_STATE_LABELS: Record<WorkflowState, string> = {
  DRAFT: "Draft",
  SUBMITTED: "Submitted",
  INCOMPLETE: "Incomplete",
  READY_FOR_REVIEW: "Ready for Review",
  REVIEW_COMPLETED: "Review Completed",
  REJECTED: "Rejected",
  APPROVED_FOR_ENROLLMENT: "Approved for Enrollment",
  ENROLLMENT_OPEN: "Enrollment Open",
  ENROLLMENT_CLOSED: "Enrollment Closed",
  PENDING_COMMITTEE_DECISION: "Pending Committee Decision",
  DECISION_CONFIRMED: "Decision Confirmed",
  ANNOUNCED: "Announced",
  CANCELLED: "Cancelled",
};

function formatWorkflowStateLabel(state: string): string {
  if (state in WORKFLOW_STATE_LABELS) {
    return WORKFLOW_STATE_LABELS[state as WorkflowState];
  }
  return state
    .split("_")
    .filter(Boolean)
    .map((w) => w.charAt(0).toUpperCase() + w.slice(1).toLowerCase())
    .join(" ");
}

const STYLES: Record<WorkflowState, string> = {
  DRAFT: "bg-slate-100 text-slate-800 ring-slate-500/20",
  SUBMITTED: "bg-blue-50 text-blue-900 ring-blue-500/20",
  INCOMPLETE: "bg-amber-50 text-amber-950 ring-amber-500/30",
  READY_FOR_REVIEW: "bg-indigo-50 text-indigo-950 ring-indigo-500/25",
  REVIEW_COMPLETED: "bg-violet-50 text-violet-950 ring-violet-500/25",
  REJECTED: "bg-red-50 text-red-900 ring-red-600/30",
  APPROVED_FOR_ENROLLMENT: "bg-emerald-50 text-emerald-950 ring-emerald-500/25",
  ENROLLMENT_OPEN: "bg-sky-50 text-sky-950 ring-sky-500/25",
  ENROLLMENT_CLOSED: "bg-cyan-50 text-cyan-950 ring-cyan-500/20",
  PENDING_COMMITTEE_DECISION: "bg-orange-50 text-orange-950 ring-orange-500/25",
  DECISION_CONFIRMED: "bg-teal-50 text-teal-950 ring-teal-500/25",
  ANNOUNCED: "bg-green-50 text-green-950 ring-green-600/25",
  CANCELLED: "bg-neutral-200 text-neutral-900 ring-neutral-600/30",
};

function isWorkflowState(value: string): value is WorkflowState {
  return value in STYLES;
}

type Props = {
  state: string;
  /** When set, show as subtle subtitle (e.g. published time). */
  subtitle?: string | null;
  className?: string;
};

export function WorkflowStateBadge({ state, subtitle, className }: Props) {
  const palette = isWorkflowState(state) ? STYLES[state] : "bg-neutral-100 text-neutral-800 ring-neutral-500/20";
  const label = formatWorkflowStateLabel(state);
  return (
    <div className={cn("inline-flex flex-col gap-0.5", className)}>
      <span
        className={cn(
          "inline-flex w-fit items-center rounded-full px-2.5 py-0.5 text-xs font-semibold tracking-wide ring-1 ring-inset",
          palette
        )}
        title={!isWorkflowState(state) ? `Unknown workflow_state from API: ${state}` : state}
      >
        {label}
      </span>
      {subtitle ? <span className="text-[11px] text-neutral-500">{subtitle}</span> : null}
    </div>
  );
}
