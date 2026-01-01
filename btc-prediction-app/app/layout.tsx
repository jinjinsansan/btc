import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "BTC Prediction Dashboard",
  description: "BTC 10-minute direction forecasts powered by AI ensemble",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ja">
      <body className="min-h-screen bg-slate-950 text-white antialiased">{children}</body>
    </html>
  );
}
