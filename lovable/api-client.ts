// Paste into Lovable: src/lib/api.ts

import type { HealthResponse, VerifyResponse } from "@/types/clarify";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export async function checkHealth(): Promise<HealthResponse> {
  const res = await fetch(`${API_URL}/health`);
  if (!res.ok) throw new Error("Health check failed");
  return res.json();
}

export async function verifyClaim(claim: string): Promise<VerifyResponse> {
  const res = await fetch(`${API_URL}/api/verify`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ claim }),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail ?? "Verification failed");
  }

  return res.json();
}
