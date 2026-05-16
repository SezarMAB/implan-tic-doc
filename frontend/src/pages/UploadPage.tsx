import { useMutation } from "@tanstack/react-query";
import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";

import { ApiError, analyze } from "@/api/client";
import { Dropzone } from "@/components/Dropzone";
import type { AnalyzeResponse } from "@/contract/schemas";
import { type FileRejection } from "@/lib/files";
import { queryClient } from "@/queryClient";

export function UploadPage() {
  const navigate = useNavigate();
  const [file, setFile] = useState<File | null>(null);
  const [rejection, setRejection] = useState<FileRejection | null>(null);

  const previewUrl = useMemo(() => (file ? URL.createObjectURL(file) : null), [file]);

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  const mutation = useMutation({
    mutationFn: (selected: File) => analyze(selected),
    onSuccess: (data: AnalyzeResponse) => {
      // Cache the full response so /result/:caseId can render without
      // an extra round-trip.
      queryClient.setQueryData(["case", data.case_id], data);
      navigate(`/result/${data.case_id}`, { state: { caseId: data.case_id } });
    },
  });

  const onAccepted = (selected: File) => {
    setRejection(null);
    setFile(selected);
  };

  const onRejected = (r: FileRejection) => {
    setFile(null);
    setRejection(r);
  };

  return (
    <main className="mx-auto max-w-3xl space-y-4 p-6">
      <header>
        <h1 className="text-2xl font-bold">Upload synthetic fixture</h1>
        <p className="text-sm text-slate-600">
          POC build — analyses run against the stub model on your machine. No image leaves
          localhost.
        </p>
      </header>

      <Dropzone onAccepted={onAccepted} onRejected={onRejected} disabled={mutation.isPending} />

      {rejection && (
        <p role="alert" data-testid="reject" className="text-sm text-red-700">
          {rejection.message}
        </p>
      )}

      {file && (
        <section
          aria-label="Selected image preview"
          data-testid="preview"
          className="space-y-3 rounded border border-slate-200 bg-white p-4"
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-slate-800">{file.name}</p>
              <p className="text-xs text-slate-500">
                {file.type} — {(file.size / 1024).toFixed(1)} KiB
              </p>
            </div>
            <button
              type="button"
              className="text-sm text-slate-600 underline"
              onClick={() => setFile(null)}
            >
              Choose another
            </button>
          </div>
          {previewUrl && (
            <img
              src={previewUrl}
              alt="staged fixture preview"
              className="max-h-72 w-auto rounded border border-slate-200"
            />
          )}

          <div className="flex items-center gap-3">
            <button
              type="button"
              data-testid="analyze-button"
              disabled={mutation.isPending}
              onClick={() => mutation.mutate(file)}
              className="rounded bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-50"
            >
              {mutation.isPending ? "Analyzing…" : "Analyze"}
            </button>
            {mutation.isError && (
              <span role="alert" data-testid="analyze-error" className="text-sm text-red-700">
                {mutation.error instanceof ApiError
                  ? mutation.error.message
                  : String(mutation.error)}
              </span>
            )}
          </div>
        </section>
      )}
    </main>
  );
}
