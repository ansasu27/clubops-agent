"use client";

import { useEffect } from "react";
import { cn } from "@/lib/utils";

type Props = {
  open: boolean;
  title: string;
  description?: string;
  children: React.ReactNode;
  footer?: React.ReactNode;
  onClose: () => void;
  widthClassName?: string;
};

export function Modal({ open, title, description, children, footer, onClose, widthClassName }: Props) {
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <button
        type="button"
        className="absolute inset-0 bg-black/40"
        aria-label="Close dialog"
        onClick={onClose}
      />
      <div
        className={cn(
          "relative z-10 max-h-[90vh] w-full overflow-y-auto rounded-lg border border-neutral-200 bg-white shadow-xl",
          widthClassName ?? "max-w-lg"
        )}
        role="dialog"
        aria-modal="true"
      >
        <div className="border-b border-neutral-100 px-5 py-4">
          <h2 className="text-lg font-semibold text-neutral-900">{title}</h2>
          {description ? <p className="mt-1 text-sm text-neutral-600">{description}</p> : null}
        </div>
        <div className="px-5 py-4">{children}</div>
        {footer ? <div className="border-t border-neutral-100 px-5 py-4">{footer}</div> : null}
      </div>
    </div>
  );
}
