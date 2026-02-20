"use client";
import { useState } from "react";
import { useLogs } from "@/hooks/useStats";
import { ChevronLeft, ChevronRight, RefreshCw, Clock, Cpu, DollarSign } from "lucide-react";

const PAGE_SIZE = 20;

export default function RequestsPage() {
    const [page, setPage] = useState(1);
    const { data, loading, error, refresh } = useLogs(page, PAGE_SIZE);

    const totalPages = data ? Math.ceil(data.total / PAGE_SIZE) : 1;

    return (
        <div className="max-w-7xl mx-auto space-y-6">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-2xl font-bold text-slate-100">Request Logs</h1>
                    <p className="text-sm text-slate-500 mt-0.5">
                        {data?.total ?? "–"} total requests
                    </p>
                </div>
                <button
                    onClick={refresh}
                    className="flex items-center gap-2 px-3 py-2 rounded-lg border border-slate-700 text-slate-400 hover:bg-slate-800 hover:text-slate-100 transition-colors text-sm"
                >
                    <RefreshCw className="h-3.5 w-3.5" />
                    Refresh
                </button>
            </div>

            {/* Error */}
            {error && (
                <div className="rounded-lg border border-red-800 bg-red-950/40 px-4 py-3 text-sm text-red-300">{error}</div>
            )}

            {/* Table */}
            <div className="rounded-xl border border-slate-800 bg-slate-900 overflow-hidden">
                {/* Column headers */}
                <div className="grid grid-cols-[2fr_1fr_1fr_1fr_1fr_1fr] gap-4 px-5 py-3 border-b border-slate-800 text-xs font-semibold text-slate-500 uppercase tracking-wider">
                    <span>Model</span>
                    <span>Prompt Tokens</span>
                    <span>Completion</span>
                    <span>Total</span>
                    <span>Cost</span>
                    <span>Time</span>
                </div>

                {/* Loading skeleton */}
                {loading && (
                    <div className="divide-y divide-slate-800">
                        {[...Array(8)].map((_, i) => (
                            <div key={i} className="h-14 px-5 py-3 animate-pulse flex gap-4 items-center">
                                <div className="h-3 bg-slate-800 rounded w-28" />
                                <div className="h-3 bg-slate-800 rounded w-16" />
                                <div className="h-3 bg-slate-800 rounded w-16" />
                                <div className="h-3 bg-slate-800 rounded w-16" />
                                <div className="h-3 bg-slate-800 rounded w-16" />
                                <div className="h-3 bg-slate-800 rounded w-24" />
                            </div>
                        ))}
                    </div>
                )}

                {/* Rows */}
                {!loading && data?.items.length === 0 && (
                    <div className="py-16 text-center text-sm text-slate-600">
                        No requests yet. Send your first request using the OpenAI SDK.
                    </div>
                )}
                {!loading && (
                    <div className="divide-y divide-slate-800">
                        {data?.items.map((log) => (
                            <div
                                key={log.id}
                                className="grid grid-cols-[2fr_1fr_1fr_1fr_1fr_1fr] gap-4 px-5 py-3.5 table-row-hover items-center"
                            >
                                {/* Model */}
                                <div className="flex items-center gap-2">
                                    <Cpu className="h-3.5 w-3.5 text-violet-400 shrink-0" />
                                    <span className="text-sm font-medium text-slate-300">{log.model}</span>
                                    {log.api_key && (
                                        <span className="badge badge-purple hidden xl:inline-flex">{log.api_key}</span>
                                    )}
                                </div>

                                {/* Prompt tokens */}
                                <span className="text-sm text-slate-400">{log.prompt_tokens.toLocaleString()}</span>

                                {/* Completion tokens */}
                                <span className="text-sm text-slate-400">{log.completion_tokens.toLocaleString()}</span>

                                {/* Total tokens */}
                                <span className="text-sm font-medium text-slate-300">{log.total_tokens.toLocaleString()}</span>

                                {/* Cost */}
                                <div className="flex items-center gap-1 text-sm text-emerald-400">
                                    <DollarSign className="h-3 w-3" />
                                    {log.cost.toFixed(5)}
                                </div>

                                {/* Timestamp */}
                                <div className="flex items-center gap-1 text-xs text-slate-500">
                                    <Clock className="h-3 w-3 shrink-0" />
                                    {new Date(log.created_at).toLocaleString()}
                                </div>
                            </div>
                        ))}
                    </div>
                )}

                {/* Pagination */}
                {(data?.total ?? 0) > PAGE_SIZE && (
                    <div className="flex items-center justify-between px-5 py-3 border-t border-slate-800">
                        <span className="text-xs text-slate-600">
                            Page {page} of {totalPages} · {data?.total} total
                        </span>
                        <div className="flex items-center gap-2">
                            <button
                                onClick={() => setPage((p) => Math.max(1, p - 1))}
                                disabled={page === 1}
                                className="p-1.5 rounded-lg text-slate-500 hover:bg-slate-800 hover:text-slate-200 disabled:opacity-30 transition-colors"
                            >
                                <ChevronLeft className="h-4 w-4" />
                            </button>
                            <button
                                onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                                disabled={page === totalPages}
                                className="p-1.5 rounded-lg text-slate-500 hover:bg-slate-800 hover:text-slate-200 disabled:opacity-30 transition-colors"
                            >
                                <ChevronRight className="h-4 w-4" />
                            </button>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}
