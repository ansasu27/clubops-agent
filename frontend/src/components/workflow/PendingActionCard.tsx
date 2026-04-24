import Link from "next/link";
import { cn } from "@/lib/utils";

type Props = {
  title: string;
  count: number;
  href: string;
  actionLabel?: string;
  className?: string;
};

export function PendingActionCard({
  title,
  count,
  href,
  actionLabel = "View",
  className,
}: Props) {
  return (
    <div
      className={cn(
        "flex flex-col justify-between rounded-lg border border-neutral-200 bg-white p-4 shadow-sm",
        className
      )}
    >
      <h3 className="text-sm font-semibold text-neutral-900">{title}</h3>
      <div className="mt-4 flex items-end justify-between gap-3">
        <p className="text-3xl font-semibold tabular-nums text-neutral-900">{count}</p>
        <Link
          href={href}
          className="shrink-0 rounded-md bg-neutral-900 px-3 py-1.5 text-xs font-medium text-white hover:bg-neutral-800"
        >
          {actionLabel}
        </Link>
      </div>
    </div>
  );
}
