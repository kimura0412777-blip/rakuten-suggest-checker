# 楽天サジェストチェッカー（Web版）

## デプロイ手順

### ステップ1：GitHubにアップロード

1. https://github.com にアクセス（アカウントがなければ作成）
2. 右上の「+」→「New repository」
3. Repository name: `rakuten-suggest-checker`
4. 「Create repository」をクリック
5. 「uploading an existing file」をクリック
6. `app.py` と `requirements.txt` をドラッグ＆ドロップ
7. 「Commit changes」をクリック

### ステップ2：Streamlit Cloudに接続

1. https://share.streamlit.io にアクセス
2. 「Sign in with GitHub」でログイン
3. 「New app」をクリック
4. 以下を設定：
   - Repository: `rakuten-suggest-checker`
   - Branch: `main`
   - Main file path: `app.py`
5. 「Deploy!」をクリック

### ステップ3：完了

数分後にURLが発行されます（例：`https://xxx.streamlit.app`）

このURLを共有すれば、誰でもブラウザから使えます！
