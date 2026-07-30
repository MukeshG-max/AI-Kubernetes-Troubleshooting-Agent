"use client";

type InvestigateButtonProps = {
  onClick?: () => void;
  isLoading?: boolean;
  disabled?: boolean;
};

export function InvestigateButton({
  onClick,
  isLoading = false,
  disabled = false,
}: InvestigateButtonProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled || isLoading}
      className="rounded-lg bg-blue-600 px-6 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
    >
      {isLoading ? "Investigating..." : "Investigate Cluster"}
    </button>
  );
}
