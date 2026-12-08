"use client";

import {
  LayoutDashboard,
  Search as SearchIcon,
  Users,
  Download,
  History,
  Settings as SettingsIcon,
  Radar,
} from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";

import { cn } from "@/lib/utils";

const NAV_ITEMS = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/searches", label: "Searches", icon: SearchIcon },
  { href: "/leads", label: "Leads", icon: Users },
  { href: "/exports", label: "Exports", icon: Download },
  { href: "/history", label: "History", icon: History },
  { href: "/settings", label: "Settings", icon: SettingsIcon },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="hidden lg:flex lg:flex-col w-60 shrink-0 border-r border-base-border bg-base-surface">
      <div className="flex items-center gap-2 px-5 h-16 border-b border-base-border">
        <Radar className="h-5 w-5 text-accent-teal" strokeWidth={2.2} />
        <span className="font-semibold tracking-tight">LeadSignal</span>
      </div>
      <nav className="flex-1 px-3 py-4 space-y-1">
        {NAV_ITEMS.map(({ href, label, icon: Icon }) => {
          const active = pathname?.startsWith(href);
          return (
            <Link
              key={href}
              href={href}
              className={cn(
                "flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors",
                active
                  ? "bg-accent-teal/10 text-accent-teal border border-accent-teal/30"
                  : "text-base-muted hover:bg-base-raised hover:text-base-text border border-transparent"
              )}
            >
              <Icon className="h-4 w-4" />
              {label}
            </Link>
          );
        })}
      </nav>
      <div className="px-5 py-4 border-t border-base-border text-[11px] text-base-muted">
        Public data only · eBay Browse API
      </div>
    </aside>
  );
}
