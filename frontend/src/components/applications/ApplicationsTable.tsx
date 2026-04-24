import Link from "next/link";
import type { ApplicationRead } from "@/lib/types";
import { WorkflowStateBadge } from "@/components/workflow/WorkflowStateBadge";
import { cn, formatDateTime } from "@/lib/utils";

type Props = {
  applications: ApplicationRead[];
  emptyMessage?: string;
};

function intakeLabel(value: boolean | null): string {
  if (value === true) return "Complete";
  if (value === false) return "Incomplete";
  return "—";
}

function intakeClass(value: boolean | null): string {
  if (value === true) return "text-emerald-800";
  if (value === false) return "text-amber-800 font-medium";
  return "text-neutral-400";
}

function enrollmentRecLabel(value: string | null): string {
  if (!value) return "—";
  const labels: Record<string, string> = {
    OPEN: "Proceed (open)",
    CANCEL: "Cancel offering",
    COMMITTEE: "Committee needed",
  };
  return labels[value] ?? value;
}

export function ApplicationsTable({
  applications,
  emptyMessage = "No applications match the current filters.",
}: Props) {
  if (applications.length === 0) {
    return (
      <div className="rounded-lg border border-dashed border-neutral-200 bg-neutral-50 px-4 py-12 text-center text-sm text-neutral-600">
        {emptyMessage}
      </div>
    );
  }

  return (
    <div className="overflow-hidden rounded-lg border border-neutral-200 bg-white shadow-sm">
      <table className="min-w-full divide-y divide-neutral-200 text-left text-sm">
        <thead className="bg-neutral-50 text-xs font-semibold uppercase tracking-wide text-neutral-600">
          <tr>
            <th className="px-4 py-3">Club</th>
            <th className="px-4 py-3">Teacher</th>
            <th className="px-4 py-3">State</th>
            <th className="px-4 py-3">Intake</th>
            <th className="px-4 py-3">Enrollment rec.</th>
            <th className="px-4 py-3">Updated</th>
            <th className="px-4 py-3 text-right">Open</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-neutral-100">
          {applications.map((row) => (
            <tr key={row.id} className="hover:bg-neutral-50/80">
              <td className="px-4 py-3 font-medium text-neutral-900">{row.proposed_club_name}</td>
              <td className="px-4 py-3 text-neutral-700">
                <div>{row.teacher_name}</div>
                <div className="text-xs text-neutral-500">{row.teacher_email}</div>
              </td>
              <td className="px-4 py-3 align-top">
                <WorkflowStateBadge state={row.workflow_state} />
              </td>
              <td className={cn("px-4 py-3", intakeClass(row.latest_intake_is_complete))}>
                {intakeLabel(row.latest_intake_is_complete)}
              </td>
              <td className="px-4 py-3 text-neutral-800">
                {enrollmentRecLabel(row.latest_enrollment_recommendation)}
              </td>
              <td className="px-4 py-3 text-neutral-600">{formatDateTime(row.updated_at)}</td>
              <td className="px-4 py-3 text-right">
                <Link
                  href={`/applications/${row.id}`}
                  className="inline-flex rounded-md border border-neutral-300 px-2.5 py-1 text-xs font-medium text-neutral-800 hover:bg-neutral-100"
                >
                  Detail
                </Link>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
