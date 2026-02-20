import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { Sidebar } from "@/components/layout/Sidebar";
import { AuthBanner } from "@/components/auth/AuthBanner";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });

export const metadata: Metadata = {
  title: "TunnelAPI Dashboard",
  description: "OpenAI-compatible Gemini Gateway – Manage sessions, API keys, and usage",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.variable} min-h-screen bg-[--background] text-[--foreground] antialiased`}>
        <div className="flex h-screen overflow-hidden">
          <Sidebar />
          <div className="flex flex-1 flex-col overflow-hidden">
            <AuthBanner />
            <main className="flex-1 overflow-y-auto p-6 bg-slate-950/50">
              {children}
            </main>
          </div>
        </div>
      </body>
    </html>
  );
}
