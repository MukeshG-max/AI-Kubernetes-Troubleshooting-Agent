"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import { insforge } from "@/lib/insforge";
import type { ProgressStepId } from "@/types";

type ProgressPayload = {
  step: ProgressStepId;
  index: number;
  status: "active" | "complete";
};

export function useInvestigationProgress(investigationId: string | null) {
  const [completedSteps, setCompletedSteps] = useState<ProgressStepId[]>([]);
  const [activeStep, setActiveStep] = useState<ProgressStepId | null>(null);
  const connectedRef = useRef(false);
  const progressHandlerRef = useRef<
    ((payload: ProgressPayload) => void) | null
  >(null);

  const channel = investigationId ? `investigation:${investigationId}` : null;

  useEffect(() => {
    if (!channel) {
      setCompletedSteps([]);
      setActiveStep(null);
      return;
    }

    let cancelled = false;

    async function connect() {
      await insforge.realtime.connect();
      const response = await insforge.realtime.subscribe(channel!);

      if (!response.ok || cancelled) {
        return;
      }

      connectedRef.current = true;

      const handleProgress = (payload: ProgressPayload) => {
        if (cancelled) return;
        setActiveStep(payload.status === "active" ? payload.step : null);
        if (payload.status === "complete") {
          setCompletedSteps((prev) =>
            prev.includes(payload.step) ? prev : [...prev, payload.step],
          );
        }
      };

      progressHandlerRef.current = handleProgress;
      insforge.realtime.on("progress", handleProgress);
    }

    connect();

    return () => {
      cancelled = true;
      if (connectedRef.current && channel) {
        if (progressHandlerRef.current) {
          insforge.realtime.off("progress", progressHandlerRef.current);
          progressHandlerRef.current = null;
        }
        insforge.realtime.unsubscribe(channel);
        connectedRef.current = false;
      }
    };
  }, [channel]);

  const publishProgress = useCallback(
    async (step: ProgressStepId, index: number, status: "active" | "complete") => {
      if (!channel) return;

      if (!connectedRef.current) {
        await insforge.realtime.connect();
        await insforge.realtime.subscribe(channel);
        connectedRef.current = true;
      }

      await insforge.realtime.publish(channel, "progress", {
        step,
        index,
        status,
      });

      if (status === "active") {
        setActiveStep(step);
      } else {
        setCompletedSteps((prev) =>
          prev.includes(step) ? prev : [...prev, step],
        );
        setActiveStep(null);
      }
    },
    [channel],
  );

  const resetProgress = useCallback(() => {
    setCompletedSteps([]);
    setActiveStep(null);
  }, []);

  return {
    completedSteps,
    activeStep,
    publishProgress,
    resetProgress,
  };
}
