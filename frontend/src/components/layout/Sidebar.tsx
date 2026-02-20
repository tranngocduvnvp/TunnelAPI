"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutDashboard, Settings, Key, BarChart3, MessageSquare, Zap } from "lucide-react";
import { SessionStatusDot } from "@/components/auth/AuthBanner";
import { cn } from "@/lib/utils";

const navItems = [
    { href: "/", label: "Dashboard", icon: LayoutDashboard },
    { href: "/requests", label: "Request Logs", icon: BarChart3 },
    { href: "/settings", label: "API Keys", icon: Key },
];

export function Sidebar() {
    const pathname = usePathname();
    return (
        <div className="flex h-screen w-60 shrink-0 flex-col border-r border-slate-800 bg-slate-950">
            {/* Logo */}
            <div className="flex h-14 items-center gap-2.5 border-b border-slate-800 px-4">
                <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-violet-600">
                    <Zap className="h-4 w-4 text-white" />
                </div>
                <span className="font-bold tracking-tight text-slate-100">TunnelAPI</span>
            </div>

            {/* Nav */}
            <nav className="flex-1 space-y-0.5 p-3 overflow-auto">
                {navItems.map(({ href, label, icon: Icon }) => {
                    const active = pathname === href;
                    return (
                        <Link
                            key={href}
                            href={href}
                            className={cn(
                                "flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
                                active
                                    ? "bg-violet-600/20 text-violet-300"
                                    : "text-slate-400 hover:bg-slate-800 hover:text-slate-100"
                            )}
                        >
                            <Icon className="h-4 w-4 shrink-0" />
                            {label}
                        </Link>
                    );
                })}
            </nav>

            {/* Footer: session status */}
            <div className="border-t border-slate-800 px-4 py-3">
                <div className="flex items-center gap-2 text-xs text-slate-500">
                    <SessionStatusDot />
                    <span>Gemini Session</span>
                </div>
                <p className="mt-0.5 text-[10px] text-slate-600">Port 8000 · v1.0.0</p>
            </div>
        </div>
    );
}
