const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/v1";

async function fetchAPI<T>(path: string, init?: RequestInit): Promise<T> {
    const res = await fetch(`${API_BASE}${path}`, {
        headers: { "Content-Type": "application/json" },
        ...init,
    });
    if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }));
        throw new Error(err.detail || "API Error");
    }
    return res.json();
}

// --- Stats ---
export interface Stats {
    total_requests: number;
    total_tokens: number;
    total_cost: number;
    today_requests: number;
    today_tokens: number;
    today_cost: number;
}
export const getStats = () => fetchAPI<Stats>("/stats");

// --- Logs ---
export interface LogEntry {
    id: number;
    model: string;
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
    cost: number;
    created_at: string;
    api_key?: string;
}
export interface LogsResponse {
    items: LogEntry[];
    total: number;
    page: number;
    page_size: number;
}
export const getLogs = (page = 1, pageSize = 20, model?: string) => {
    const params = new URLSearchParams({ page: String(page), page_size: String(pageSize) });
    if (model) params.set("model", model);
    return fetchAPI<LogsResponse>(`/logs?${params}`);
};

// --- API Keys ---
export interface ApiKey {
    id: number;
    key: string;
    is_active: boolean;
    created_at: string;
    rate_limit: number;
    request_count: number;
}
export const getApiKeys = () => fetchAPI<ApiKey[]>("/keys");
export const createApiKey = () => fetchAPI<ApiKey>("/keys", { method: "POST" });
export const toggleApiKey = (id: number, is_active: boolean) =>
    fetchAPI<ApiKey>(`/keys/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ is_active }),
    });
export const deleteApiKey = (id: number) =>
    fetchAPI<{ detail: string }>(`/keys/${id}`, { method: "DELETE" });

// --- Session ---
export interface SessionStatus {
    logged_in: boolean;
    auth_file_exists: boolean;
    login_job_status: "idle" | "pending" | "success" | "failed";
}
export const getSessionStatus = () => fetchAPI<SessionStatus>("/session/status");
export const triggerLogin = () =>
    fetchAPI<{ message: string; status: string }>("/session/login", { method: "POST" });
export const clearSession = () =>
    fetchAPI<{ message: string; status: string }>("/session", { method: "DELETE" });
