"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import { InvestigateButton } from "@/components/InvestigateButton";
import { InvestigationHistory } from "@/components/InvestigationHistory";
import { ProgressSteps } from "@/components/ProgressSteps";
import { RootCauseCard } from "@/components/RootCauseCard";
import { useAuth } from "@/context/AuthContext";
import { useHealth } from "@/hooks/useHealth";
import { useInvestigate } from "@/hooks/useInvestigate";
import { useInvestigationHistory } from "@/hooks/useInvestigationHistory";
import { useInvestigationProgress } from "@/hooks/useInvestigationProgress";
import { INVESTIGATION_STEPS, type Diagnosis } from "@/types";

export default function DashboardPage() {
  const router = useRouter();
  const { user, isLoaded, signOut } = useAuth();
  const { data: healthData } = useHealth();
  const [investigationId, setInvestigationId] = useState<string | null>(null);
  const [diagnosis, setDiagnosis] = useState<Diagnosis | null>(null);
  const [error, setError] = useState<string | null>(null);

  const { completedSteps, activeStep, publishProgress, resetProgress } =
    useInvestigationProgress(investigationId);

  const investigateMutation = useInvestigate();
  const historyQuery = useInvestigationHistory(user?.id);

  useEffect(() => {
    if (isLoaded && !user) {
      router.replace("/sign-in");
    }
  }, [isLoaded, user, router]);

  const handleInvestigate = async () => {
    if (!user) {
      return;
    }

    const id = crypto.randomUUID();
    setInvestigationId(id);
    setDiagnosis(null);
    setError(null);

    try {
      const result = await investigateMutation.mutateAsync({
        userId: user.id,
        investigationId: id,
        publishProgress,
        resetProgress,
      });
      setDiagnosis(result.diagnosis);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Investigation failed. Please try again.",
      );
    }
  };

  const isInvestigating = investigateMutation.isPending;
  const showProgress = isInvestigating || completedSteps.length > 0;
  const backendReady = healthData?.status === "healthy";

  if (!isLoaded || !user) {
    return (
      <main className="flex min-h-screen items-center justify-center">
        <p className="text-sm text-slate-500">Loading...</p>
      </main>
    );
  }

  return (
    <main className="min-h-screen px-4 py-10">
      <div className="mx-auto max-w-3xl space-y-8">
        <header className="flex items-start justify-between gap-4">
          <div>
            <h1 className="text-3xl font-bold tracking-tight text-slate-900">
              AI Kubernetes Agent
            </h1>
            <p className="mt-1 text-sm text-slate-600">
              Signed in as {user.email}
            </p>
          </div>
          <button
            type="button"
            onClick={() => signOut().then(() => router.replace("/sign-in"))}
            className="text-sm font-medium text-slate-600 hover:text-slate-900"
          >
            Sign out
          </button>
        </header>

        <div className="flex justify-center">
          <InvestigateButton
            onClick={handleInvestigate}
            isLoading={isInvestigating}
            disabled={isInvestigating || !backendReady}
          />
        </div>

        {!backendReady ? (
          <p className="text-center text-sm text-amber-600">
            Backend is unavailable. Start the API server before investigating.
          </p>
        ) : null}

        {error ? (
          <p className="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">
            {error}
          </p>
        ) : null}

        {showProgress ? (
          <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="mb-4 text-lg font-semibold text-slate-900">
              Investigation Status
            </h2>
            <ProgressSteps
              steps={INVESTIGATION_STEPS}
              completedSteps={completedSteps}
              activeStep={activeStep}
            />
          </section>
        ) : null}

        {diagnosis ? (
          <section>
            <h2 className="mb-4 text-lg font-semibold text-slate-900">
              Diagnosis
            </h2>
            <RootCauseCard diagnosis={diagnosis} />
          </section>
        ) : null}

        <section>
          <h2 className="mb-4 text-lg font-semibold text-slate-900">
            Recent Investigations
          </h2>
          <InvestigationHistory
            records={historyQuery.data ?? []}
            isLoading={historyQuery.isLoading}
            isError={historyQuery.isError}
          />
        </section>
      </div>
    </main>
  );
}
