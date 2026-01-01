"use client";

import { useMemo, useState } from "react";
import { useRouter } from "next/navigation";

import { createSupabaseBrowserClient } from "@/lib/supabaseClient";

export default function AuthPage() {
  const router = useRouter();
  const supabase = useMemo(() => createSupabaseBrowserClient(), []);
  const [mode, setMode] = useState<"login" | "signup">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [status, setStatus] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setStatus(null);
    setLoading(true);
    try {
      const credentials = { email, password };
      const response =
        mode === "login"
          ? await supabase.auth.signInWithPassword(credentials)
          : await supabase.auth.signUp({ ...credentials, options: { emailRedirectTo: `${window.location.origin}/dashboard` } });

      if (response.error) {
        setStatus(response.error.message);
        return;
      }

      setStatus(mode === "login" ? "ログインしました" : "確認メールを送信しました");
      if (mode === "login") {
        router.push("/dashboard");
      }
    } finally {
      setLoading(false);
    }
  };

  const handleMagicLink = async () => {
    setStatus(null);
    setLoading(true);
    try {
      const { error } = await supabase.auth.signInWithOtp({
        email,
        options: { emailRedirectTo: `${window.location.origin}/dashboard` },
      });
      if (error) {
        setStatus(error.message);
        return;
      }
      setStatus("マジックリンクを送信しました");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="flex min-h-screen items-center justify-center px-4">
      <div className="w-full max-w-md rounded-2xl border border-slate-800 bg-slate-900/60 p-8 shadow-2xl">
        <h1 className="text-2xl font-semibold text-white">BTC Prediction アカウント</h1>
        <p className="mt-2 text-sm text-slate-400">{mode === "login" ? "既存ユーザーはログイン" : "新規登録"}</p>

        <form className="mt-6 space-y-4" onSubmit={handleSubmit}>
          <div>
            <label className="text-sm text-slate-300">メールアドレス</label>
            <input
              className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-800 px-3 py-2 text-white focus:border-bull focus:outline-none"
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              required
            />
          </div>
          <div>
            <label className="text-sm text-slate-300">パスワード</label>
            <input
              className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-800 px-3 py-2 text-white focus:border-bull focus:outline-none"
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              minLength={6}
              required
            />
          </div>
          <button
            className="w-full rounded-lg bg-bull py-2 text-center font-semibold text-white transition hover:bg-emerald-500 disabled:opacity-50"
            type="submit"
            disabled={loading}
          >
            {loading ? "処理中..." : mode === "login" ? "ログイン" : "新規登録"}
          </button>
        </form>

        <button
          className="mt-4 w-full rounded-lg border border-slate-700 py-2 text-sm text-slate-200 transition hover:border-slate-500"
          disabled={loading || !email}
          onClick={handleMagicLink}
        >
          マジックリンクを送信
        </button>

        {status && <p className="mt-4 text-sm text-slate-200">{status}</p>}

        <p className="mt-6 text-center text-sm text-slate-400">
          {mode === "login" ? "アカウント未作成ですか？" : "すでにアカウントをお持ちですか？"}
          <button
            className="ml-2 text-bull"
            onClick={() => setMode(mode === "login" ? "signup" : "login")}
            type="button"
          >
            {mode === "login" ? "新規登録" : "ログイン"}
          </button>
        </p>
      </div>
    </main>
  );
}
