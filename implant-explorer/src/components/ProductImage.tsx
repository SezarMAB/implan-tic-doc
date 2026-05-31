import { useEffect, useState } from 'react';

interface ProductImageProps {
  src: string | null;
  alt: string;
  /** short label used to derive the placeholder initial */
  fallbackLabel?: string;
  className?: string;
  imgClassName?: string;
}

/**
 * Renders a product image with object-contain on a neutral surface.
 * Lazy-loaded; on null src or load error shows a tinted placeholder
 * with the first initial of the fallback label.
 */
export function ProductImage({
  src,
  alt,
  fallbackLabel,
  className = '',
  imgClassName = '',
}: ProductImageProps) {
  const [errored, setErrored] = useState(false);

  // reset error state when src changes
  useEffect(() => setErrored(false), [src]);

  const showFallback = !src || errored;
  const initial = (fallbackLabel ?? alt ?? '?').trim().charAt(0).toUpperCase() || '?';

  return (
    <div
      className={`flex items-center justify-center overflow-hidden bg-slate-100 ${className}`}
      aria-hidden={showFallback ? undefined : true}
    >
      {showFallback ? (
        <div
          className="flex h-full w-full flex-col items-center justify-center gap-1 bg-gradient-to-br from-slate-100 to-slate-200 text-slate-400"
          role="img"
          aria-label={`${alt} (no image available)`}
        >
          <span className="text-3xl font-semibold">{initial}</span>
          <span className="text-[10px] uppercase tracking-wide">No image</span>
        </div>
      ) : (
        <img
          src={src ?? undefined}
          alt={alt}
          loading="lazy"
          decoding="async"
          onError={() => setErrored(true)}
          className={`h-full w-full object-contain ${imgClassName}`}
        />
      )}
    </div>
  );
}
