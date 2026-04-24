import Link from "next/link";

export default function AdminLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen">
      <header className="border-b border-neutral-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-6 px-4 py-4">
          <div className="flex items-baseline gap-3">
            <Link href="/dashboard" className="text-lg font-semibold tracking-tight text-neutral-900">
              ClubOps
            </Link>
            <span className="text-xs font-medium uppercase tracking-wide text-neutral-500">Admin</span>
          </div>
          <nav className="flex items-center gap-4 text-sm font-medium">
            <Link href="/dashboard" className="text-neutral-600 hover:text-neutral-900">
              Dashboard
            </Link>
            <Link href="/applications" className="text-neutral-600 hover:text-neutral-900">
              Applications
            </Link>
          </nav>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-4 py-8">{children}</main>
    </div>
  );
}
