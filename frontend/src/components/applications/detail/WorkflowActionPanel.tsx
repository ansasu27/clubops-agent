"use client";

import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import {
  authorizeEnrollmentAction,
  cancelOperationalAction,
  closeEnrollmentAction,
  committeeConfirmAction,
  confirmEnrollmentRecommendationAction,
  generateDocumentsAction,
  openEnrollmentAction,
  publishAnnouncementAction,
  resolveCommitteeEnrollmentAction,
  runEnrollmentDecisionAction,
  setEnrollmentCountAction,
  submitApplicationAction,
} from "@/app/(admin)/applications/[id]/workflow-actions";
import { Modal } from "@/components/ui/Modal";
import { WorkflowStateBadge } from "@/components/workflow/WorkflowStateBadge";
import type { ApplicationRead, CommitteeDecision, EnrollmentHumanResolution } from "@/lib/types";
import {
  terminalWorkflowMessage,
  workflowActionGroups,
  type WorkflowActionUiId,
} from "@/lib/workflow-actions-ui";
import { cn } from "@/lib/utils";

type Props = {
  applicationId: string;
  application: ApplicationRead;
};

export function WorkflowActionPanel({ applicationId, application }: Props) {
  const router = useRouter();
  const [pending, startTransition] = useTransition();
  const [error, setError] = useState<string | null>(null);
  const [active, setActive] = useState<WorkflowActionUiId | null>(null);

  const [acknowledgedBy, setAcknowledgedBy] = useState("admin@school.edu");
  const [notes, setNotes] = useState("");
  const [actor, setActor] = useState("admin");
  const [enrollmentCount, setEnrollmentCount] = useState(String(application.enrollment_count));
  const [resolution, setResolution] = useState<EnrollmentHumanResolution>("OPEN");
  const [polishWithLlm, setPolishWithLlm] = useState(false);
  const [committeeDecision, setCommitteeDecision] = useState<CommitteeDecision>("APPROVE");
  const [riskAck, setRiskAck] = useState(false);

  const groups = workflowActionGroups(application.workflow_state);
  const terminal = terminalWorkflowMessage(application.workflow_state);

  function openAction(id: WorkflowActionUiId) {
    setError(null);
    setNotes("");
    setEnrollmentCount(String(application.enrollment_count));
    setResolution("OPEN");
    setPolishWithLlm(false);
    if (id === "committee_approve") setCommitteeDecision("APPROVE");
    if (id === "committee_reject") setCommitteeDecision("REJECT");
    setRiskAck(false);
    setActive(id);
  }

  function closeModal() {
    if (pending) return;
    setActive(null);
  }

  function runConfirm() {
    if (!active) return;
    setError(null);
    const needsHumanCheckbox = active !== "submit" && active !== "run_enrollment_decision";
    if (needsHumanCheckbox && !riskAck) {
      setError("Please check the acknowledgement box to continue.");
      return;
    }
    if (active === "cancel_operational") {
      const ok = window.confirm(
        "Cancel this club offering? This will move the application to CANCELLED (terminal) and cannot be undone."
      );
      if (!ok) return;
    }
    const confirmation = {
      acknowledged: needsHumanCheckbox ? riskAck : true,
      acknowledged_by: acknowledgedBy.trim() || "admin",
    };
    startTransition(async () => {
      let result: { ok: boolean; message?: string };
      try {
        switch (active) {
          case "submit":
            result = await submitApplicationAction(applicationId, actor.trim() || "admin");
            break;
          case "committee_approve":
          case "committee_reject":
            result = await committeeConfirmAction(applicationId, {
              decision: committeeDecision,
              notes,
              confirmation,
            });
            break;
          case "authorize_enrollment":
            result = await authorizeEnrollmentAction(applicationId, confirmation);
            break;
          case "open_enrollment":
            result = await openEnrollmentAction(applicationId, confirmation);
            break;
          case "close_enrollment":
            result = await closeEnrollmentAction(applicationId, confirmation);
            break;
          case "set_enrollment_count": {
            const n = Number(enrollmentCount);
            if (Number.isNaN(n) || n < 0) {
              setError("Enrollment count must be a non-negative number.");
              return;
            }
            result = await setEnrollmentCountAction(applicationId, {
              enrollment_count: n,
              confirmation,
            });
            break;
          }
          case "run_enrollment_decision":
            result = await runEnrollmentDecisionAction(applicationId, actor.trim() || "admin");
            break;
          case "confirm_enrollment_recommendation":
            result = await confirmEnrollmentRecommendationAction(applicationId, { notes, confirmation });
            break;
          case "resolve_committee_enrollment":
            result = await resolveCommitteeEnrollmentAction(applicationId, {
              resolution,
              notes,
              confirmation,
            });
            break;
          case "generate_documents":
            result = await generateDocumentsAction(applicationId, {
              polish_with_llm: polishWithLlm,
              confirmation,
            });
            break;
          case "publish_announcement":
            result = await publishAnnouncementAction(applicationId, confirmation);
            break;
          case "cancel_operational":
            result = await cancelOperationalAction(applicationId, { notes, confirmation });
            break;
          default:
            setError("Unknown action.");
            return;
        }
      } catch (e) {
        setError(e instanceof Error ? e.message : "Failed");
        return;
      }
      if (!result.ok) {
        setError(result.message ?? "Failed");
        return;
      }
      setActive(null);
      router.refresh();
    });
  }

  const modalTitle =
    active === "publish_announcement"
      ? "Publish announcement"
      : active === "generate_documents"
        ? "Generate documents"
        : active === "committee_approve" || active === "committee_reject"
          ? "Committee decision"
          : active === "resolve_committee_enrollment"
            ? "Resolve committee enrollment"
            : active === "set_enrollment_count"
              ? "Set enrollment count"
              : active === "submit"
                ? "Submit application"
                : active === "cancel_operational"
                  ? "Cancel club"
                : active
                  ? active.replace(/_/g, " ")
                  : "";

  const publishWarning =
    application.enrollment_decision_resolved === "OPEN"
      ? "Backend will move this application to ANNOUNCED after publish."
      : application.enrollment_decision_resolved === "CANCEL"
        ? "Backend will move this application to CANCELLED (operational terminal) after publish."
        : "Resolution is not set as OPEN/CANCEL — publish may fail until enrollment outcome is confirmed.";

  return (
    <aside className="rounded-lg border border-neutral-200 bg-white p-5 shadow-sm lg:sticky lg:top-24">
      <h2 className="text-sm font-semibold uppercase tracking-wide text-neutral-500">Workflow control</h2>
      <div className="mt-3">
        <WorkflowStateBadge state={application.workflow_state} />
      </div>
      <p className="mt-2 text-xs text-neutral-600">
        Current snapshot: <span className="font-mono">{application.workflow_state}</span>
        {application.workflow_state === "DECISION_CONFIRMED" ? (
          <span className="mt-1 block text-neutral-500">
            Outcome field:{" "}
            <span className="font-mono text-neutral-800">{application.enrollment_decision_resolved ?? "—"}</span>
          </span>
        ) : null}
      </p>

      {terminal ? (
        <p className="mt-4 rounded-md bg-neutral-100 px-3 py-2 text-xs text-neutral-700">{terminal}</p>
      ) : groups.length === 0 ? (
        <p className="mt-4 text-xs text-neutral-500">No workflow actions surfaced for this state in the MVP UI.</p>
      ) : (
        <div className="mt-5 space-y-5">
          {groups.map((g) => (
            <div key={g.title}>
              <p className="text-xs font-semibold text-neutral-800">{g.title}</p>
              {g.description ? <p className="mt-1 text-[11px] text-neutral-500">{g.description}</p> : null}
              <div className="mt-2 flex flex-col gap-2">
                {g.actions.map((a) => (
                  <button
                    key={a.id}
                    type="button"
                    disabled={pending}
                    onClick={() => openAction(a.id)}
                    className={cn(
                      "w-full rounded-md px-3 py-2 text-left text-sm font-medium transition",
                      a.variant === "danger" && "bg-red-600 text-white hover:bg-red-700",
                      a.variant === "primary" && "bg-neutral-900 text-white hover:bg-neutral-800",
                      (!a.variant || a.variant === "neutral") && "border border-neutral-300 bg-white hover:bg-neutral-50"
                    )}
                  >
                    {a.label}
                  </button>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

      <p className="mt-4 text-[11px] leading-snug text-neutral-400">
        Buttons reflect shallow UI hints only. Illegal transitions return 409 from the API — errors appear below.
      </p>
      {error ? <p className="mt-2 text-xs text-red-700">{error}</p> : null}

      <Modal
        open={active !== null}
        title={modalTitle}
        description={
          active === "publish_announcement"
            ? publishWarning
            : active === "generate_documents"
              ? "Appends new versions for brochure, announcement, and teacher email."
              : active === "cancel_operational"
                ? "Operationally cancels the offering. This will move the workflow to CANCELLED (terminal)."
              : undefined
        }
        onClose={closeModal}
        widthClassName={active === "publish_announcement" ? "max-w-lg" : "max-w-md"}
        footer={
          <div className="flex justify-end gap-2">
            <button
              type="button"
              className="rounded-md border border-neutral-300 px-3 py-1.5 text-sm text-neutral-800 hover:bg-neutral-50"
              onClick={closeModal}
              disabled={pending}
            >
              Cancel
            </button>
            <button
              type="button"
              disabled={
                pending ||
                (active !== "submit" &&
                  active !== "run_enrollment_decision" &&
                  (!acknowledgedBy.trim() || !riskAck))
              }
              className="rounded-md bg-neutral-900 px-3 py-1.5 text-sm font-medium text-white hover:bg-neutral-800 disabled:opacity-50"
              onClick={() => runConfirm()}
            >
              {pending ? "Working…" : "Confirm"}
            </button>
          </div>
        }
      >
        <div className="space-y-4 text-sm">
          {active === "submit" || active === "run_enrollment_decision" ? (
            <label className="block">
              <span className="text-xs font-medium text-neutral-600">Actor</span>
              <input
                className="mt-1 w-full rounded-md border border-neutral-300 px-2 py-1.5 text-sm"
                value={actor}
                onChange={(e) => setActor(e.target.value)}
              />
            </label>
          ) : null}

          {(active === "committee_approve" || active === "committee_reject") && (
            <div>
              <p className="text-xs font-medium text-neutral-600">Decision</p>
              <p className="mt-1 font-mono text-sm text-neutral-900">{committeeDecision}</p>
            </div>
          )}

          {active === "resolve_committee_enrollment" ? (
            <label className="block">
              <span className="text-xs font-medium text-neutral-600">Resolution</span>
              <select
                className="mt-1 w-full rounded-md border border-neutral-300 px-2 py-1.5 text-sm"
                value={resolution}
                onChange={(e) => setResolution(e.target.value as EnrollmentHumanResolution)}
              >
                <option value="OPEN">OPEN</option>
                <option value="CANCEL">CANCEL</option>
              </select>
            </label>
          ) : null}

          {active === "set_enrollment_count" ? (
            <label className="block">
              <span className="text-xs font-medium text-neutral-600">Enrollment count</span>
              <input
                type="number"
                min={0}
                className="mt-1 w-full rounded-md border border-neutral-300 px-2 py-1.5 text-sm"
                value={enrollmentCount}
                onChange={(e) => setEnrollmentCount(e.target.value)}
              />
            </label>
          ) : null}

          {active === "generate_documents" ? (
            <label className="flex items-center gap-2 text-xs text-neutral-700">
              <input type="checkbox" checked={polishWithLlm} onChange={(e) => setPolishWithLlm(e.target.checked)} />
              Request LLM polish slot (no-op today; safe for workflow)
            </label>
          ) : null}

          {(active === "committee_approve" ||
            active === "committee_reject" ||
            active === "confirm_enrollment_recommendation" ||
            active === "resolve_committee_enrollment" ||
            active === "cancel_operational") && (
            <label className="block">
              <span className="text-xs font-medium text-neutral-600">Notes (optional)</span>
              <textarea
                className="mt-1 w-full rounded-md border border-neutral-300 px-2 py-1.5 text-sm"
                rows={3}
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
              />
            </label>
          )}

          {active !== "submit" && active !== "run_enrollment_decision" ? (
            <label className="block">
              <span className="text-xs font-medium text-neutral-600">Acknowledged by</span>
              <input
                className="mt-1 w-full rounded-md border border-neutral-300 px-2 py-1.5 text-sm"
                value={acknowledgedBy}
                onChange={(e) => setAcknowledgedBy(e.target.value)}
              />
            </label>
          ) : null}

          {active !== "submit" && active !== "run_enrollment_decision" ? (
            <label className="flex items-start gap-2 text-xs text-neutral-700">
              <input
                type="checkbox"
                className="mt-0.5"
                checked={riskAck}
                onChange={(e) => setRiskAck(e.target.checked)}
              />
              <span>I acknowledge this action (required by API).</span>
            </label>
          ) : null}
        </div>
      </Modal>
    </aside>
  );
}
