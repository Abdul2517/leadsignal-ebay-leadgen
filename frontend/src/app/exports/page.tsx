"use client";

import { Download, FileSpreadsheet, FileText } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";

import { AppShell } from "@/components/layout/app-shell";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { api, extractErrorMessage } from "@/lib/api";
import { formatDateTime } from "@/lib/utils";
import { useCreateExport, useExports } from "@/hooks/use-exports";
import { useSearches } from "@/hooks/use-searches";

export default function ExportsPage() {
  const { data: searches } = useSearches(1, 50);
  const { data: exports, isLoading } = useExports();
  const createExport = useCreateExport();
  const [selectedSearchId, setSelectedSearchId] = useState("");

  const handleCreate = async (fileType: "csv" | "xlsx") => {
    if (!selectedSearchId) {
      toast.error("Choose a search first.");
      return;
    }
    try {
      await createExport.mutateAsync({ search_id: selectedSearchId, file_type: fileType });
      toast.success(`${fileType.toUpperCase()} export generated.`);
    } catch (error) {
      toast.error(extractErrorMessage(error, "Could not generate the export."));
    }
  };

  const handleDownload = async (exportId: string, filename: string) => {
    try {
      const response = await api.get(`/exports/${exportId}/download`, { responseType: "blob" });
      const url = window.URL.createObjectURL(response.data);
      const link = document.createElement("a");
      link.href = url;
      link.download = filename;
      link.click();
      window.URL.revokeObjectURL(url);
    } catch (error) {
      toast.error(extractErrorMessage(error, "Could not download the file."));
    }
  };

  return (
    <AppShell title="Exports">
      <Card className="mb-6">
        <CardHeader>
          <CardTitle>Create export</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-wrap items-end gap-4">
          <div className="space-y-1.5">
            <Label htmlFor="search_select">Search</Label>
            <select
              id="search_select"
              className="h-10 w-72 rounded-lg border border-base-border bg-base-bg px-3 text-sm"
              value={selectedSearchId}
              onChange={(e) => setSelectedSearchId(e.target.value)}
            >
              <option value="">Select a search…</option>
              {searches?.items.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.query} ({s.result_count} leads)
                </option>
              ))}
            </select>
          </div>
          <Button variant="secondary" onClick={() => handleCreate("csv")} disabled={createExport.isPending}>
            <FileText className="h-4 w-4" /> Export CSV
          </Button>
          <Button variant="secondary" onClick={() => handleCreate("xlsx")} disabled={createExport.isPending}>
            <FileSpreadsheet className="h-4 w-4" /> Export Excel
          </Button>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Export history</CardTitle>
        </CardHeader>
        <CardContent className="p-0">
          {isLoading ? (
            <div className="p-5 space-y-3">
              {[...Array(3)].map((_, i) => (
                <Skeleton key={i} className="h-10 w-full" />
              ))}
            </div>
          ) : exports && exports.length > 0 ? (
            <table className="w-full text-sm">
              <tbody>
                {exports.map((e) => (
                  <tr key={e.id} className="border-b border-base-border last:border-0">
                    <td className="px-5 py-3 uppercase font-mono text-xs">{e.file_type}</td>
                    <td className="px-5 py-3">{e.row_count} rows</td>
                    <td className="px-5 py-3 text-base-muted">{formatDateTime(e.created_at)}</td>
                    <td className="px-5 py-3 text-right">
                      <Button
                        size="sm"
                        variant="ghost"
                        onClick={() => handleDownload(e.id, `export_${e.id.slice(0, 8)}.${e.file_type}`)}
                      >
                        <Download className="h-4 w-4" /> Download
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <div className="p-8 text-center text-sm text-base-muted">No exports yet.</div>
          )}
        </CardContent>
      </Card>
    </AppShell>
  );
}
