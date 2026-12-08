import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(value: string | Date): string {
  const date = typeof value === "string" ? new Date(value) : value;
  return date.toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" });
}

export function formatDateTime(value: string | Date): string {
  const date = typeof value === "string" ? new Date(value) : value;
  return date.toLocaleString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function gradeColor(grade: string): string {
  switch (grade) {
    case "A":
      return "text-accent-teal border-accent-teal/40 bg-accent-teal/10";
    case "B":
      return "text-emerald-300 border-emerald-400/40 bg-emerald-400/10";
    case "C":
      return "text-accent-amber border-accent-amber/40 bg-accent-amber/10";
    case "D":
      return "text-orange-300 border-orange-400/40 bg-orange-400/10";
    default:
      return "text-accent-rose border-accent-rose/40 bg-accent-rose/10";
  }
}
