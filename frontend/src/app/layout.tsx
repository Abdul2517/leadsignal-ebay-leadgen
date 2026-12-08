import { JetBrains_Mono, Inter } from "next/font/google";
import type { Metadata } from "next";

import "./globals.css";
import { Providers } from "./providers";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter", display: "swap" });
const jbMono = JetBrains_Mono({ subsets: ["latin"], variable: "--font-jbmono", display: "swap" });

export const metadata: Metadata = {
  title: "LeadSignal — eBay Business Lead Generation",
  description: "AI-powered lead generation for public eBay business sellers.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.variable} ${jbMono.variable} font-sans antialiased bg-base-bg text-base-text`}>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
