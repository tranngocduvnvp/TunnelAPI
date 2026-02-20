"use client";
import { useMemo } from "react";
import { useStats, useLogs } from "@/hooks/useStats";
import { Activity, Coins, DollarSign, Zap, RefreshCw } from "lucide-react";
import {
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid,
} from "recharts";

function StatCard({
  label, value, sub, icon: Icon, color,
}: {
  label: string; value: string | number; sub?: string; icon: React.ElementType; color: string;
}) {
  return (
    <div className="stat-gradient card-hover rounded-xl border border-slate-800 p-5">
      <div className="flex items-start justify-between">
        <div className={`rounded-lg p-2 ${color}`}>
          <Icon className="h-4 w-4 text-white" />
        </div>
      </div>
      <p className="mt-4 text-2xl font-bold text-slate-100">{value}</p>
      <p className="text-sm text-slate-400">{label}</p>
      {sub && <p className="mt-1 text-xs text-slate-500">{sub}</p>}
    </div>
  );
}

const CustomTooltip = ({ active, payload, label }: { active?: boolean; payload?: { value: number; dataKey: string }[]; label?: string }) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="rounded-lg border border-slate-700 bg-slate-900 p-3 text-xs shadow-xl">
      <p className="mb-1 font-semibold text-slate-300">{label}</p>
      {payload.map((p) => (
        <p key={p.dataKey} className="text-slate-400">
          {p.dataKey === "cost" ? `$${p.value.toFixed(5)}` : p.value.toLocaleString()} {p.dataKey}
        </p>
      ))}
    </div>
  );
};

export default function DashboardPage() {
  const { stats, loading: statsLoading, refresh: refreshStats } = useStats(15000);
  const { data: logs, loading: logsLoading } = useLogs(1, 5);

  // Build mini chart from recent logs
  const chartData = useMemo(() => {
    if (!logs?.items) return [];
    return [...logs.items].reverse().map((log, i) => ({
      name: `#${log.id}`,
      tokens: log.total_tokens,
      cost: log.cost,
    }));
  }, [logs]);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-100">Dashboard</h1>
          <p className="text-sm text-slate-500 mt-0.5">Live usage overview</p>
        </div>
        <button
          onClick={refreshStats}
          className="flex items-center gap-2 px-3 py-2 rounded-lg border border-slate-700 text-slate-400 hover:bg-slate-800 hover:text-slate-100 transition-colors text-sm"
        >
          <RefreshCw className="h-3.5 w-3.5" />
          Refresh
        </button>
      </div>

      {/* Stat Cards */}
      {statsLoading ? (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {[...Array(4)].map((_, i) => (
            <div key={i} className="h-28 rounded-xl border border-slate-800 bg-slate-900 animate-pulse" />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard label="Total Requests" value={stats?.total_requests ?? 0}
            sub={`Today: ${stats?.today_requests ?? 0}`} icon={Activity} color="bg-violet-600" />
          <StatCard label="Total Tokens" value={(stats?.total_tokens ?? 0).toLocaleString()}
            sub={`Today: ${(stats?.today_tokens ?? 0).toLocaleString()}`} icon={Zap} color="bg-blue-600" />
          <StatCard label="Total Cost" value={`$${(stats?.total_cost ?? 0).toFixed(4)}`}
            sub={`Today: $${(stats?.today_cost ?? 0).toFixed(5)}`} icon={DollarSign} color="bg-emerald-600" />
          <StatCard label="API Calls Today" value={stats?.today_requests ?? 0}
            sub="Last 24 hours" icon={Coins} color="bg-amber-600" />
        </div>
      )}

      {/* Chart + Recent Logs */}
      <div className="grid grid-cols-1 lg:grid-cols-7 gap-4">
        {/* Token Usage Chart */}
        <div className="lg:col-span-4 rounded-xl border border-slate-800 bg-slate-900 p-5">
          <h2 className="text-sm font-semibold text-slate-200 mb-4">Recent Token Usage</h2>
          {chartData.length === 0 ? (
            <div className="h-48 flex items-center justify-center text-slate-600 text-sm">
              No requests yet
            </div>
          ) : (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={chartData} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="name" tick={{ fill: "#64748b", fontSize: 11 }} />
                <YAxis tick={{ fill: "#64748b", fontSize: 11 }} />
                <Tooltip content={<CustomTooltip />} />
                <Bar dataKey="tokens" fill="#7c3aed" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>

        {/* Recent Requests */}
        <div className="lg:col-span-3 rounded-xl border border-slate-800 bg-slate-900 p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-semibold text-slate-200">Recent Requests</h2>
            <a href="/requests" className="text-xs text-violet-400 hover:text-violet-300 transition-colors">
              View all →
            </a>
          </div>
          {logsLoading ? (
            <div className="space-y-2">
              {[...Array(3)].map((_, i) => (
                <div key={i} className="h-10 rounded-lg bg-slate-800 animate-pulse" />
              ))}
            </div>
          ) : logs?.items.length === 0 ? (
            <p className="text-sm text-slate-600">No requests yet.</p>
          ) : (
            <div className="space-y-2">
              {logs?.items.map((log) => (
                <div key={log.id} className="flex items-center justify-between rounded-lg bg-slate-800/50 px-3 py-2">
                  <div>
                    <p className="text-xs font-medium text-slate-300">{log.model}</p>
                    <p className="text-[10px] text-slate-500">
                      {new Date(log.created_at).toLocaleTimeString()}
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="text-xs text-slate-300">{log.total_tokens.toLocaleString()} tokens</p>
                    <p className="text-[10px] text-slate-500">${log.cost.toFixed(5)}</p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
