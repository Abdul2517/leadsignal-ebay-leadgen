"use client";

import { ExternalLink } from "lucide-react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useState } from "react";

import { AppShell } from "@/components/layout/app-shell";
import { ScoreRing } from "@/components/leads/score-ring";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { useLeads } from "@/hooks/use-leads";

const ENRICHMENT_STYLES: Record<string, string> = {
  found: "border-accent-teal/40 text-accent-teal bg-accent-teal/10",
  partial: "border-accent-amber/40 text-accent-amber bg-accent-amber/10",
  not_found: "border-base-border text-base-muted",
  pending: "border-base-border text-base-muted",
};

export default function LeadsPage() {
  const searchParams = useSearchParams();
  const searchIdParam = searchParams.get("search_id") || undefined;

  const [page, setPage] = useState(1);
  const [query, setQuery] = useState("");
  const [hasEmail, setHasEmail] = useState<boolean | undefined>(undefined);
  const [sortBy, setSortBy] = useState<"created_at" | "feedback_score" | "score" | "store_name">("created_at");
  const [sortOrder, setSortOrder] = useState<"asc" | "desc">("desc");

  const { data, isLoading } = useLeads({
    search_id: searchIdParam,
    query: query || undefined,
    has_email: hasEmail,
    sort_by: sortBy,
    sort_order: sortOrder,
    page,
    page_size: 25,
  });

  const toggleSort = (column: typeof sortBy) => {
    if (sortBy === column) {
      setSortOrder(sortOrder === "asc" ? "desc" : "asc");
    } else {
      setSortBy(column);
      setSortOrder("desc");
    }
  };

  return (
    <AppShell title="Leads">
      <Card className="mb-6">
        <CardContent className="flex flex-wrap items-end gap-4 py-4">
          <div className="space-y-1.5">
            <Label htmlFor="query">Search</Label>
            <Input
              id="query"
              placeholder="Store name or username"
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                setPage(1);
              }}
              className="w-56"
            />
          </div>
          <div className="space-y-1.5">
            <Label>Contact</Label>
            <div className="flex gap-2">
              <Button
                size="sm"
                variant={hasEmail === undefined ? "secondary" : "ghost"}
                onClick={() => setHasEmail(undefined)}
              >
                All
              </Button>
              <Button size="sm" variant={hasEmail === true ? "secondary" : "ghost"} onClick={() => setHasEmail(true)}>
                Has email
              </Button>
              <Button
                size="sm"
                variant={hasEmail === false ? "secondary" : "ghost"}
                onClick={() => setHasEmail(false)}
              >
                No email
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>{data ? `${data.total} leads` : "Leads"}</CardTitle>
        </CardHeader>
        <CardContent className="p-0 overflow-x-auto">
          {isLoading ? (
            <div className="p-5 space-y-3">
              {[...Array(6)].map((_, i) => (
                <Skeleton key={i} className="h-12 w-full" />
              ))}
            </div>
          ) : data && data.items.length > 0 ? (
            <>
              <table className="w-full text-sm min-w-[900px]">
                <thead>
                  <tr className="text-left text-xs uppercase tracking-wide text-base-muted border-b border-base-border">
                    <th className="px-5 py-3 font-medium cursor-pointer" onClick={() => toggleSort("store_name")}>
                      Seller
                    </th>
                    <th className="px-5 py-3 font-medium">Category</th>
                    <th
                      className="px-5 py-3 font-medium cursor-pointer"
                      onClick={() => toggleSort("feedback_score")}
                    >
                      eBay feedback
                    </th>
                    <th className="px-5 py-3 font-medium">Public contact</th>
                    <th className="px-5 py-3 font-medium cursor-pointer" onClick={() => toggleSort("score")}>
                      AI score
                    </th>
                    <th className="px-5 py-3 font-medium" />
                  </tr>
                </thead>
                <tbody>
                  {data.items.map((lead) => (
                    <tr key={lead.id} className="border-b border-base-border last:border-0 hover:bg-base-raised/50">
                      <td className="px-5 py-3">
                        <Link href={`/leads/${lead.id}`} className="font-medium hover:text-accent-teal">
                          {lead.store_name || lead.ebay_username}
                        </Link>
                        <p className="text-xs text-base-muted font-mono">@{lead.ebay_username}</p>
                      </td>
                      <td className="px-5 py-3 text-base-muted">{lead.category || "—"}</td>
                      <td className="px-5 py-3 font-mono">
                        {lead.feedback_score ?? "—"}
                        {lead.positive_feedback_percent && (
                          <span className="text-base-muted"> · {lead.positive_feedback_percent}%</span>
                        )}
                      </td>
                      <td className="px-5 py-3">
                        <Badge className={ENRICHMENT_STYLES[lead.enrichment_status]}>
                          {lead.enrichment_status.replace("_", " ")}
                        </Badge>
                      </td>
                      <td className="px-5 py-3">
                        <ScoreRing score={lead.latest_score?.score} grade={lead.latest_score?.grade} size={36} />
                      </td>
                      <td className="px-5 py-3 text-right">
                        {lead.ebay_store_url && (
                          <a
                            href={lead.ebay_store_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-base-muted hover:text-accent-teal inline-flex"
                          >
                            <ExternalLink className="h-4 w-4" />
                          </a>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <div className="flex items-center justify-between px-5 py-3 border-t border-base-border text-sm text-base-muted">
                <span>
                  Page {data.page} of {data.total_pages}
                </span>
                <div className="flex gap-2">
                  <Button size="sm" variant="secondary" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>
                    Previous
                  </Button>
                  <Button
                    size="sm"
                    variant="secondary"
                    disabled={page >= data.total_pages}
                    onClick={() => setPage((p) => p + 1)}
                  >
                    Next
                  </Button>
                </div>
              </div>
            </>
          ) : (
            <div className="p-8 text-center text-sm text-base-muted">
              No leads match your filters yet.
            </div>
          )}
        </CardContent>
      </Card>
    </AppShell>
  );
}
