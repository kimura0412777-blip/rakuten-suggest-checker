import streamlit as st
import requests
import random
import time
import pandas as pd
from io import BytesIO, StringIO

# ページ設定
st.set_page_config(
    page_title="楽天サジェストチェッカー | SUNLINE",
    page_icon="☀️",
    layout="centered"
)

# カスタムCSS
st.markdown("""
<style>
    /* ヘッダー */
    .sunline-header {
        background: linear-gradient(135deg, #FF6B00 0%, #FFA500 100%);
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 1.5rem;
        text-align: center;
    }
    .sunline-logo {
        color: white;
        font-size: 2rem;
        font-weight: bold;
        margin: 0;
    }
    .sunline-subtitle {
        color: rgba(255,255,255,0.9);
        font-size: 0.9rem;
        margin-top: 0.3rem;
    }
    
    /* ツールタイトル */
    .tool-title {
        text-align: center;
        padding: 1rem 0;
    }
    
    /* フッター */
    .sunline-footer {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        margin-top: 2rem;
        text-align: center;
        border-top: 3px solid #FF6B00;
    }
    .footer-company {
        font-weight: bold;
        color: #333;
        margin-bottom: 0.5rem;
    }
    .footer-info {
        color: #666;
        font-size: 0.85rem;
        line-height: 1.6;
    }
    .footer-link {
        color: #FF6B00;
        text-decoration: none;
    }
</style>
""", unsafe_allow_html=True)

# ヘッダー
st.markdown("""
<div class="sunline-header">
    <p class="sunline-logo">☀️ SUNLINE</p>
    <p class="sunline-subtitle">楽天市場専門 ECコンサルティング</p>
</div>
""", unsafe_allow_html=True)

# ツールタイトル
st.markdown("""
<div class="tool-title">
    <h2>🔍 楽天サジェストチェッカー</h2>
    <p>キーワードが楽天サジェストに表示されるかチェックします</p>
</div>
""", unsafe_allow_html=True)

# API URL
API_URL = "https://rdc-api-catalog-gateway-api.rakuten.co.jp/SUI/autocomplete/search_pc"


def get_parent_keyword(keyword: str) -> str:
    """親キーワードを取得（最後の2文字を除く）"""
    keyword = keyword.strip()
    if len(keyword) <= 2:
        return keyword
    return keyword[:-2]


