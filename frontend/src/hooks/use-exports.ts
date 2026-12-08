"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { ExportRecord } from "@/types";

export function useExports() {
  return useQuery({
    queryKey: ["exports"],
    queryFn: async () => {
      const { data } = await api.get<ExportRecord[]>("/exports");
      return data;
    },
  });
}

export function useCreateExport() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: { search_id: string; file_type: "csv" | "xlsx"; lead_ids?: string[] }) => {
      const { data } = await api.post<ExportRecord>("/exports", payload);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["exports"] });
    },
  });
}

export function downloadUrlFor(exportId: string) {
  const base = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
  return `${base}/api/v1/exports/${exportId}/download`;
}
