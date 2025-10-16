import streamlit as st
from database import SessionLocal, Product, ProductVariant
from csv_generator import generate_square_csv, generate_shopify_csv, generate_generic_csv
from datetime import datetime


def show():
    st.header("📊 CSV出力")
    st.write("商品データをSquare/Shopify用のCSVで出力します")
    
    db = SessionLocal()
    try:
        # 商品とバリエーションを取得
        products = db.query(Product).all()
        
        if not products:
            st.warning("商品が登録されていません")
            return
        
        # フィルター
        st.subheader("出力対象の選択")
        
        selected_products = st.multiselect(
            "商品を選択（空欄で全商品）",
            options=[p.name for p in products],
            default=[]
        )
        
        # バリエーションデータ作成
        variants_data = []
        
        for product in products:
            # フィルター適用
            if selected_products and product.name not in selected_products:
                continue
            
            variants = db.query(ProductVariant).filter(
                ProductVariant.product_id == product.id
            ).all()
            
            for variant in variants:
                variant_data = {
                    'product_name': product.name,
                    'description': product.description or '',
                    'category': product.category or '',
                    'sku': variant.sku or '',
                    'variant_name': '',
                    'attributes': variant.attributes or {},
                    'price': variant.price or product.base_price,
                    'quantity': variant.stock_quantity or 0,
                    'image_url': variant.image_url or ''
                }
                
                # バリエーション名を生成
                if variant.attributes:
                    variant_name = ", ".join([f"{k}: {v}" for k, v in variant.attributes.items()])
                    variant_data['variant_name'] = variant_name
                
                variants_data.append(variant_data)
        
        if not variants_data:
            st.info("出力対象のバリエーションがありません")
            return
        
        st.write(f"**{len(variants_data)}件のバリエーション**")
        
        # プレビュー
        with st.expander("データプレビュー"):
            for i, data in enumerate(variants_data[:5]):
                st.write(f"{i+1}. {data['product_name']} - {data['variant_name']} - ¥{data['price']:,.0f}")
            if len(variants_data) > 5:
                st.write(f"... 他{len(variants_data) - 5}件")
        
        st.write("---")
        st.subheader("出力形式")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📦 Square用CSV", use_container_width=True, type="primary"):
                try:
                    csv_data = generate_square_csv(variants_data)
                    st.download_button(
                        label="⬇️ ダウンロード",
                        data=csv_data,
                        file_name=f"square_import_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                    st.success("✅ Square用CSVを生成しました")
                except Exception as e:
                    st.error(f"エラー: {e}")
        
        with col2:
            if st.button("🛒 Shopify用CSV", use_container_width=True, type="primary"):
                try:
                    csv_data = generate_shopify_csv(variants_data)
                    st.download_button(
                        label="⬇️ ダウンロード",
                        data=csv_data,
                        file_name=f"shopify_import_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                    st.success("✅ Shopify用CSVを生成しました")
                except Exception as e:
                    st.error(f"エラー: {e}")
        
        with col3:
            if st.button("📄 汎用CSV", use_container_width=True):
                try:
                    csv_data = generate_generic_csv(variants_data)
                    st.download_button(
                        label="⬇️ ダウンロード",
                        data=csv_data,
                        file_name=f"products_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                    st.success("✅ 汎用CSVを生成しました")
                except Exception as e:
                    st.error(f"エラー: {e}")
        
        st.write("---")
        st.info("""
        **使い方:**
        1. 出力形式を選択してダウンロード
        2. Square/Shopifyの管理画面からCSVをインポート
        3. 商品データが自動的に登録されます
        
        **注意:**
        - Square/Shopifyのフォーマットは変更される可能性があります
        - インポート前に各サービスの最新ドキュメントを確認してください
        """)
    
    finally:
        db.close()
