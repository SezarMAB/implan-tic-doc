import { useCallback, useRef, useState, type DragEvent } from "react";

import { type FileRejection, validateFile } from "@/lib/files";

interface Props {
  onAccepted: (file: File) => void;
  onRejected: (rejection: FileRejection) => void;
  disabled?: boolean;
}

export function Dropzone({ onAccepted, onRejected, disabled = false }: Props) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [dragging, setDragging] = useState(false);

  const handleFiles = useCallback(
    (files: FileList | null) => {
      if (!files || files.length === 0) return;
      const file = files[0]!;
      const rejection = validateFile(file);
      if (rejection) {
        onRejected(rejection);
        return;
      }
      onAccepted(file);
    },
    [onAccepted, onRejected],
  );

  const onDrop = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
    setDragging(false);
    if (disabled) return;
    handleFiles(e.dataTransfer.files);
  };

  const onDragOver = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
    if (!disabled) setDragging(true);
  };

  const onDragLeave = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
    setDragging(false);
  };

  return (
    <div
      role="button"
      tabIndex={disabled ? -1 : 0}
      aria-disabled={disabled}
      aria-label="Drop an image here, or activate to choose a file"
      data-testid="dropzone"
      data-dragging={dragging}
      onClick={() => !disabled && inputRef.current?.click()}
      onKeyDown={(e) => {
        if (disabled) return;
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          inputRef.current?.click();
        }
      }}
      onDrop={onDrop}
      onDragOver={onDragOver}
      onDragLeave={onDragLeave}
      className={
        "flex h-48 cursor-pointer flex-col items-center justify-center rounded border-2 border-dashed " +
        (dragging
          ? "border-slate-700 bg-slate-100"
          : "border-slate-300 bg-white hover:bg-slate-50") +
        (disabled ? " cursor-not-allowed opacity-50" : "")
      }
    >
      <p className="text-sm font-medium text-slate-700">
        Drop a PNG or JPEG here, or click to browse
      </p>
      <p className="mt-1 text-xs text-slate-500">Synthetic fixtures only. No real patient data.</p>
      <input
        ref={inputRef}
        type="file"
        accept="image/png,image/jpeg"
        className="hidden"
        data-testid="dropzone-input"
        onClick={(e) => e.stopPropagation()}
        onChange={(e) => handleFiles(e.target.files)}
        disabled={disabled}
      />
    </div>
  );
}
