"use client";

import { useQuery } from "@tanstack/react-query";

import { fetchHealth } from "@/services/api";
import type { HealthResponse } from "@/types";

export function useHealth() {
  return useQuery<HealthResponse>({
    queryKey: ["health"],
    queryFn: fetchHealth,
    retry: 1,
  });
}
