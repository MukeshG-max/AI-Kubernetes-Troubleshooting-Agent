"use client";

import type { ProgressStep } from "@/types";

type ProgressStepsProps = {
  steps: ProgressStep[];
  completedSteps: string[];
  activeStep: string | null;
};

export function ProgressSteps({
  steps,
  completedSteps,
  activeStep,
}: ProgressStepsProps) {
  return (
    <ol className="space-y-2">
      {steps.map((step) => {
        const isComplete = completedSteps.includes(step.id);
        const isActive = activeStep === step.id;

        return (
          <li
            key={step.id}
            className={`flex items-center gap-3 rounded-lg px-3 py-2 text-sm ${
              isComplete
                ? "bg-emerald-50 text-emerald-800"
                : isActive
                  ? "bg-blue-50 text-blue-800"
                  : "bg-slate-50 text-slate-500"
            }`}
          >
            <span className="w-5 text-center font-semibold">
              {isComplete ? "✓" : isActive ? "…" : "○"}
            </span>
            <span>{step.label}</span>
          </li>
        );
      })}
    </ol>
  );
}
