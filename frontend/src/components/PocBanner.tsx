import { POC_BANNER } from "@/contract/schemas";

/**
 * Sticky banner mounted on every route. The exact phrase comes from
 * the contract (`warning_banner` const) — never hand-edit the string.
 */
export function PocBanner() {
  return (
    <div
      role="alert"
      aria-live="polite"
      className="bg-warn-50 border-b-2 border-warn-600 text-warn-700 px-4 py-2 text-sm font-medium"
    >
      <span aria-hidden="true">⚠ </span>
      {POC_BANNER}
    </div>
  );
}
