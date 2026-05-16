interface Props {
  title: string;
  taskId: string;
}

/**
 * Temporary route placeholder used by T2.1 so /upload, /result, /history
 * exist in the router from day one. Replaced by real pages in T2.2+.
 */
export function PlaceholderPage({ title, taskId }: Props) {
  return (
    <main className="mx-auto max-w-3xl p-6">
      <h1 className="text-2xl font-bold">{title}</h1>
      <p className="mt-2 text-sm text-gray-600">Coming in {taskId}.</p>
    </main>
  );
}
