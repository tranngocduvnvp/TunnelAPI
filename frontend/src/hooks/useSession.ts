"use client";
import { useState, useEffect, useCallback } from "react";
import { getSessionStatus, triggerLogin, clearSession, type SessionStatus } from "@/lib/api";

export function useSession() {
    const [session, setSession] = useState<SessionStatus | null>(null);
    const [loading, setLoading] = useState(true);
    const [loginMessage, setLoginMessage] = useState<string | null>(null);

    const refresh = useCallback(async () => {
        try {
            const s = await getSessionStatus();
            setSession(s);
            return s;
        } catch {
            setSession(null);
        } finally {
            setLoading(false);
        }
    }, []);

    // Poll status: faster during pending login
    useEffect(() => {
        refresh();
        const interval = setInterval(() => {
            refresh();
        }, session?.login_job_status === "pending" ? 2000 : 10000);
        return () => clearInterval(interval);
    }, [refresh, session?.login_job_status]);

    const startLogin = useCallback(async () => {
        try {
            setLoginMessage("Opening browser window. Please log in with your Google account...");
            await triggerLogin();
            // Start polling quickly
            const check = setInterval(async () => {
                const s = await refresh();
                if (s?.login_job_status === "success" || s?.login_job_status === "failed") {
                    clearInterval(check);
                    setLoginMessage(
                        s.login_job_status === "success"
                            ? "✅ Login successful!"
                            : "❌ Login failed. Please try again."
                    );
                    setTimeout(() => setLoginMessage(null), 5000);
                }
            }, 2000);
        } catch (e: unknown) {
            setLoginMessage(e instanceof Error ? e.message : "Login trigger failed");
        }
    }, [refresh]);

    const disconnect = useCallback(async () => {
        await clearSession();
        await refresh();
    }, [refresh]);

    return { session, loading, loginMessage, startLogin, disconnect, refresh };
}
