import Link from "next/link";
import { Suspense } from "react";
import { ApplicationsFilters } from "@/components/applications/ApplicationsFilters";
import { ApplicationsTable } from "@/components/applications/ApplicationsTable";
import { ScheduleExportButton } from "@/components/applications/ScheduleExportButton";
import { ErrorBanner } from "@/components/ui/ErrorBanner";
import { ApiError, listApplications, listSeasons } from "@/lib/api";

export const dynamic = "force-dynamic";

type PageProps = {
  searchParams: Record<string, string | string[] | undefined>;
};

export default async function ApplicationsPage({ searchParams }: PageProps) {
  const seasonId = typeof searchParams.season_id === "string" ? searchParams.season_id : undefined;
  const workflowState =
    typeof searchParams.workflow_state === "string" ? searchParams.workflow_state : undefined;

  try {
    const [seasons, applications] = await Promise.all([
      listSeasons(),
      listApplications({
        season_id: seasonId,
        workflow_state: workflowState,
      }),
    ]);

    return (
      <div className="space-y-8">
        <div>
          <h1 className="text-2xl font-semibold text-neutral-900">Applications</h1>
          <p className="mt-1 text-sm text-neutral-600">
            Browse club applications. Filters use existing query params on{" "}
            <code className="rounded bg-neutral-100 px-1">GET /applications</code>.
          </p>
        </div>

        <section
          className="flex flex-col gap-4 rounded-lg border border-neutral-300 bg-neutral-50 px-4 py-4 shadow-sm sm:flex-row sm:items-stretch sm:justify-between"
          aria-label="Admin actions"
        >
          <div className="min-w-0 flex-1">
            <h2 className="text-xs font-semibold uppercase tracking-wide text-neutral-600">Admin actions</h2>
            <p className="mt-1 text-sm text-neutral-800">
              Export a semester schedule workbook from <strong>announced</strong> clubs, or start a new draft
              application.
            </p>
          </div>
          <div className="flex shrink-0 flex-col gap-3 sm:flex-row sm:items-start sm:justify-end">
            <ScheduleExportButton seasonId={seasonId} />
            <Link
              href="/applications/new"
              className="inline-flex items-center justify-center rounded-md bg-neutral-900 px-4 py-2 text-center text-sm font-medium text-white hover:bg-neutral-800 sm:min-h-[2.5rem]"
            >
              New application
            </Link>
          </div>
        </section>

        <Suspense
          fallback={
            <div className="rounded-lg border border-neutral-200 bg-neutral-50 px-4 py-3 text-sm text-neutral-600">
              Loading filters…
            </div>
          }
        >
          <ApplicationsFilters seasons={seasons} />
        </Suspense>

        <ApplicationsTable
          applications={applications}
          emptyMessage="No applications for this filter. Try clearing filters or creating a season + application via the API."
        />
      </div>
    );
  } catch (err) {
    const message = err instanceof ApiError ? err.message : "Unexpected error while calling the API.";
    return (
      <div className="space-y-4">
        <h1 className="text-2xl font-semibold text-neutral-900">Applications</h1>
        <ErrorBanner title="Could not load applications" message={message} />
      </div>
    );
  }
}
