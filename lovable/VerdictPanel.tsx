// Reference component for Lovable — paste or let Lovable generate from PROMPT.md

import { ExternalLink } from "lucide-react";
import type { VerifyResponse } from "@/types/clarify";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const verdictStyles: Record<string, string> = {
  Supported: "bg-emerald-50 border-emerald-300 text-emerald-900",
  Disputed: "bg-red-50 border-red-300 text-red-900",
  Mixed: "bg-amber-50 border-amber-300 text-amber-900",
};

const tierStyles: Record<string, string> = {
  high: "bg-emerald-100 text-emerald-800",
  medium: "bg-amber-100 text-amber-800",
  low: "bg-stone-100 text-stone-600",
};

interface Props {
  result: VerifyResponse | null;
  loading?: boolean;
}

export function VerdictPanel({ result, loading }: Props) {
  if (loading) {
    return (
      <Card className="min-h-[420px] border-stone-200 shadow-sm">
        <CardContent className="flex flex-col items-center justify-center py-24 text-stone-500">
          <div className="h-8 w-8 animate-spin rounded-full border-2 border-stone-300 border-t-stone-900" />
          <p className="mt-4 text-sm font-medium">Checking trusted sources…</p>
        </CardContent>
      </Card>
    );
  }

  if (!result) {
    return (
      <Card className="min-h-[420px] border-stone-200 shadow-sm">
        <CardContent className="flex flex-col items-center justify-center py-24 text-center">
          <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-stone-100 text-stone-400">
            ◎
          </div>
          <h3 className="text-base font-semibold text-stone-900">Your verdict appears here</h3>
          <p className="mt-2 max-w-xs text-sm text-stone-500">
            Paste a headline or claim on the left, then hit Check claim.
          </p>
        </CardContent>
      </Card>
    );
  }

  const style = verdictStyles[result.verdict] ?? verdictStyles.Mixed;

  return (
    <Card className="border-stone-200 shadow-sm">
      <CardHeader className="pb-2">
        <CardTitle className="text-xs font-bold uppercase tracking-widest text-stone-500">
          Results
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className={`flex items-start justify-between rounded-xl border p-5 ${style}`}>
          <div>
            <p className="text-xs font-bold uppercase tracking-wider opacity-70">Verdict</p>
            <p className="font-serif text-3xl">{result.verdict}</p>
          </div>
          <Badge variant="secondary" className="bg-white/80">
            {result.confidence} confidence
          </Badge>
        </div>

        <div className="rounded-xl bg-stone-50 p-4">
          <p className="text-xs font-bold uppercase tracking-wider text-stone-500">Claim checked</p>
          <p className="mt-1 text-sm leading-relaxed text-stone-800">{result.claim}</p>
        </div>

        <p className="text-sm leading-relaxed text-stone-600">{result.summary}</p>

        <div>
          <div className="mb-3 flex items-center justify-between">
            <h4 className="text-sm font-semibold text-stone-900">Evidence</h4>
            <span className="text-xs text-stone-500">{result.sources.length} sources</span>
          </div>
          <div className="space-y-2">
            {result.sources.map((s) => (
              <div
                key={s.url + s.title}
                className="rounded-xl border border-stone-200 p-4 transition-colors hover:border-stone-300"
              >
                <div className="flex items-start justify-between gap-3">
                  <a
                    href={s.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-start gap-1 text-sm font-semibold text-stone-900 hover:text-stone-600"
                  >
                    {s.title}
                    <ExternalLink className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                  </a>
                  <Badge className={tierStyles[s.tier] ?? tierStyles.low}>
                    {s.tier} · {s.trust_score}
                  </Badge>
                </div>
                <p className="mt-2 line-clamp-2 text-sm text-stone-500">{s.snippet}</p>
                <p className="mt-2 text-xs text-stone-400">{s.domain}</p>
              </div>
            ))}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
