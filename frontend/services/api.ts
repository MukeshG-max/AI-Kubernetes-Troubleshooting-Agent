import axios from "axios";

import type { HealthResponse, InvestigationResponse } from "@/types";

const apiBaseUrl =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export const apiClient = axios.create({
  baseURL: apiBaseUrl,
  headers: {
    "Content-Type": "application/json",
  },
});

export async function fetchHealth(): Promise<HealthResponse> {
  const response = await apiClient.get<HealthResponse>("/health");
  return response.data;
}

export async function investigateCluster(): Promise<InvestigationResponse> {
  try {
    const response = await apiClient.post<InvestigationResponse>(
      "/investigate",
      {},
      { timeout: 120_000 },
    );
    return response.data;
  } catch (error) {
    if (axios.isAxiosError(error)) {
      if (error.code === "ECONNABORTED") {
        throw new Error(
          "Investigation timed out. The cluster may be slow or unreachable.",
        );
      }

      const detail = error.response?.data?.detail;
      throw new Error(
        typeof detail === "string"
          ? detail
          : error.message || "Investigation request failed",
      );
    }

    throw error;
  }
}
