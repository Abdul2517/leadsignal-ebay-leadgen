"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { EmailDraft, Lead, LeadScore, Paginated } from "@/types";

export interface LeadFilters {
  search_id?: string;
  min_score?: number;
  has_email?: boolean;
  has_phone?: boolean;
  has_website?: boolean;
  category?: string;
  query?: string;
  sort_by?: string;
  sort_order?: "asc" | "desc";
  page?: number;
  page_size?: number;
}

export function useLeads(filters: LeadFilters) {
  return useQuery({
    queryKey: ["leads", filters],
    queryFn: async () => {
      const { data } = await api.get<Paginated<Lead>>("/leads", { params: filters });
      return data;
    },
  });
}

export function useLead(leadId: string | null) {
  return useQuery({
    queryKey: ["lead", leadId],
    queryFn: async () => {
      const { data } = await api.get<Lead>(`/leads/${leadId}`);
      return data;
    },
    enabled: !!leadId,
  });
}

export function useLeadScores(leadId: string | null) {
  return useQuery({
    queryKey: ["lead-scores", leadId],
    queryFn: async () => {
      const { data } = await api.get<LeadScore[]>(`/leads/${leadId}/scores`);
      return data;
    },
    enabled: !!leadId,
  });
}

export function useLeadEmails(leadId: string | null) {
  return useQuery({
    queryKey: ["lead-emails", leadId],
    queryFn: async () => {
      const { data } = await api.get<EmailDraft[]>(`/leads/${leadId}/emails`);
      return data;
    },
    enabled: !!leadId,
  });
}

export function useRescoreLead(leadId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async () => {
      const { data } = await api.post<LeadScore>(`/leads/${leadId}/score`);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["lead-scores", leadId] });
      queryClient.invalidateQueries({ queryKey: ["leads"] });
    },
  });
}

export function useGenerateEmail(leadId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: {
      tone: string;
      sender_name: string;
      sender_company: string;
      value_proposition: string;
    }) => {
      const { data } = await api.post<EmailDraft>(`/leads/${leadId}/emails`, payload);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["lead-emails", leadId] });
    },
  });
}
