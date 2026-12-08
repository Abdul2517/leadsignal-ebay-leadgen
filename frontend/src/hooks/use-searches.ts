"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { Paginated, Search, SearchHistoryEntry } from "@/types";

export function useSearches(page = 1, pageSize = 20) {
  return useQuery({
    queryKey: ["searches", page, pageSize],
    queryFn: async () => {
      const { data } = await api.get<Paginated<Search>>("/searches", { params: { page, page_size: pageSize } });
      return data;
    },
    refetchInterval: (query) => {
      const hasActive = query.state.data?.items.some((s) => s.status === "pending" || s.status === "running");
      return hasActive ? 3000 : false;
    },
  });
}

export function useSearchHistory(page = 1, pageSize = 20) {
  return useQuery({
    queryKey: ["search-history", page, pageSize],
    queryFn: async () => {
      const { data } = await api.get<{ items: SearchHistoryEntry[] }>("/searches/history/all", {
        params: { page, page_size: pageSize },
      });
      return data.items;
    },
  });
}

export function useCreateSearch() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: {
      query: string;
      category_id?: string;
      min_feedback_score?: number;
      location?: string;
      limit?: number;
    }) => {
      const { data } = await api.post<Search>("/searches", payload);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["searches"] });
    },
  });
}
