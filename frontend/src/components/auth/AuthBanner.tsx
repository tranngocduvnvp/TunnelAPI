"use client";
import { AlertTriangle, Chrome, Loader2, LogOut, CheckCircle2 } from "lucide-react";
import { useSession } from "@/hooks/useSession";

export function AuthBanner() {
    const { session, loading, loginMessage, startLogin, disconnect } = useSession();

    if (loading || !session) return null;
    if (session.logged_in && session.login_job_status !== "pending") return null;

    const isPending = session.login_job_status === "pending";

    return (
        <div className={`relative w-full px-4 py-3 text-sm font-medium flex items-center gap-3 border-b ${isPending
                ? "bg-amber-950/60 border-amber-800 text-amber-200"
                : "bg-red-950/60 border-red-800 text-red-200"
            }`}>
            {isPending ? (
                <Loader2 className="h-4 w-4 shrink-0 animate-spin text-amber-400" />
            ) : (
                <AlertTriangle className="h-4 w-4 shrink-0 text-red-400" />
            )}
            <span className="flex-1">
                {loginMessage || (
                    isPending
                        ? "Waiting for Google login… Please complete login in the browser window."
                        : "⚠️ Gemini account not connected. API calls will fail until you log in."
                )}
            </span>
            {!isPending && (
                <button
                    onClick={startLogin}
                    className="flex items-center gap-2 shrink-0 px-3 py-1.5 rounded-md bg-violet-600 hover:bg-violet-500 text-white transition-colors text-xs font-semibold"
                >
                    <Chrome className="h-3.5 w-3.5" />
                    Connect Google Account
                </button>
            )}
            {session.logged_in && !isPending && (
                <button
                    onClick={disconnect}
                    title="Disconnect"
                    className="ml-1 p-1.5 rounded-md hover:bg-white/10 transition-colors"
                >
                    <LogOut className="h-3.5 w-3.5" />
                </button>
            )}
        </div>
    );
}


export function SessionStatusDot() {
    const { session, loading } = useSession();

    if (loading) return <span className="h-2 w-2 rounded-full bg-slate-600 animate-pulse" />;

    const isPending = session?.login_job_status === "pending";
    const isOk = session?.logged_in && !isPending;

    return (
        <span
            title={isOk ? "Gemini connected" : isPending ? "Connecting…" : "Not connected"}
            className={`h-2 w-2 rounded-full shrink-0 ${isOk ? "bg-emerald-400" : isPending ? "bg-amber-400 animate-pulse" : "bg-red-500"
                }`}
        />
    );
}
