import Link from "next/link";
import { ApplicationsTable } from "@/components/applications/ApplicationsTable";
import { SummaryStatCard } from "@/components/dashboard/SummaryStatCard";
import { ErrorBanner } from "@/components/ui/ErrorBanner";
import { PendingActionCard } from "@/components/workflow/PendingActionCard";
import { WorkflowStateBadge } from "@/components/workflow/WorkflowStateBadge";
import {
  ApiError,
  listApplications,
  listAwaitingCommitteeEnrollmentResolution,
  listAwaitingEnrollmentConfirmation,
  listAwaitingEnrollmentDecisionRun,
  listReviewQueue,
} from "@/lib/api";
import {
  countByWorkflowState,
  countIntakeIncomplete,
  countReadyToPublish,
  recentApplications,
} from "@/lib/dashboard-utils";
import { WORKFLOW_STATES } from "@/lib/types";

export const dynamic = "force-dynamic";

export default async function DashboardPage() {
  try {
    const [
      applications,
      reviewQueue,
      awaitingDecisionRun,
      awaitingConfirmation,
      awaitingCommitteeResolution,
    ] = await Promise.all([
      listApplications(),
      listReviewQueue(),
      listAwaitingEnrollmentDecisionRun(),
      listAwaitingEnrollmentConfirmation(),
      listAwaitingCommitteeEnrollmentResolution(),
    ]);

    const { byState } = countByWorkflowState(applications);
    const intakeIncomplete = countIntakeIncomplete(applications);
    const readyToPublish = countReadyToPublish(applications);
    const recent = recentApplications(applications, 8);

    return (
      <div className="space-y-10">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-neutral-900">Dashboard</h1>
          <p className="mt-2 text-sm text-neutral-600">
            Monitor club application progress and pending actions.
          </p>
        </div>

        <section>
          <h2 className="text-sm font-semibold uppercase tracking-wide text-neutral-500">Summary</h2>
          <div className="mt-3 grid gap-4 sm:grid-cols-3">
            <SummaryStatCard title="Applications" count={applications.length} />
            <SummaryStatCard
              title="Incomplete Applications"
              count={intakeIncomplete}
              countClassName="text-amber-900"
            />
            <SummaryStatCard title="Ready to Publish" count={readyToPublish} countClassName="text-teal-900" />
          </div>
        </section>

        <section>
          <h2 className="text-sm font-semibold uppercase tracking-wide text-neutral-500">Needs attention</h2>
          <div className="mt-3 grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            <PendingActionCard
              title="Ready for Review"
              count={reviewQueue.length}
              href="/applications?workflow_state=READY_FOR_REVIEW"
            />
            <PendingActionCard
              title="Decision Needed"
              count={awaitingDecisionRun.length}
              href="/applications?workflow_state=ENROLLMENT_CLOSED"
            />
            <PendingActionCard
              title="Awaiting Confirmation"
              count={awaitingConfirmation.length}
              href="/applications?workflow_state=ENROLLMENT_CLOSED"
            />
            <PendingActionCard
              title="Committee Resolution"
              count={awaitingCommitteeResolution.length}
              href="/applications?workflow_state=PENDING_COMMITTEE_DECISION"
            />
            <PendingActionCard
              title="Incomplete Workflow"
              count={byState.INCOMPLETE}
              href="/applications?workflow_state=INCOMPLETE"
            />
            <PendingActionCard
              title="Publish Pending"
              count={readyToPublish}
              href="/applications?workflow_state=DECISION_CONFIRMED"
            />
          </div>
        </section>

        <section>
          <h2 className="text-sm font-semibold uppercase tracking-wide text-neutral-500">Applications by status</h2>
          <div className="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
            {WORKFLOW_STATES.map((st) => (
              <Link
                key={st}
                href={`/applications?workflow_state=${st}`}
                className="flex flex-col rounded-lg border border-neutral-200 bg-white p-4 shadow-sm transition hover:border-neutral-300 hover:bg-neutral-50"
              >
                <WorkflowStateBadge state={st} />
                <p className="mt-3 text-2xl font-semibold tabular-nums text-neutral-900">{byState[st]}</p>
              </Link>
            ))}
          </div>
        </section>

        <section>
          <div className="flex items-center justify-between gap-2">
            <h2 className="text-sm font-semibold uppercase tracking-wide text-neutral-500">Recent activity</h2>
            <Link href="/applications" className="text-sm font-medium text-neutral-700 hover:text-neutral-900">
              View all
            </Link>
          </div>
          <div className="mt-3">
            <ApplicationsTable applications={recent} emptyMessage="No applications yet." />
          </div>
        </section>
      </div>
    );
  } catch (err) {
    const message = err instanceof ApiError ? err.message : "Something went wrong while loading the dashboard.";
    return (
      <div className="space-y-4">
        <h1 className="text-2xl font-semibold text-neutral-900">Dashboard</h1>
        <p className="text-sm text-neutral-600">Monitor club application progress and pending actions.</p>
        <ErrorBanner title="Could not load dashboard" message={message} />
        <p className="text-sm text-neutral-600">Please try again in a moment.</p>
      </div>
    );
  }
}
