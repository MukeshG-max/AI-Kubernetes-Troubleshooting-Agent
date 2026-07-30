"use client";

import type { InvestigationRecord } from "@/types";

type InvestigationHistoryProps = {
  records: InvestigationRecord[];
  isLoading: boolean;
  isError: boolean;
};

function formatTimestamp(value: string) {
  return new Date(value).toLocaleString();
}

export function InvestigationHistory({
  records,
  isLoading,
  isError,
}: InvestigationHistoryProps) {
  if (isLoading) {
    return <p className="text-sm text-slate-500">Loading history...</p>;
  }

  if (isError) {
    return (
      <p className="text-sm text-amber-600">
        Could not load investigation history.
      </p>
    );
  }

  if (records.length === 0) {
    return (
      <p className="text-sm text-slate-500">
        No investigations yet. Run your first cluster investigation.
      </p>
    );
  }

  return (
    <div className="overflow-x-auto rounded-xl border border-slate-200">
      <table className="min-w-full divide-y divide-slate-200 text-sm">
        <thead className="bg-slate-50">
          <tr>
            <th className="px-4 py-3 text-left font-medium text-slate-600">
              Timestamp
            </th>
            <th className="px-4 py-3 text-left font-medium text-slate-600">
              Root Cause
            </th>
            <th className="px-4 py-3 text-left font-medium text-slate-600">
              Namespace
            </th>
            <th className="px-4 py-3 text-left font-medium text-slate-600">
              Confidence
            </th>
            <th className="px-4 py-3 text-left font-medium text-slate-600">
              Status
            </th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100 bg-white">
          {records.map((record) => (
            <tr key={record.id}>
              <td className="px-4 py-3 text-slate-700">
                {formatTimestamp(record.timestamp)}
              </td>
              <td className="max-w-xs truncate px-4 py-3 text-slate-700">
                {record.root_cause || "—"}
              </td>
              <td className="px-4 py-3 text-slate-700">
                {record.namespace || "default"}
              </td>
              <td className="px-4 py-3 text-slate-700">
                {record.confidence ?? 0}%
              </td>
              <td className="px-4 py-3">
                <span
                  className={`rounded-full px-2 py-1 text-xs font-medium ${
                    record.status === "completed"
                      ? "bg-emerald-100 text-emerald-700"
                      : record.status === "failed"
                        ? "bg-red-100 text-red-700"
                        : "bg-amber-100 text-amber-700"
                  }`}
                >
                  {record.status}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
