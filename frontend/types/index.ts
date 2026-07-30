export interface HealthResponse {
  status: string;
  service: string;
}

export interface Diagnosis {
  root_cause: string;
  explanation: string;
  fix: string;
  kubectl_command: string;
  prevention_recommendation?: string;
  confidence: number;
  confidence_reasoning?: string;
}

export interface InvestigationResponse {
  status: string;
  investigation: Record<string, unknown>;
  diagnosis: Diagnosis;
}

export interface InvestigationRecord {
  id: string;
  user_id: string;
  timestamp: string;
  root_cause: string | null;
  namespace: string | null;
  confidence: number | null;
  status: string;
  explanation?: string | null;
  fix?: string | null;
  kubectl_command?: string | null;
  created_at?: string;
}

export type ProgressStepId =
  | "pods"
  | "logs"
  | "events"
  | "deployments"
  | "networking"
  | "ai_reasoning"
  | "root_cause";

export interface ProgressStep {
  id: ProgressStepId;
  label: string;
}

export const INVESTIGATION_STEPS: ProgressStep[] = [
  { id: "pods", label: "Checking Pods" },
  { id: "logs", label: "Reading Logs" },
  { id: "events", label: "Analyzing Events" },
  { id: "deployments", label: "Inspecting Deployments" },
  { id: "networking", label: "Checking Networking" },
  { id: "ai_reasoning", label: "AI Reasoning" },
  { id: "root_cause", label: "Root Cause Found" },
];
