import { useEffect, useRef, useState } from "react";
import { ShieldAlert, X } from "lucide-react";

interface ConfirmDialogProps {
  open: boolean;
  title: string;
  description: string;
  confirmLabel: string;
  requireReason?: boolean;
  defaultReason?: string;
  onConfirm: (reason: string) => void;
  onCancel: () => void;
}

export function ConfirmDialog({
  open,
  title,
  description,
  confirmLabel,
  requireReason = true,
  defaultReason = "",
  onConfirm,
  onCancel,
}: ConfirmDialogProps) {
  const ref = useRef<HTMLDialogElement>(null);
  const [reason, setReason] = useState(defaultReason);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    if (open) {
      setReason(defaultReason);
      if (!el.open) el.showModal();
    } else if (el.open) {
      el.close();
    }
  }, [open, defaultReason]);

  return (
    <dialog
      ref={ref}
      className="tnp-dialog"
      onCancel={(e) => {
        e.preventDefault();
        onCancel();
      }}
      aria-labelledby="confirm-dialog-title"
    >
      <div className="border-t-4 border-[#9B1C1C] p-5 space-y-4">
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-start gap-2.5">
            <ShieldAlert className="w-5 h-5 text-[#9B1C1C] shrink-0 mt-0.5" aria-hidden="true" />
            <div>
              <h2 id="confirm-dialog-title" className="text-base font-bold text-[#111827]">
                {title}
              </h2>
              <p className="text-sm text-[#4B5563] mt-1">{description}</p>
            </div>
          </div>
          <button
            type="button"
            onClick={onCancel}
            aria-label="Close confirmation dialog"
            className="p-1 rounded text-[#4B5563] hover:bg-slate-100"
          >
            <X className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>

        {requireReason && (
          <div className="space-y-1.5">
            <label htmlFor="confirm-reason-input" className="block text-xs font-semibold text-[#111827]">
              Audit Reason (recorded in hash-chained audit trail)
            </label>
            <input
              id="confirm-reason-input"
              name="audit_reason"
              type="text"
              autoComplete="off"
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              placeholder="e.g., Risk signal observed / Scope completed…"
              className="w-full text-sm border border-[#DDD9CE] rounded px-3 py-2 bg-white"
            />
          </div>
        )}

        <div className="flex items-center justify-end gap-2 pt-2 border-t border-[#DDD9CE]">
          <button
            type="button"
            onClick={onCancel}
            className="px-4 py-2 text-sm font-medium rounded border border-[#DDD9CE] bg-white text-[#111827] hover:bg-slate-50"
          >
            Cancel
          </button>
          <button
            type="button"
            disabled={requireReason && !reason.trim()}
            onClick={() => onConfirm(reason.trim())}
            className="px-4 py-2 text-sm font-semibold rounded bg-[#9B1C1C] text-white hover:bg-[#7F1D1D] disabled:opacity-40"
          >
            {confirmLabel}
          </button>
        </div>
      </div>
    </dialog>
  );
}
