"use client";
import { useState, useEffect, useCallback } from "react";
import { getApiKeys, createApiKey, toggleApiKey, deleteApiKey, type ApiKey } from "@/lib/api";
import { Plus, Copy, Check, Trash2, ToggleLeft, ToggleRight, Key } from "lucide-react";

export default function SettingsPage() {
    const [keys, setKeys] = useState<ApiKey[]>([]);
    const [loading, setLoading] = useState(true);
    const [creating, setCreating] = useState(false);
    const [copiedId, setCopiedId] = useState<number | null>(null);
    const [error, setError] = useState<string | null>(null);

    const refresh = useCallback(async () => {
        setLoading(true);
        try {
            setKeys(await getApiKeys());
        } catch (e: unknown) {
            setError(e instanceof Error ? e.message : "Failed to load keys");
        } finally {
            setLoading(false);
        }
    }, []);

    useEffect(() => { refresh(); }, [refresh]);

    const handleCreate = async () => {
        setCreating(true);
        try {
            const k = await createApiKey();
            setKeys((prev) => [k, ...prev]);
        } catch (e: unknown) {
            setError(e instanceof Error ? e.message : "Failed to create key");
        } finally {
            setCreating(false);
        }
    };

    const handleCopy = (key: ApiKey) => {
        navigator.clipboard.writeText(key.key);
        setCopiedId(key.id);
        setTimeout(() => setCopiedId(null), 2000);
    };

    const handleToggle = async (key: ApiKey) => {
        try {
            const updated = await toggleApiKey(key.id, !key.is_active);
            setKeys((prev) => prev.map((k) => (k.id === updated.id ? updated : k)));
        } catch (e: unknown) {
            setError(e instanceof Error ? e.message : "Failed to toggle key");
        }
    };

    const handleDelete = async (key: ApiKey) => {
        if (!confirm(`Delete key ${key.key.slice(0, 20)}...?`)) return;
        try {
            await deleteApiKey(key.id);
            setKeys((prev) => prev.filter((k) => k.id !== key.id));
        } catch (e: unknown) {
            setError(e instanceof Error ? e.message : "Failed to delete key");
        }
    };

    return (
        <div className="max-w-4xl mx-auto space-y-6">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-2xl font-bold text-slate-100">API Keys</h1>
                    <p className="text-sm text-slate-500 mt-0.5">
                        Use these keys to authenticate requests to the TunnelAPI.
                    </p>
                </div>
                <button
                    onClick={handleCreate}
                    disabled={creating}
                    className="flex items-center gap-2 px-4 py-2 rounded-lg bg-violet-600 hover:bg-violet-500 text-white text-sm font-medium transition-colors disabled:opacity-60"
                >
                    <Plus className="h-4 w-4" />
                    {creating ? "Generating…" : "New Key"}
                </button>
            </div>

            {error && (
                <div className="rounded-lg border border-red-800 bg-red-950/40 px-4 py-3 text-sm text-red-300">
                    {error}
                    <button onClick={() => setError(null)} className="ml-3 underline">Dismiss</button>
                </div>
            )}

            {/* Usage instructions */}
            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
                <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Example Usage</h3>
                <pre className="text-xs text-slate-400 overflow-x-auto bg-slate-950 rounded p-3 border border-slate-800">
                    {`from openai import OpenAI
client = OpenAI(base_url="http://localhost:8000/v1", api_key="<your-key>")
response = client.chat.completions.create(
    model="gemini-3-pro",
    messages=[{"role": "user", "content": "Hello!"}]
)`}
                </pre>
            </div>

            {/* Keys Table */}
            <div className="rounded-xl border border-slate-800 bg-slate-900 overflow-hidden">
                <div className="px-5 py-4 border-b border-slate-800 flex items-center gap-2">
                    <Key className="h-4 w-4 text-slate-500" />
                    <span className="text-sm font-semibold text-slate-300">Keys ({keys.length})</span>
                </div>
                {loading ? (
                    <div className="divide-y divide-slate-800">
                        {[...Array(2)].map((_, i) => (
                            <div key={i} className="px-5 py-4 h-16 animate-pulse bg-slate-800/30" />
                        ))}
                    </div>
                ) : keys.length === 0 ? (
                    <div className="px-5 py-10 text-center text-sm text-slate-600">
                        No API keys yet. Click <strong className="text-slate-400">New Key</strong> to create one.
                    </div>
                ) : (
                    <div className="divide-y divide-slate-800">
                        {keys.map((key) => (
                            <div key={key.id} className="flex items-center gap-4 px-5 py-4 table-row-hover">
                                {/* Status indicator */}
                                <span className={`h-2 w-2 rounded-full shrink-0 ${key.is_active ? "bg-emerald-400" : "bg-slate-600"}`} />

                                {/* Key string */}
                                <div className="flex-1 min-w-0">
                                    <p className="font-mono text-sm text-slate-300 truncate">{key.key}</p>
                                    <p className="text-[11px] text-slate-600 mt-0.5">
                                        Created {new Date(key.created_at).toLocaleString()} ·{" "}
                                        {key.request_count} requests · {key.rate_limit} rpm
                                    </p>
                                </div>

                                {/* Status badge */}
                                <span className={`badge shrink-0 ${key.is_active ? "badge-green" : "badge-red"}`}>
                                    {key.is_active ? "Active" : "Disabled"}
                                </span>

                                {/* Actions */}
                                <div className="flex items-center gap-1 shrink-0">
                                    <button
                                        title="Copy key"
                                        onClick={() => handleCopy(key)}
                                        className="p-2 rounded-lg text-slate-500 hover:bg-slate-800 hover:text-slate-200 transition-colors"
                                    >
                                        {copiedId === key.id ? <Check className="h-4 w-4 text-emerald-400" /> : <Copy className="h-4 w-4" />}
                                    </button>
                                    <button
                                        title={key.is_active ? "Disable" : "Enable"}
                                        onClick={() => handleToggle(key)}
                                        className="p-2 rounded-lg text-slate-500 hover:bg-slate-800 hover:text-slate-200 transition-colors"
                                    >
                                        {key.is_active
                                            ? <ToggleRight className="h-4 w-4 text-emerald-400" />
                                            : <ToggleLeft className="h-4 w-4" />}
                                    </button>
                                    <button
                                        title="Delete key"
                                        onClick={() => handleDelete(key)}
                                        className="p-2 rounded-lg text-slate-500 hover:bg-red-950 hover:text-red-400 transition-colors"
                                    >
                                        <Trash2 className="h-4 w-4" />
                                    </button>
                                </div>
                            </div>
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
}
