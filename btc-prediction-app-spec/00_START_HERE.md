# 🚀 BTC価格予想Webアプリ - Claude Code開発ガイド

**このZIPファイルをClaude Codeにアップロードして開発を開始してください。**

---

## 📁 ファイル構成

```
btc-prediction-app-spec/
├── 00_START_HERE.md                           ← このファイル
├── BTC_PREDICTION_APP_COMPLETE_SPECIFICATION.md  ← メイン仕様書（最初に読む）
├── prediction_engine_spec.md                  ← AI予想エンジン詳細設計
├── app_architecture_spec.md                   ← Webアプリ全体設計
├── implementation_guide.md                    ← 実装ガイド
└── btc_research_findings.md                   ← 技術調査レポート
```

---

## 🎯 Claude Codeへの指示

### ステップ1: このZIPファイルをClaude Codeにアップロード

Claude Codeのファイルアップロード機能を使用して、このZIPファイルをアップロードしてください。

### ステップ2: Claude Codeに以下のプロンプトを入力

```
このZIPファイルに含まれるBTC価格予想Webアプリケーションの仕様書に基づいて、
開発を開始してください。

【重要な指示】

1. まず「BTC_PREDICTION_APP_COMPLETE_SPECIFICATION.md」を読んで全体像を理解してください。

2. 開発の優先順位は以下の通りです：
   - フェーズ1: AI予想エンジン（Python/FastAPI）
   - フェーズ2: Next.jsアプリケーション
   - フェーズ3: ローカルテスト
   - フェーズ4: デプロイ設定

3. 各フェーズで以下のファイルを作成してください：

【フェーズ1: AI予想エンジン】
- prediction-engine/main.py
- prediction-engine/bingx_client.py
- prediction-engine/technical_analyzer.py
- prediction-engine/models.py
- prediction-engine/ensemble.py
- prediction-engine/requirements.txt
- prediction-engine/.env.example

【フェーズ2: Next.jsアプリケーション】
- btc-prediction-app/lib/supabaseClient.ts
- btc-prediction-app/app/auth/page.tsx
- btc-prediction-app/app/dashboard/page.tsx
- btc-prediction-app/app/api/predict/route.ts
- btc-prediction-app/app/api/predictions/route.ts
- btc-prediction-app/.env.local.example

4. 使用する認証情報：
   - BingxのAPIキー: [ユーザーが入力]
   - BingxのAPIシークレット: [ユーザーが入力]
   - OpenAI APIキー: [ユーザーが入力]

5. ホスティングプラットフォーム：
   - フロントエンド: Vercel
   - バックエンド: Render
   - データベース: Supabase

6. 目標勝率: 60%以上（バックテスト: 65～75%）

7. 各ファイルの実装が完了したら、その旨を報告してください。

開発を開始してください！
```

---

## 📋 各仕様書の説明

| ファイル | 内容 | 用途 |
| :--- | :--- | :--- |
| **BTC_PREDICTION_APP_COMPLETE_SPECIFICATION.md** | 全体的なシステム設計、アーキテクチャ、機能仕様 | 全体像の理解、開発方針の確認 |
| **prediction_engine_spec.md** | AI予想エンジンの詳細設計、3つのモデル仕様 | AI予想エンジンの実装 |
| **app_architecture_spec.md** | Webアプリケーションのアーキテクチャ、DB設計、API仕様 | フロントエンド・バックエンド実装 |
| **implementation_guide.md** | Claude Codeへの具体的な指示、デプロイ手順 | 実装時の参考 |
| **btc_research_findings.md** | テクニカル指標の有効性、機械学習モデルの精度 | 技術的背景の理解 |

---

## 🔑 重要なポイント

1. **段階的な実装**: 各フェーズを順番に完了してから、次のフェーズに進んでください。
2. **エラーハンドリング**: エラーが発生した場合は、Claude Codeにエラーメッセージを共有して修正を依頼してください。
3. **テスト**: 各フェーズの完了後、ローカルでテストしてから次に進んでください。
4. **環境変数**: 認証情報は`.env`ファイルに安全に保管してください。

---

## 🚀 開発開始

1. このZIPファイルをClaude Codeにアップロード
2. 上記のプロンプトをClaude Codeに入力
3. Claude Codeの指示に従って開発を進める

**頑張ってください！** 🎉