def fetch_suggestions(query: str) -> list:
    """楽天サジェストAPIからサジェストワードを取得"""
    try:
        params = {
            'q': query,
            'rid': str(random.randint(100000000, 999999999))
        }
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json',
        }
        response = requests.get(API_URL, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        suggestions = []
        if isinstance(data, dict) and 'suggestions' in data:
            for item in data['suggestions']:
                if isinstance(item, dict) and 'name' in item:
                    suggestions.append(item['name'])
        
        return suggestions
    except Exception as e:
        st.error(f"APIエラー: {e}")
        return []


def check_keyword_in_suggestions(keyword: str, suggestions: list) -> bool:
    """キーワードがサジェストリストに含まれているか確認（完全一致）"""
    keyword = keyword.strip()
    for suggest in suggestions:
        if suggest.strip() == keyword:
            return True
    return False


def read_file_content(uploaded_file) -> list:
    """アップロードされたファイルからキーワードを読み込む"""
    keywords = []
    file_name = uploaded_file.name.lower()
    
    # エンコーディングを試行
    encodings = ['utf-8', 'utf-8-sig', 'cp932', 'shift_jis']
    content = None
    
    for encoding in encodings:
        try:
            uploaded_file.seek(0)
            content = uploaded_file.getvalue().decode(encoding)
            break
        except:
            continue
    
    if content is None:
        return []
    
    if file_name.endswith('.csv'):
        # CSVファイルの場合、1列目を取得
        lines = content.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        for line in lines:
            if line.strip():
                # カンマで分割して1列目を取得
                parts = line.split(',')
                keyword = parts[0].strip().strip('"').strip("'")
                if keyword:
                    keywords.append(keyword)
    else:
        # テキストファイルの場合、1行1キーワード
        lines = content.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        for line in lines:
            if line.strip():
                keywords.append(line.strip())
    
    return keywords


# 入力方法の選択
st.subheader("① キーワードを入力")
input_method = st.radio("入力方法を選択", ["テキスト入力", "ファイルアップロード"], horizontal=True)

keywords = []

if input_method == "テキスト入力":
    text_input = st.text_area(
        "キーワードを入力（1行1キーワード）",
        height=200,
        placeholder="HIX ミノキシジル\nHIX ミノキシジル5\n金 ネックレス"
    )
    if text_input:
        keywords = [line.strip() for line in text_input.split('\n') if line.strip()]

else:
    uploaded_file = st.file_uploader(
        "ファイルをアップロード（txt または csv）", 
        type=['txt', 'csv']
    )
    if uploaded_file:
        keywords = read_file_content(uploaded_file)
        if keywords:
            st.success(f"✅ 読み込み成功（{len(keywords)}件）")
        else:
            st.error("ファイルを読み込めませんでした")

# リクエスト間隔
st.subheader("② 設定")
interval = st.slider("リクエスト間隔（秒）", 1.0, 5.0, 2.0, 0.5)

# チェック実行
st.subheader("③ チェック実行")
if st.button("🚀 チェック開始", type="primary", disabled=len(keywords) == 0, use_container_width=True):
    if keywords:
        results = []
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for i, keyword in enumerate(keywords):
            status_text.text(f"処理中: {i+1}/{len(keywords)} - {keyword}")
            progress_bar.progress((i + 1) / len(keywords))
            
            parent = get_parent_keyword(keyword)
            suggestions = fetch_suggestions(parent)
            is_suggest = check_keyword_in_suggestions(keyword, suggestions)
            
            results.append({
                'キーワード': keyword,
                '親キーワード': parent,
                '判定': '○' if is_suggest else '×',
                '結果': 'OK' if is_suggest else 'NG',
                'サジェスト数': len(suggestions)
            })
            
            if i < len(keywords) - 1:
                time.sleep(interval)
        
        status_text.text("✅ 完了！")
        
        # 結果をDataFrameに
        df = pd.DataFrame(results)
        
        # 集計
        ok_count = len(df[df['結果'] == 'OK'])
        ng_count = len(df[df['結果'] == 'NG'])
        
        st.subheader("④ 結果")
        col1, col2, col3 = st.columns(3)
        col1.metric("総数", len(df))
        col2.metric("OK ✓", ok_count)
        col3.metric("NG ✗", ng_count)
        
        # 結果表示
        st.dataframe(
            df[['キーワード', '判定', '親キーワード', 'サジェスト数']],
            use_container_width=True,
            hide_index=True
        )
        
        # CSVダウンロード
        csv_data = df[['キーワード', '結果']].copy()
        csv_data['B列'] = csv_data['結果'].apply(lambda x: 'OK' if x == 'OK' else '')
        csv_data['C列'] = csv_data['結果'].apply(lambda x: 'NG' if x == 'NG' else '')
        csv_output = csv_data[['キーワード', 'B列', 'C列']]
        csv_output.columns = ['調査キーワード', '抽出結果', '抽出結果']
        
        csv_bytes = csv_output.to_csv(index=False, encoding='utf-8-sig').encode('utf-8-sig')
        
        st.download_button(
            label="📥 結果をCSVダウンロード",
            data=csv_bytes,
            file_name="サジェスト結果.csv",
            mime="text/csv",
            use_container_width=True
        )

# 注意事項
st.divider()
st.caption("※ 大文字小文字・全角半角スペースは区別されます")
st.caption("※ txt / csv ファイル対応（csvは1列目を読み込み）")

# フッター
st.markdown("""
<div class="sunline-footer">
    <p class="footer-company">SUNLINE株式会社</p>
    <p class="footer-info">
        〒102-0073 東京都千代田区九段北1-8-2-2F<br>
        TEL: 03-6555-5467<br>
        <a href="https://sun-line.info" target="_blank" class="footer-link">https://sun-line.info</a>
    </p>
</div>
""", unsafe_allow_html=True)
