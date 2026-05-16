import { Link } from "react-router-dom";

interface Props {
  explanation: string;
}

/**
 * Safety-invariant component: when the decision is `unknown` the UI
 * MUST NOT surface any prediction names. This card renders only the
 * deterministic explanation string + concrete recovery actions.
 */
export function UnknownState({ explanation }: Props) {
  return (
    <div
      role="status"
      data-testid="unknown-state"
      className="space-y-2 rounded border border-slate-300 bg-slate-50 p-4"
    >
      <p className="text-sm font-medium text-slate-800">
        We cannot suggest an implant system for this image.
      </p>
      <p className="text-sm text-slate-700">{explanation}</p>
      <ul className="ml-5 list-disc text-sm text-slate-700">
        <li>Re-take with higher resolution.</li>
        <li>Crop tighter around the implant.</li>
        <li>Make sure the implant fixture is fully visible.</li>
      </ul>
      <div className="pt-1">
        <Link
          to="/upload"
          className="inline-flex rounded bg-slate-900 px-3 py-1 text-sm text-white hover:bg-slate-800"
        >
          Upload another image
        </Link>
      </div>
    </div>
  );
}
