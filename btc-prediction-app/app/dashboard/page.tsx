"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";

import { createSupabaseBrowserClient } from "@/lib/supabaseClient";

interface PredictionPayload {
  prediction: string;
  confidence: number;
  snapshot: { current_price?: number };
  breakdown: { model: string; confidence: number; prediction: string }[];
  generated_at: string;
}

interface PredictionHistoryResponse {
  predictions: PredictionHistoryRecord[];
  total_predictions: number;
  correct_predictions: number;
  win_rate: number;
}

interface PredictionHistoryRecord {
  id: number;
  predicted_direction: string | null;
  created_at: string | null;
  start_price: number | null;
  is_correct: boolean | null;
}

export default function DashboardPage() {
  const router = useRouter();
  const supabase = useMemo(() => createSupabaseBrowserClient(), []);
  const [userEmail, setUserEmail] = useState<string | null>(null);
  const [history, setHistory] = useState<PredictionHistoryRecord[]>([]);
  const [latest, setLatest] = useState<PredictionPayload | null>(null);
  const [winRate, setWinRate] = useState(0);
  const [loadingPrediction, setLoadingPrediction] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    supabase.auth.getUser().then(({ data }) => {
      if (!data.user) {
        router.push("/auth");
        return;
      }
      setUserEmail(data.user.email ?? null);
    });
  }, [router, supabase]);

  const loadHistory = useCallback(async () => {
    try {
      const response = await fetch("/api/predictions", { cache: "no-store" });
      if (response.status === 401) {
        router.push("/auth");
        return;
      }
      if (!response.ok) {
        throw new Error("Failed to load history");
      }
      const payload: PredictionHistoryResponse = await response.json();
      setHistory(payload.predictions);
      setWinRate(payload.win_rate);
    } catch (err) {
      setError((err as Error).message);
    }
  }, [router]);

  useEffect(() => {
    loadHistory();
  }, [loadHistory]);

  const handlePredict = async () => {
    setLoadingPrediction(true);
    setError(null);
    try {
      const response = await fetch("/api/predict", { method: "POST" });
      if (response.status === 401) {
        router.push("/auth");
        return;
      }
      if (!response.ok) {
        throw new Error("Prediction failed");
      }
      const payload: PredictionPayload = await response.json();
      setLatest(payload);
      await loadHistory();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoadingPrediction(false);
    }
  };

  const arrow = latest?.prediction === "UP" ? "▲" : "▼";
  const arrowColor = latest?.prediction === "UP" ? "text-bull" : "text-bear";

  return (
    <main className="mx-auto flex min-h-screen max-w-5xl flex-col gap-8 px-4 py-10">
      <header className="flex flex-col gap-2">
        <p className="text-sm text-slate-400">ログイン中: {userEmail ?? "-"}</p>
        <h1 className="text-3xl font-semibold">BTC 予想ダッシュボード</h1>
        <p className="text-slate-400">AIアンサンブルモデルで10分後の方向を推定します。</p>
      </header>

      <section className="grid gap-6 md:grid-cols-2">
        <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6">
          <h2 className="text-lg font-semibold">リアルタイム予想</h2>
          <p className="mt-2 text-sm text-slate-400">勝率目標 65% / Render FastAPI backend</p>
          <button
            className="mt-6 w-full rounded-xl bg-bull py-3 text-lg font-bold text-white transition hover:bg-emerald-500 disabled:opacity-50"
            onClick={handlePredict}
            disabled={loadingPrediction}
          >
            {loadingPrediction ? "分析中..." : "最新の予想を取得"}
          </button>
          {latest && (
            <div className="mt-6 flex items-center justify-between text-5xl font-bold">
              <span className={arrowColor}>{arrow}</span>
              <div className="text-right">
                <p className="text-sm text-slate-400">確信度</p>
                <p>{(latest.confidence * 100).toFixed(1)}%</p>
              </div>
            </div>
          )}
          {latest && (
            <ul className="mt-4 space-y-2 text-sm text-slate-300">
              {latest.breakdown.map((item) => (
                <li key={item.model} className="flex justify-between border-b border-slate-800 pb-2">
                  <span>{item.model}</span>
                  <span>
                    {item.prediction} · {(item.confidence * 100).toFixed(0)}%
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6">
          <h2 className="text-lg font-semibold">勝率概要</h2>
          <div className="mt-6 flex items-center gap-6">
            <div className="flex-1 rounded-xl border border-slate-800 bg-slate-950/60 p-4 text-center">
              <p className="text-sm text-slate-400">勝率</p>
              <p className="text-4xl font-bold text-bull">{(winRate * 100).toFixed(1)}%</p>
            </div>
            <div className="flex-1 space-y-2 text-sm text-slate-300">
              <p>総トレード: {history.length}</p>
              <p>直近の方向: {history[0]?.predicted_direction ?? "-"}</p>
            </div>
          </div>
        </div>
      </section>

      <section className="rounded-2xl border border-slate-800 bg-slate-900/50 p-6">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold">予測履歴</h2>
          <button className="text-sm text-slate-300" onClick={loadHistory} type="button">
            再読込
          </button>
        </div>
        <div className="mt-4 overflow-auto text-sm">
          <table className="w-full text-left">
            <thead className="text-slate-400">
              <tr>
                <th className="py-2">日時</th>
                <th>方向</th>
                <th>始値</th>
                <th>結果</th>
              </tr>
            </thead>
            <tbody>
              {history.map((row) => (
                <tr key={row.id} className="border-t border-slate-800 text-slate-200">
                  <td className="py-2">{row.created_at ? new Date(row.created_at).toLocaleString() : "-"}</td>
                  <td className={row.predicted_direction === "UP" ? "text-bull" : "text-bear"}>{row.predicted_direction ?? "-"}</td>
                  <td>{row.start_price?.toFixed(2) ?? "-"}</td>
                  <td>{row.is_correct === null ? "-" : row.is_correct ? "◯" : "×"}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {history.length === 0 && <p className="py-8 text-center text-slate-500">まだデータがありません</p>}
        </div>
        {error && <p className="mt-4 text-sm text-bear">{error}</p>}
      </section>
    </main>
  );
}
