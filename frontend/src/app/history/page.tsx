"use client";

import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { formatDateTime } from "@/lib/utils";
import { useSearchHistory } from "@/hooks/use-searches";

export default function HistoryPage() {
  const { data: history, isLoading } = useSearchHistory(1, 50);

  return (
    <AppShell title="Search history">
      <Card>
        <CardHeader>
          <CardTitle>Every search you've run</CardTitle>
        </CardHeader>
        <CardContent className="p-0">
          {isLoading ? (
            <div className="p-5 space-y-3">
              {[...Array(5)].map((_, i) => (
                <Skeleton key={i} className="h-10 w-full" />
              ))}
            </div>
          ) : history && history.length > 0 ? (
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-xs uppercase tracking-wide text-base-muted border-b border-base-border">
                  <th className="px-5 py-3 font-medium">Query</th>
                  <th className="px-5 py-3 font-medium">Results</th>
                  <th className="px-5 py-3 font-medium text-right">Run at</th>
                </tr>
              </thead>
              <tbody>
                {history.map((h) => (
                  <tr key={h.id} className="border-b border-base-border last:border-0">
                    <td className="px-5 py-3">{h.query_snapshot}</td>
                    <td className="px-5 py-3 font-mono">{h.result_count}</td>
                    <td className="px-5 py-3 text-base-muted text-right">{formatDateTime(h.created_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <div className="p-8 text-center text-sm text-base-muted">No search history yet.</div>
          )}
        </CardContent>
      </Card>
    </AppShell>
  );
}
