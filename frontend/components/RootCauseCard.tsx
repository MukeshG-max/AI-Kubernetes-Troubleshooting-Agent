"use client";

import type { Diagnosis } from "@/types";

type RootCauseCardProps = {
  diagnosis: Diagnosis;
};

export function RootCauseCard({ diagnosis }: RootCauseCardProps) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="mb-4 flex items-start justify-between gap-4">
        <h2 className="text-lg font-semibold text-slate-900">Root Cause</h2>
        <span className="rounded-full bg-blue-100 px-3 py-1 text-xs font-semibold text-blue-700">
          {diagnosis.confidence}% confidence
        </span>
      </div>

      <div className="space-y-4 text-sm text-slate-700">
        <div>
          <p className="font-medium text-slate-900">Summary</p>
          <p className="mt-1">{diagnosis.root_cause || "No root cause identified."}</p>
        </div>

        <div>
          <p className="font-medium text-slate-900">Explanation</p>
          <p className="mt-1 whitespace-pre-wrap">
            {diagnosis.explanation || "No explanation provided."}
          </p>
        </div>

        <div>
          <p className="font-medium text-slate-900">Recommended Fix</p>
          <p className="mt-1 whitespace-pre-wrap">
            {diagnosis.fix || "No fix recommendation provided."}
          </p>
        </div>

        {diagnosis.kubectl_command ? (
          <div>
            <p className="font-medium text-slate-900">kubectl Command</p>
            <pre className="mt-1 overflow-x-auto rounded-lg bg-slate-900 p-3 text-xs text-slate-100">
              {diagnosis.kubectl_command}
            </pre>
          </div>
        ) : null}
      </div>
    </div>
  );
}
