import type { ApplicationRead } from "@/lib/types";
import { WORKFLOW_STATES, type WorkflowState } from "@/lib/types";

/** Counts keyed by workflow state; unknown backend states are tracked separately. */
export function countByWorkflowState(applications: ApplicationRead[]): {
  byState: Record<WorkflowState, number>;
  unknownOther: number;
} {
  const byState = Object.fromEntries(WORKFLOW_STATES.map((s) => [s, 0])) as Record<WorkflowState, number>;
  let unknownOther = 0;
  for (const a of applications) {
    if (WORKFLOW_STATES.includes(a.workflow_state as WorkflowState)) {
      byState[a.workflow_state as WorkflowState] += 1;
    } else {
      unknownOther += 1;
    }
  }
  return { byState, unknownOther };
}

export function countIntakeIncomplete(applications: ApplicationRead[]): number {
  return applications.filter((a) => a.latest_intake_is_complete === false).length;
}

export function countReadyToPublish(applications: ApplicationRead[]): number {
  return applications.filter(
    (a) => a.workflow_state === "DECISION_CONFIRMED" && !a.announcement_published_at
  ).length;
}

export function recentApplications(applications: ApplicationRead[], limit: number): ApplicationRead[] {
  return [...applications]
    .sort((a, b) => new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime())
    .slice(0, limit);
}
