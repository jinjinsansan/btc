# BTC価格予想Webアプリ 実装＆デプロイガイド for Claude Code

## 1. はじめに

このガイドは、これまでに作成した仕様書に基づき、BTC価格予想WebアプリケーションをClaude Code（または同様のAIコーディングアシスタント）を活用して効率的に実装・デプロイするための手順を詳述します。

## 2. 開発環境セットアップ

まず、ローカル開発環境を準備します。

1.  **Node.jsのインストール**: v18以降を推奨します。
2.  **Pythonのインストール**: v3.9以降を推奨します。
3.  **Vercel CLIのインストール**: `npm install -g vercel`
4.  **Supabase CLIのインストール**: `npm install -g supabase`

## 3. プロジェクト初期設定

### 3.1. Supabaseプロジェクトのセットアップ

1.  [Supabase公式サイト](https://supabase.com/)にアクセスし、新規プロジェクトを作成します。
2.  **SQL Editor**に移動し、`app_architecture_spec.md`の「4. データベース設計」セクションにあるSQLを実行して、`profiles`テーブルと`predictions`テーブルを作成します。
3.  **Authentication > Providers**で`Email`が有効になっていることを確認します。
4.  **Settings > API**から、`Project URL`と`anon public`キーを控えておきます。これらは後ほどNext.jsアプリの環境変数として設定します。

### 3.2. Next.js (フロントエンド+バックエンド) プロジェクトの作成

```bash
# Next.jsプロジェクトを作成
npx create-next-app@latest btc-prediction-app --typescript --tailwind --eslint

cd btc-prediction-app

# Supabaseクライアントをインストール
npm install @supabase/supabase-js
```

プロジェクトのルートに`.env.local`ファイルを作成し、SupabaseのAPI情報を設定します。

```.env.local
NEXT_PUBLIC_SUPABASE_URL=YOUR_SUPABASE_PROJECT_URL
NEXT_PUBLIC_SUPABASE_ANON_KEY=YOUR_SUPABASE_ANON_KEY

# AI予想エンジンのAPIエンドポイント（後で設定）
PREDICTION_ENGINE_API_URL=http://localhost:8000
PREDICTION_ENGINE_API_KEY=your_secret_key
```

### 3.3. AI予想エンジン (Python/FastAPI) プロジェクトの作成

```bash
# プロジェクトディレクトリを作成
mkdir prediction-engine
cd prediction-engine

# 仮想環境を作成して有効化
python -m venv venv
source venv/bin/activate

# 必要なライブラリをインストール
pip install fastapi uvicorn python-dotenv requests openai pandas numpy scikit-learn tensorflow
```

プロジェクトのルートに`.env`ファイルを作成します。

```.env
BINGX_API_KEY=YOUR_BINGX_API_KEY
BINGX_API_SECRET=YOUR_BINGX_API_SECRET
OPENAI_API_KEY=YOUR_OPENAI_API_KEY
API_KEY_FOR_NEXTJS=your_secret_key # Next.jsからのアクセス認証用
```

## 4. 実装ステップ (Claude Codeへの指示例)

### 4.1. AI予想エンジンの実装 (Python/FastAPI)

**指示1: `main.py`の雛形を作成**

> `prediction-engine`ディレクトリに、FastAPIを使った`main.py`を作成してください。`/predict`というPOSTエンドポイントを定義し、リクエストの`X-API-KEY`ヘッダーを検証する簡単なセキュリティ機構を実装してください。

**指示2: BingX API連携**

> `bingx_client.py`を作成し、BingX APIからBTC/USDTの最新のOHLCVデータを取得する関数を実装してください。1分足、5分足、15分足のデータを取得できるようにしてください。

**指示3: テクニカル指標の計算**

> `technical_analyzer.py`を作成し、pandas-taなどのライブラリを使って、RSI, MACD, ボリンジャーバンドを計算する関数を実装してください。

**指示4: 3つの予測モデルの実装**

> `prediction_engine_spec.md`の仕様に基づき、以下の3つのモデルを`models.py`に実装してください。
> 1.  `TIRB_Model`: テクニカル指標のルールベースモデル。
> 2.  `LLMA_Model`: OpenAI GPT-4oを呼び出すモデル。
> 3.  `CL_Model`: CNN-LSTMモデルの推論部分（事前学習済みモデルをロードする形式で）。

**指示5: アンサンブル学習とAPIエンドポイントの完成**

> `main.py`の`/predict`エンドポイントを完成させてください。3つのモデルを呼び出し、アンサンブル学習（加重投票）ロジックを実装して最終的な予測を返すようにしてください。

### 4.2. Next.jsアプリケーションの実装

**指示1: Supabaseクライアントのセットアップ**

> `lib/supabaseClient.js`を作成し、Supabaseのクライアントインスタンスを初期化してエクスポートしてください。

**指示2: 認証UIの作成**

> `app/auth`ディレクトリに、ログイン、新規登録、パスワードリセットのUIコンポーネントをTailwind CSSを使って作成してください。Supabase Authの`signInWithPassword`, `signUp`, `resetPasswordForEmail`関数を使用してください。

**指示3: 予測ボタンと結果表示UIの作成**

> ダッシュボードページ (`app/dashboard/page.tsx`) に、「10分後の価格を予想する」ボタンを配置してください。ボタンクリックでローディング状態になり、結果（矢印）が表示されるUIを実装してください。

**指示4: バックエンドAPIルートの作成 (`/api/predict`)**

> `app/api/predict/route.ts`を作成してください。このエンドポイントは、まずSupabaseのセッションからユーザーを認証します。次に、AI予想エンジンの`/predict`エンドポイントをフェッチします。最後に、得られた結果をSupabaseの`predictions`テーブルに保存し、フロントエンドに返します。

**指示5: 予測履歴と勝率の表示**

> ダッシュボードページで、`/api/predictions`から過去の予測データを取得し、テーブル形式で表示してください。また、取得したデータから勝率を計算し、表示するコンポーネントも作成してください。

## 5. デプロイ手順

### 5.1. AI予想エンジンのデプロイ (Render)

1.  GitHubに`prediction-engine`リポジトリを作成し、コードをプッシュします。
2.  Renderにログインし、「New Web Service」を作成します。
3.  GitHubリポジトリを接続します。
4.  **Environment**: `Python 3`
5.  **Build Command**: `pip install -r requirements.txt`
6.  **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
7.  **Environment Variables**に、`.env`ファイルの内容（`BINGX_API_KEY`など）を設定します。
8.  デプロイが完了したら、払い出されたURLを控えておきます。

### 5.2. Next.jsアプリケーションのデプロイ (Vercel)

1.  GitHubに`btc-prediction-app`リポジトリを作成し、コードをプッシュします。
2.  Vercelにログインし、「Add New... > Project」からGitHubリポジトリをインポートします。
3.  **Framework Preset**が`Next.js`になっていることを確認します。
4.  **Environment Variables**に以下を設定します。
    -   `NEXT_PUBLIC_SUPABASE_URL`
    -   `NEXT_PUBLIC_SUPABASE_ANON_KEY`
    -   `PREDICTION_ENGINE_API_URL`: Renderで払い出されたURL
    -   `PREDICTION_ENGINE_API_KEY`: `.env`で設定したキー
5.  「Deploy」をクリックします。デプロイが完了すると、本番URLが提供されます。

## 6. 最終確認

-   デプロイされたWebアプリにアクセスし、新規登録とログインが正常に機能することを確認します。
-   「予想する」ボタンをクリックし、AI予想エンジンが正しく呼び出され、結果が表示されることを確認します。
-   Supabaseの`predictions`テーブルにデータが記録されていることを確認します。
