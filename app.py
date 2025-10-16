import streamlit as st
import os
from database import init_db

# ページ設定
st.set_page_config(
    page_title="ツアーグッズ管理システム",
    page_icon="🎸",
    layout="wide"
)

# データベース初期化
@st.cache_resource
def initialize_database():
    init_db()

initialize_database()

# カスタムCSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #2c3e50;
        text-align: center;
        padding: 1rem 0;
    }
    .stButton>button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# タイトル
st.markdown('<div class="main-header">🎸 ツアーグッズ管理システム</div>', unsafe_allow_html=True)

# サイドバーナビゲーション
st.sidebar.title("メニュー")

# ページモジュールをインポート
import product_create
import products_list
import variant_management
import proposal_create
import quote_create
import csv_export

# ページ選択
page = st.sidebar.radio(
    "機能を選択",
    [
        "🏠 ホーム",
        "➕ 商品登録",
        "📦 商品一覧",
        "🎨 バリエーション管理",
        "📄 提案書作成",
        "💰 見積書作成",
        "📊 CSV出力"
    ]
)

# 環境情報表示
with st.sidebar.expander("ℹ️ システム情報"):
    db_url = os.getenv("DATABASE_URL", "未設定")
    gcs_bucket = os.getenv("GCS_BUCKET_NAME", "未設定")

    st.write(f"**データベース**: {'接続済み' if 'postgresql' in db_url else '未設定'}")
    st.write(f"**GCS**: {'有効' if gcs_bucket != '未設定' else '無効'}")

st.sidebar.markdown("---")
st.sidebar.info("© 2025 Tour Merch System")

# ページルーティング
if page == "🏠 ホーム":
    st.header("ようこそ！")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("📦 商品管理")
        st.write("商品の登録、一覧表示、検索を行います。")
        st.write("画像アップロード、カテゴリー管理にも対応。")

    with col2:
        st.subheader("🎨 バリエーション")
        st.write("色・サイズなどの組み合わせを自動生成。")
        st.write("カスタム属性の追加も可能です。")

    with col3:
        st.subheader("📄 提案・見積")
        st.write("プロフェッショナルなPDF提案書・見積書を作成。")
        st.write("クライアントへの提示に最適。")

    st.write("---")

    st.subheader("🚀 クイックスタート")
    st.markdown("""
    1. **商品登録**: サイドバーから「➕ 商品登録」を選択
    2. **バリエーション設定**: 「🎨 バリエーション管理」で自動生成
    3. **提案書作成**: 「📄 提案書作成」でPDF出力
    4. **CSV出力**: 「📊 CSV出力」でSquare/Shopifyへインポート
    """)

    st.info("💡 詳しい使い方は `QUICKSTART.md` をご覧ください。")

elif page == "➕ 商品登録":
    product_create.show()

elif page == "📦 商品一覧":
    products_list.show()

elif page == "🎨 バリエーション管理":
    variant_management.show()

elif page == "📄 提案書作成":
    proposal_create.show()

elif page == "💰 見積書作成":
    quote_create.show()

elif page == "📊 CSV出力":
    csv_export.show()
