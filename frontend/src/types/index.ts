export interface User {
  id: string;
  email: string;
  full_name: string;
  role: "admin" | "user";
  is_active: boolean;
  last_login_at: string | null;
  created_at: string;
}

export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface Search {
  id: string;
  query: string;
  category_id: string | null;
  status: "pending" | "running" | "completed" | "failed";
  result_count: number;
  error_message: string | null;
  created_at: string;
}

export interface SearchHistoryEntry {
  id: string;
  search_id: string | null;
  query_snapshot: string;
  result_count: number;
  created_at: string;
}

export interface Lead {
  id: string;
  search_id: string;
  ebay_username: string;
  store_name: string | null;
  ebay_store_url: string | null;
  category: string | null;
  feedback_score: number | null;
  positive_feedback_percent: number | null;
  location: string | null;
  website_url: string | null;
  public_email: string | null;
  public_phone: string | null;
  linkedin_url: string | null;
  enrichment_status: "pending" | "found" | "partial" | "not_found";
  created_at: string;
  latest_score?: LeadScore | null;
}

export interface LeadScore {
  id: string;
  lead_id: string;
  score: number;
  grade: string;
  reasoning: string;
  model_used: string;
  created_at: string;
}

export interface EmailDraft {
  id: string;
  lead_id: string;
  subject: string;
  body: string;
  tone: string;
  model_used: string;
  created_at: string;
}

export interface Paginated<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface ExportRecord {
  id: string;
  search_id: string | null;
  file_type: "csv" | "xlsx";
  row_count: number;
  created_at: string;
  download_url: string;
}
