import Link from "next/link";
import { NewApplicationForm } from "@/components/applications/NewApplicationForm";
import { ErrorBanner } from "@/components/ui/ErrorBanner";
import { ApiError, listSeasons } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function NewApplicationPage() {
  try {
    const seasons = await listSeasons();

    return (
      <div className="space-y-8">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-semibold text-neutral-900">New application</h1>
            <p className="mt-1 text-sm text-neutral-600">
              Creates a club application in <strong>DRAFT</strong> via{" "}
              <code className="rounded bg-neutral-100 px-1 text-xs">POST /applications/</code>. Fields match the
              backend <code className="rounded bg-neutral-100 px-1 text-xs">ApplicationCreate</code> schema.
            </p>
          </div>
          <Link
            href="/applications"
            className="text-sm font-medium text-neutral-600 hover:text-neutral-900"
          >
            ← Applications
          </Link>
        </div>

        <NewApplicationForm seasons={seasons} />
      </div>
    );
  } catch (err) {
    const message = err instanceof ApiError ? err.message : "Could not load seasons.";
    return (
      <div className="space-y-4">
        <h1 className="text-2xl font-semibold text-neutral-900">New application</h1>
        <ErrorBanner title="Could not load form" message={message} />
        <Link href="/applications" className="text-sm font-medium text-neutral-700 underline">
          Back to applications
        </Link>
      </div>
    );
  }
}
