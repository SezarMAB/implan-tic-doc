/** Pretty-print a snake_case / lower token, e.g. "drilled_with" -> "Drilled with". */
export function humanize(token: string | null | undefined): string {
  if (!token) return '';
  return token
    .replace(/[_-]+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
    .replace(/^\w/, (c) => c.toUpperCase());
}

/** Format a number list like diameters/lengths as "3.5, 4, 4.5". */
export function numberList(values: number[] | null | undefined): string {
  if (!values || values.length === 0) return '';
  return values.map((v) => `${v}`).join(', ');
}

/** First non-empty string among candidates. */
export function firstOf(...vals: (string | null | undefined)[]): string | undefined {
  for (const v of vals) if (v && v.trim()) return v;
  return undefined;
}
