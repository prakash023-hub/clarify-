// Paste into Lovable: src/types/clarify.ts

export type Verdict = "Supported" | "Mixed" | "Disputed";

export interface Source {
  title: string;
  url: string;
  snippet: string;
  domain: string;
  trust_score: number;
  tier: "high" | "medium" | "low";
}

export interface VerifyResponse {
  claim: string;
  verdict: Verdict;
  confidence: string;
  summary: string;
  mode: string;
  sources: Source[];
}

export interface HealthResponse {
  ok: boolean;
  live_search: boolean;
}

export const EXAMPLES = [
  { label: "Startup stats", claim: "90% of startups fail in their first year" },
  { label: "AI & PMs", claim: "AI will replace all product managers by 2027" },
  { label: "Health myth", claim: "Drinking bleach cures COVID-19" },
  { label: "Medicine", claim: "Paracetamol is safe at label dose for fever" },
] as const;
