import { insforge } from "@/lib/insforge";
import type { Diagnosis, InvestigationRecord } from "@/types";

export async function fetchInvestigationHistory(
  userId: string,
): Promise<InvestigationRecord[]> {
  const { data, error } = await insforge.database
    .from("investigations")
    .select("*")
    .eq("user_id", userId)
    .order("timestamp", { ascending: false })
    .limit(20);

  if (error) {
    throw new Error(error.message ?? "Failed to load investigation history");
  }

  return (data ?? []) as InvestigationRecord[];
}

export async function saveInvestigation(params: {
  userId: string;
  status: string;
  namespace?: string;
  diagnosis?: Diagnosis;
}): Promise<InvestigationRecord | null> {
  const { data, error } = await insforge.database
    .from("investigations")
    .insert({
      user_id: params.userId,
      status: params.status,
      namespace: params.namespace ?? "default",
      root_cause: params.diagnosis?.root_cause ?? null,
      explanation: params.diagnosis?.explanation ?? null,
      fix: params.diagnosis?.fix ?? null,
      kubectl_command: params.diagnosis?.kubectl_command ?? null,
      confidence: params.diagnosis?.confidence ?? 0,
      timestamp: new Date().toISOString(),
    })
    .select()
    .single();

  if (error) {
    throw new Error(error.message ?? "Failed to save investigation");
  }

  return data as InvestigationRecord;
}

export async function updateInvestigationStatus(
  id: string,
  status: string,
  diagnosis?: Diagnosis,
): Promise<void> {
  const { error } = await insforge.database
    .from("investigations")
    .update({
      status,
      root_cause: diagnosis?.root_cause ?? null,
      explanation: diagnosis?.explanation ?? null,
      fix: diagnosis?.fix ?? null,
      kubectl_command: diagnosis?.kubectl_command ?? null,
      confidence: diagnosis?.confidence ?? 0,
    })
    .eq("id", id);

  if (error) {
    throw new Error(error.message ?? "Failed to update investigation");
  }
}
