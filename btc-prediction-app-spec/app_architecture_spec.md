# BTC価格予想Webアプリ システム設計仕様書

## 1. 概要

本ドキュメントは、BTC価格予想Webアプリケーションの全体的なシステムアーキテクチャ、使用技術、機能要件、およびデータベース設計を定義する。

## 2. システムアーキテクチャ

本システムは、フロントエンド、バックエンド、データベース、そしてAI予想エンジンを分離した、モダンでスケーラブルなアーキテクチャを採用する。ホスティングにはVercelとSupabaseを主軸に利用する。

### 2.1. アーキテクチャ図

```mermaid
graph TD
    subgraph User Device
        A[Browser]
    end

    subgraph Vercel
        B[Next.js Frontend]
        C[Next.js API Routes]
    end

    subgraph Supabase
        D[PostgreSQL Database]
        E[Authentication]
    end

    subgraph Prediction Engine Services
        F[AI Prediction Engine API]
        G[BingX API]
        H[OpenAI API]
    end

    A -- HTTPS --> B
    B -- API Calls --> C
    C -- DB & Auth --> D
    C -- DB & Auth --> E
    C -- Prediction Request --> F
    F -- Market Data --> G
    F -- Analysis --> H
```

### 2.2. コンポーネントと使用技術

| コンポーネント | 技術スタック | ホスティング | 役割 |
| :--- | :--- | :--- | :--- |
| **フロントエンド** | Next.js (React), TypeScript, Tailwind CSS | Vercel | UIの表示、ユーザーインタラクションの処理 |
| **バックエンドAPI** | Next.js API Routes (Serverless Functions) | Vercel | ユーザー認証、DB操作、予想エンジンへのリクエスト仲介 |
| **データベース** | Supabase (PostgreSQL) | Supabase | ユーザー情報、予想履歴、支払い情報などの永続化 |
| **認証** | Supabase Auth | Supabase | ユーザー登録、ログイン、セッション管理 |
| **AI予想エンジン** | Python, FastAPI, TensorFlow/PyTorch | **Render (推奨)** | リアルタイムでの市場データ分析と価格方向の予測 |

**注記:** AI予想エンジン、特に計算負荷の高いCNN-LSTMモデルの安定稼働のため、常時起動可能な**Render**のWebサービスを利用することを強く推奨する。Vercelのサーバーレス関数では、実行時間制限によりタイムアウトするリスクがある。

## 3. 機能仕様

### 3.1. ユーザー向け機能

-   **ユーザー認証**
    -   メールアドレスとパスワードによる新規登録・ログイン機能。
    -   パスワードリセット機能。
-   **価格予測表示 (メイン機能)**
    -   ユーザーが「10分後の価格を予想する」ボタンをクリックすると、サーバーサイドでAI予想エンジンが稼働。
    -   ローディングアニメーションの後、予測結果として「上向きの緑矢印（上昇）」または「下向きの赤矢印（下降）」を表示する。
    -   予測が実行された時刻、対象価格、予測方向、そして10分後の実際の結果をダッシュボードに記録する。
-   **ダッシュボード**
    -   過去の全予測履歴を一覧で表示する。
    -   トータルの勝率（的中数 / 全予測数）を円グラフなどで視覚的に表示する。
-   **アカウント管理**
    -   登録メールアドレスやパスワードの変更機能。
-   **サブスクリプション (将来的な拡張)**
    -   Stripeと連携し、有料プランへのアップグレード機能。
    -   無料ユーザーは1日3回まで、有料ユーザーは無制限に予測可能、などの制限を設ける。

### 3.2. 管理者向け機能

-   ユーザー管理ダッシュボード（Supabaseの管理画面を利用）。
-   システムの稼働状況、APIエラーレートなどの監視。

## 4. データベース設計 (Supabase/PostgreSQL)

### `users` (Supabase Authが自動管理)

-   `id` (uuid, 主キー)
-   `email` (varchar)
-   その他、Supabaseが管理するメタデータ。

### `profiles`

-   `id` (uuid, 主キー, `users.id`への外部キー)
-   `updated_at` (timestamp with time zone)
-   `username` (text)
-   `subscription_plan` (text, default: 'free')
-   `stripe_customer_id` (text, nullable)

### `predictions`

-   `id` (bigint, 主キー, auto-increment)
-   `user_id` (uuid, `users.id`への外部キー)
-   `created_at` (timestamp with time zone, default: now())
-   `predicted_direction` (text, 'UP' or 'DOWN')
-   `start_price` (numeric)
-   `end_price` (numeric, nullable)
-   `start_time` (timestamp with time zone)
-   `end_time` (timestamp with time zone)
-   `actual_direction` (text, nullable)
-   `is_correct` (boolean, nullable)

## 5. APIエンドポイント設計 (Next.js API Routes)

-   `POST /api/predict`
    -   **役割**: ユーザーからの予測リクエストを受け付け、AI予想エンジンに問い合わせる。
    -   **認証**: 要
    -   **処理**: ユーザーのプランと予測回数制限をチェック後、AI予想エンジンAPIを呼び出し、結果を`predictions`テーブルに保存して返す。
-   `GET /api/predictions`
    -   **役割**: ログインユーザーの過去の予測履歴と勝率を返す。
    -   **認証**: 要
-   `POST /api/webhooks/stripe`
    -   **役割**: StripeからのWebhookを受け取り、サブスクリプションのステータスを`profiles`テーブルに反映する。
    -   **認証**: なし (Stripeのシグネチャ検証)

## 6. 画面フロー

1.  **LP/ログインページ**: サービス紹介とログイン/新規登録フォーム。
2.  **ダッシュボードページ**: ログイン後のメインページ。
    -   中央に「10分後の価格を予想する」ボタンを配置。
    -   ボタンの下に、過去の予測履歴と勝率のサマリーを表示。
3.  **アカウントページ**: 登録情報の変更ページ。
4.  **料金ページ**: 各サブスクリプションプランの説明と、Stripeへの決済導線。
