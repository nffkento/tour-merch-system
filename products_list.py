import streamlit as st
from database import SessionLocal, Product, ProductVariant
from sqlalchemy import func


def show():
    st.header("📦 商品一覧")
    
    db = SessionLocal()
    try:
        # 商品一覧を取得
        products = db.query(Product).all()
        
        if not products:
            st.info("まだ商品が登録されていません。「商品登録」から追加してください。")
            return
        
        # 検索フィルター
        col1, col2 = st.columns([3, 1])
        with col1:
            search_query = st.text_input("🔍 商品名で検索", "")
        with col2:
            category_filter = st.selectbox(
                "カテゴリー",
                ["すべて"] + list(set([p.category for p in products if p.category]))
            )
        
        # フィルタリング
        filtered_products = products
        if search_query:
            filtered_products = [p for p in filtered_products if search_query.lower() in p.name.lower()]
        if category_filter != "すべて":
            filtered_products = [p for p in filtered_products if p.category == category_filter]
        
        st.write(f"**{len(filtered_products)}件の商品**")
        st.write("---")
        
        # 商品カードを表示
        for product in filtered_products:
            with st.expander(f"**{product.name}** - ¥{product.base_price:,.0f}", expanded=False):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.write(f"**カテゴリー:** {product.category or 'なし'}")
                    st.write(f"**説明:** {product.description or 'なし'}")
                    
                    # バリエーション数
                    variant_count = len(product.variants)
                    st.write(f"**バリエーション:** {variant_count}種類")
                    
                    # バリエーション詳細
                    if variant_count > 0:
                        st.write("**バリエーション詳細:**")
                        for variant in product.variants[:5]:  # 最初の5つを表示
                            attrs = variant.attributes or {}
                            attr_str = ", ".join([f"{k}: {v}" for k, v in attrs.items()])
                            price = variant.price or product.base_price
                            st.write(f"  - {attr_str} - ¥{price:,.0f}")
                        
                        if variant_count > 5:
                            st.write(f"  ... 他{variant_count - 5}件")
                
                with col2:
                    # 画像表示
                    if product.images and product.images[0].image_url:
                        try:
                            st.image(product.images[0].image_url, width=200)
                        except:
                            st.write("画像読み込みエラー")
                    else:
                        st.write("画像なし")
                    
                    # アクション
                    if st.button(f"🗑️ 削除", key=f"delete_{product.id}"):
                        db.delete(product)
                        db.commit()
                        st.success(f"{product.name} を削除しました")
                        st.rerun()
    
    finally:
        db.close()
