import streamlit as st
import requests
import random
import time
import pandas as pd

# ページ設定
st.set_page_config(
    page_title="楽天サジェストチェッカー | SUNLINE",
    page_icon="✦",
    layout="centered"
)

# モダンCSS
st.markdown("""
<style>
    /* 全体 */
    .stApp {
        background: #fafafa;
    }
    
    /* ヘッダー */
    .header {
        background: #1a1a1a;
        padding: 2rem 1.5rem;
        border-radius: 0 0 20px 20px;
        margin: -1rem -1rem 2rem -1rem;
        text-align: center;
    }
    .logo {
        color: #fff;
        font-size: 1.4rem;
        font-weight: 600;
        letter-spacing: 0.3em;
        margin: 0;
    }
    .logo-accent {
        color: #f97316;
    }
    .tagline {
        color: #888;
        font-size: 0.75rem;
        margin-top: 0.5rem;
        letter-spacing: 0.1em;
    }
    
    /* ツール名 */
    .tool-name {
        text-align: center;
        font-size: 1.1rem;
        color: #333;
        font-weight: 500;
        margin-bottom: 2rem;
        padding: 1rem;
        background: white;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    }
    
    /* フッター */
    .footer {
        margin-top: 3rem;
        padding: 1.5rem;
        text-align: center;
        border-top: 1px solid #eee;
    }
    .footer-logo {
        font-size: 0.9rem;
        font-weight: 600;
        color: #1a1a1a;
        letter-spacing: 0.2em;
    }
    .footer-info {
        color: #999;
        font-size: 0.7rem;
        margin-top: 0.5rem;
        line-height: 1.8;
    }
    .footer-link {
        color: #f97316;
        text-decoration: none;
    }
    
    /* ボタンのカスタマイズ */
    .stButton > button {
        background: #1a1a1a;
        color: white;
        border: none;
        padding: 0.8rem 2rem;
        border-radius: 8px;
        font-weight: 500;
    }
    .stButton > button:hover {
        background: #333;
        color: white;
    }
    
    /* メトリクス */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 600;
    }
    
    /* 非表示 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ヘッダー
st.markdown("""
<div class="header">
    <p class="logo">SUN<span class="logo-accent">LINE</span></p>
    <p class="tagline">RAKUTEN EC CONSULTING</p>
</div>
""", unsafe_allow_html=True)

# ツール名
st.markdown("""
<div class="tool-name">
    楽天サジェストチェッカー
</div>
""", unsafe_allow_html=True)

# API URL
API_URL = "https://rdc-api-catalog-gateway-api.rakuten.co.jp/SUI/autocomplete/search_pc"


def get_parent_keyword(keyword: str) -> str:
    keyword = keyword.strip()
    if len(keyword) <= 2:
        return keyword
    return keyword[:-2]


def fetch_suggestions(query: str) -> list:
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
    keyword = keyword.strip()
    for suggest in suggestions:
        if suggest.strip() == keyword:
            return True
    return False


def read_file_content(uploaded_file) -> list:
    keywords = []
    file_name = uploaded_file.name.lower()
    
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
        lines = content.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        for line in lines:
            if line.strip():
                parts = line.split(',')
                keyword = parts[0].strip().strip('"').strip("'")
                if keyword:
                    keywords.append(keyword)
    else:
        lines = content.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        for line in lines:
            if line.strip():
                keywords.append(line.strip())
    
    return keywords


# 入力
input_method = st.radio("", ["テキスト入力", "ファイルアップロード"], horizontal=True, label_visibility="collapsed")

keywords = []

if input_method == "テキスト入力":
    text_input = st.text_area(
        "キーワード",
        height=180,
        placeholder="1行に1キーワード入力",
        label_visibility="collapsed"
    )
    if text_input:
        keywords = [line.strip() for line in text_input.split('\n') if line.strip()]
        st.caption(f"{len(keywords)} 件のキーワード")

else:
    uploaded_file = st.file_uploader(
        "ファイル", 
        type=['txt', 'csv'],
        label_visibility="collapsed"
    )
    if uploaded_file:
        keywords = read_file_content(uploaded_file)
        if keywords:
            st.success(f"{len(keywords)} 件読み込み完了")
        else:
            st.error("読み込みエラー")

# 間隔設定
with st.expander("詳細設定"):
    interval = st.slider("リクエスト間隔（秒）", 1.0, 5.0, 2.0, 0.5)

# 実行
st.write("")
if st.button("チェック開始", disabled=len(keywords) == 0, use_container_width=True):
    results = []
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for i, keyword in enumerate(keywords):
        status_text.caption(f"処理中: {i+1}/{len(keywords)}")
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
            time.sleep(interval if 'interval' in dir() else 2.0)
    
    status_text.empty()
    progress_bar.empty()
    
    # 結果
    df = pd.DataFrame(results)
    ok_count = len(df[df['結果'] == 'OK'])
    ng_count = len(df[df['結果'] == 'NG'])
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Total", len(df))
    col2.metric("OK", ok_count)
    col3.metric("NG", ng_count)
    
    st.dataframe(
        df[['キーワード', '判定', '親キーワード', 'サジェスト数']],
        use_container_width=True,
        hide_index=True
    )
    
    # CSV
    csv_data = df[['キーワード', '結果']].copy()
    csv_data['B列'] = csv_data['結果'].apply(lambda x: 'OK' if x == 'OK' else '')
    csv_data['C列'] = csv_data['結果'].apply(lambda x: 'NG' if x == 'NG' else '')
    csv_output = csv_data[['キーワード', 'B列', 'C列']]
    csv_output.columns = ['調査キーワード', '抽出結果', '抽出結果']
    
    csv_bytes = csv_output.to_csv(index=False, encoding='utf-8-sig').encode('utf-8-sig')
    
    st.download_button(
        label="CSVダウンロード",
        data=csv_bytes,
        file_name="サジェスト結果.csv",
        mime="text/csv",
        use_container_width=True
    )

# 注意
st.caption("※ 大文字小文字・スペースは区別されます　|　txt/csv対応")

# フッター
st.markdown("""
<div class="footer">
    <p class="footer-logo">SUNLINE</p>
    <p class="footer-info">
        東京都千代田区九段北1-8-2-2F　|　03-6555-5467<br>
        <a href="https://sun-line.info" target="_blank" class="footer-link">sun-line.info</a>
    </p>
</div>
""", unsafe_allow_html=True)
