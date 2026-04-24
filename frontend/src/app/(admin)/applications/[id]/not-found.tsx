import Link from "next/link";

export default function ApplicationNotFound() {
  return (
    <div className="mx-auto max-w-lg space-y-4 py-12 text-center">
      <h1 className="text-xl font-semibold text-neutral-900">Application not found</h1>
      <p className="text-sm text-neutral-600">This id does not exist in the ClubOps API.</p>
      <Link href="/applications" className="text-sm font-medium text-neutral-800 underline">
        Back to applications
      </Link>
    </div>
  );
}
