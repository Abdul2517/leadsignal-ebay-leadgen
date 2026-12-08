"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { formatDistanceToNow } from "date-fns";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { z } from "zod";

import { AppShell } from "@/components/layout/app-shell";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { extractErrorMessage } from "@/lib/api";
import { useCreateSearch, useSearches } from "@/hooks/use-searches";

const schema = z.object({
  query: z.string().min(1, "Describe the sellers you're looking for"),
  category_id: z.string().optional(),
  min_feedback_score: z.coerce.number().int().min(0).optional(),
  location: z.string().optional(),
  limit: z.coerce.number().int().min(1).max(200).default(50),
});
type FormValues = z.infer<typeof schema>;

const STATUS_STYLES: Record<string, string> = {
  pending: "border-base-border text-base-muted",
  running: "border-accent-amber/40 text-accent-amber bg-accent-amber/10",
  completed: "border-accent-teal/40 text-accent-teal bg-accent-teal/10",
  failed: "border-accent-rose/40 text-accent-rose bg-accent-rose/10",
};

export default function SearchesPage() {
  const { data, isLoading } = useSearches(1, 25);
  const createSearch = useCreateSearch();
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<FormValues>({ resolver: zodResolver(schema), defaultValues: { limit: 50 } });

  const onSubmit = async (values: FormValues) => {
    try {
      await createSearch.mutateAsync(values);
      toast.success("Search started — leads will populate as they're discovered.");
      reset({ query: "", limit: 50 });
    } catch (error) {
      toast.error(extractErrorMessage(error, "Could not start the search."));
    }
  };

  return (
    <AppShell title="Searches">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="lg:col-span-1 h-fit">
          <CardHeader>
            <CardTitle>New search</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
              <div className="space-y-1.5">
                <Label htmlFor="query">Keyword</Label>
                <Input id="query" placeholder="e.g. wholesale phone accessories" {...register("query")} />
                {errors.query && <p className="text-xs text-accent-rose">{errors.query.message}</p>}
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="category_id">eBay category ID (optional)</Label>
                <Input id="category_id" placeholder="e.g. 293" {...register("category_id")} />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="min_feedback_score">Min feedback score</Label>
                <Input id="min_feedback_score" type="number" placeholder="50" {...register("min_feedback_score")} />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="location">Location contains</Label>
                <Input id="location" placeholder="e.g. US" {...register("location")} />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="limit">Max sellers</Label>
                <Input id="limit" type="number" {...register("limit")} />
              </div>
              <Button type="submit" className="w-full" disabled={createSearch.isPending}>
                {createSearch.isPending ? "Starting…" : "Run search"}
              </Button>
            </form>
          </CardContent>
        </Card>

        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Your searches</CardTitle>
          </CardHeader>
          <CardContent className="p-0">
            {isLoading ? (
              <div className="p-5 space-y-3">
                {[...Array(4)].map((_, i) => (
                  <Skeleton key={i} className="h-12 w-full" />
                ))}
              </div>
            ) : data && data.items.length > 0 ? (
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left text-xs uppercase tracking-wide text-base-muted border-b border-base-border">
                    <th className="px-5 py-3 font-medium">Query</th>
                    <th className="px-5 py-3 font-medium">Status</th>
                    <th className="px-5 py-3 font-medium">Leads</th>
                    <th className="px-5 py-3 font-medium text-right">Started</th>
                  </tr>
                </thead>
                <tbody>
                  {data.items.map((s) => (
                    <tr key={s.id} className="border-b border-base-border last:border-0 hover:bg-base-raised/50">
                      <td className="px-5 py-3">
                        <Link href={`/leads?search_id=${s.id}`} className="font-medium hover:text-accent-teal">
                          {s.query}
                        </Link>
                        {s.error_message && (
                          <p className="text-xs text-accent-rose mt-1">{s.error_message}</p>
                        )}
                      </td>
                      <td className="px-5 py-3">
                        <Badge className={STATUS_STYLES[s.status]}>{s.status}</Badge>
                      </td>
                      <td className="px-5 py-3 font-mono">{s.result_count}</td>
                      <td className="px-5 py-3 text-base-muted text-right">
                        {formatDistanceToNow(new Date(s.created_at), { addSuffix: true })}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : (
              <div className="p-8 text-center text-sm text-base-muted">
                No searches yet. Start one on the left to discover public eBay business sellers.
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
