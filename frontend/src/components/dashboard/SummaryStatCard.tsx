import { cn } from "@/lib/utils";

type Props = {
  title: string;
  count: number;
  className?: string;
  countClassName?: string;
};

export function SummaryStatCard({ title, count, className, countClassName }: Props) {
  return (
    <div
      className={cn(
        "flex flex-col justify-between rounded-lg border border-neutral-200 bg-white p-4 shadow-sm",
        className
      )}
    >
      <h3 className="text-xs font-medium text-neutral-500">{title}</h3>
      <p className={cn("mt-2 text-3xl font-semibold tabular-nums text-neutral-900", countClassName)}>{count}</p>
    </div>
  );
}
