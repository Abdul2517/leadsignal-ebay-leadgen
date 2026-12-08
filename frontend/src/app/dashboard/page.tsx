"use client";

import { formatDistanceToNow } from "date-fns";
import { Activity, Mail, Radar, Users } from "lucide-react";
import Link from "next/link";

import { AppShell } from "@/components/layout/app-shell";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useSearches } from "@/hooks/use-searches";
import { useLeads } from "@/hooks/use-leads";

const STATUS_COLORS: Record<string, string> = {
  pending: "text-base-muted",
  running: "text-accent-amber",
  completed: "text-accent-teal",
  failed: "text-accent-rose",
};

export default function DashboardPage() {
  const { data: searches, isLoading: searchesLoading } = useSearches(1, 5);
  const { data: leads, isLoading: leadsLoading } = useLeads({ page: 1, page_size: 1 });
  const { data: enrichedLeads } = useLeads({ page: 1, page_size: 1, has_email: true });

  const stats = [
    { label: "Total leads", value: leads?.total ?? "—", icon: Users },
    { label: "With public contact", value: enrichedLeads?.total ?? "—", icon: Mail },
    { label: "Active searches", value: searches?.items.filter((s) => s.status === "running").length ?? "—", icon: Radar },
    { label: "Searches run", value: searches?.total ?? "—", icon: Activity },
  ];

  return (
    <AppShell title="Dashboard">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        {stats.map(({ label, value, icon: Icon }) => (
          <Card key={label}>
            <CardContent className="flex items-center justify-between py-5">
              <div>
                <p className="text-xs text-base-muted uppercase tracking-wide mb-1">{label}</p>
                <p className="text-2xl font-semibold font-mono">{value}</p>
              </div>
              <div className="h-9 w-9 rounded-lg bg-accent-teal/10 flex items-center justify-center">
                <Icon className="h-4 w-4 text-accent-teal" />
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Recent searches</CardTitle>
          <Link href="/searches" className="text-xs text-accent-teal hover:underline">
            View all
          </Link>
        </CardHeader>
        <CardContent className="p-0">
          {searchesLoading ? (
            <div className="p-5 space-y-3">
              {[...Array(3)].map((_, i) => (
                <Skeleton key={i} className="h-10 w-full" />
              ))}
            </div>
          ) : searches && searches.items.length > 0 ? (
            <table className="w-full text-sm">
              <tbody>
                {searches.items.map((s) => (
                  <tr key={s.id} className="border-b border-base-border last:border-0">
                    <td className="px-5 py-3 font-medium">{s.query}</td>
                    <td className="px-5 py-3">
                      <Badge className={STATUS_COLORS[s.status]}>{s.status}</Badge>
                    </td>
                    <td className="px-5 py-3 font-mono text-base-muted">{s.result_count} leads</td>
                    <td className="px-5 py-3 text-base-muted text-right">
                      {formatDistanceToNow(new Date(s.created_at), { addSuffix: true })}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <div className="p-8 text-center text-sm text-base-muted">
              No searches yet.{" "}
              <Link href="/searches" className="text-accent-teal hover:underline">
                Run your first search
              </Link>
              .
            </div>
          )}
        </CardContent>
      </Card>
    </AppShell>
  );
}
