"use client";

import { useQuery } from "@tanstack/react-query";

import { fetchInvestigationHistory } from "@/services/investigations";
import type { InvestigationRecord } from "@/types";

export function useInvestigationHistory(userId: string | undefined) {
  return useQuery<InvestigationRecord[]>({
    queryKey: ["investigation-history", userId],
    queryFn: () => fetchInvestigationHistory(userId!),
    enabled: Boolean(userId),
  });
}
