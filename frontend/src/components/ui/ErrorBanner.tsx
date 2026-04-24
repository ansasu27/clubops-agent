import { cn } from "@/lib/utils";

type Props = {
  title: string;
  message: string;
  className?: string;
};

export function ErrorBanner({ title, message, className }: Props) {
  return (
    <div
      className={cn(
        "rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-950 shadow-sm",
        className
      )}
      role="alert"
    >
      <p className="font-semibold">{title}</p>
      <p className="mt-1 text-red-900/90">{message}</p>
    </div>
  );
}
