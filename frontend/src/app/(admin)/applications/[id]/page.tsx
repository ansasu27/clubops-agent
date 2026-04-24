import { notFound } from "next/navigation";
import { ApplicationDetailClient } from "@/components/applications/detail/ApplicationDetailClient";
import { ApiError, getApplicationAggregate } from "@/lib/api";

export const dynamic = "force-dynamic";

type PageProps = { params: { id: string } };

export default async function ApplicationDetailPage({ params }: PageProps) {
  try {
    const aggregate = await getApplicationAggregate(params.id);
    return <ApplicationDetailClient applicationId={params.id} initialAggregate={aggregate} />;
  } catch (err) {
    if (err instanceof ApiError && err.status === 404) {
      notFound();
    }
    throw err;
  }
}
