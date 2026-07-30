"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";

import { investigateCluster } from "@/services/api";
import {
  saveInvestigation,
  updateInvestigationStatus,
} from "@/services/investigations";
import {
  INVESTIGATION_STEPS,
  type ProgressStepId,
} from "@/types";

const STEP_DELAY_MS = 1200;

function sleep(ms: number) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

type InvestigateOptions = {
  userId: string;
  investigationId: string;
  publishProgress: (
    step: ProgressStepId,
    index: number,
    status: "active" | "complete",
  ) => Promise<void>;
  resetProgress: () => void;
};

export function useInvestigate() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({
      userId,
      investigationId,
      publishProgress,
      resetProgress,
    }: InvestigateOptions) => {
      resetProgress();

      const pendingRecord = await saveInvestigation({
        userId,
        status: "in_progress",
      });

      const progressTask = (async () => {
        for (let index = 0; index < INVESTIGATION_STEPS.length - 1; index += 1) {
          const step = INVESTIGATION_STEPS[index];
          await publishProgress(step.id, index, "active");
          await sleep(STEP_DELAY_MS);
          await publishProgress(step.id, index, "complete");
        }

        const aiStep = INVESTIGATION_STEPS[INVESTIGATION_STEPS.length - 2];
        await publishProgress(
          aiStep.id,
          INVESTIGATION_STEPS.length - 2,
          "active",
        );
      })();

      try {
        const result = await investigateCluster();
        await progressTask;

        const finalStep = INVESTIGATION_STEPS[INVESTIGATION_STEPS.length - 1];
        await publishProgress(
          finalStep.id,
          INVESTIGATION_STEPS.length - 1,
          "active",
        );
        await publishProgress(
          finalStep.id,
          INVESTIGATION_STEPS.length - 1,
          "complete",
        );

        if (pendingRecord?.id) {
          await updateInvestigationStatus(
            pendingRecord.id,
            "completed",
            result.diagnosis,
          );
        } else {
          await saveInvestigation({
            userId,
            status: "completed",
            diagnosis: result.diagnosis,
          });
        }

        await queryClient.invalidateQueries({
          queryKey: ["investigation-history", userId],
        });

        return result;
      } catch (error) {
        if (pendingRecord?.id) {
          await updateInvestigationStatus(pendingRecord.id, "failed");
        }
        throw error;
      }
    },
  });
}
