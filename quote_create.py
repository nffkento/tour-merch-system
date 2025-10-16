import streamlit as st
from database import SessionLocal, Product, ProductVariant
from pdf_generator import generate_quote_pdf
from datetime import datetime


def show():
    st.header("💰 見積書作成")
    
    db = SessionLocal()
    try:
        # 商品とバリエーション取得
        products = db.query(Product).all()
        
        if not products:
            st.warning("商品が登録されていません")
            return
        
        # 見積書基本情報
        st.subheader("基本情報")
        col1, col2 = st.columns(2)
        with col1:
            client_name = st.text_input("クライアント名 *", placeholder="例: ○○様")
            company_name = st.text_input("会社名", value="Your Company Name")
        with col2:
            validity_days = st.number_input("見積有効期間（日数）", min_value=1, value=30)
        
        notes = st.text_area("備考", placeholder="支払い条件や納期など")
        
        st.write("---")
        st.subheader("商品選択")
        
        # 選択した商品を保存
        if 'quote_items' not in st.session_state:
            st.session_state.quote_items = []
        
        # 商品選択フォーム
        with st.form("add_quote_item_form"):
            col1, col2, col3 = st.columns([2, 2, 1])
            
            with col1:
                product_options = {f"{p.name} (¥{p.base_price:,.0f})": p.id for p in products}
                selected_product_name = st.selectbox("商品", list(product_options.keys()))
                selected_product_id = product_options[selected_product_name]
            
            with col2:
                # 選択した商品のバリエーションを取得
                variants = db.query(ProductVariant).filter(
                    ProductVariant.product_id == selected_product_id
                ).all()
                
                if variants:
                    variant_options = {}
                    for v in variants:
                        attrs = v.attributes or {}
                        attr_str = ", ".join([f"{k}: {v}" for k, v in attrs.items()])
                        price = v.price or db.query(Product).get(selected_product_id).base_price
                        variant_options[f"{attr_str} (¥{price:,.0f})"] = v.id
                    
                    selected_variant_name = st.selectbox("バリエーション", list(variant_options.keys()))
                    selected_variant_id = variant_options[selected_variant_name]
                else:
                    st.warning("バリエーションが未設定")
                    selected_variant_id = None
            
            with col3:
                quantity = st.number_input("数量", min_value=1, value=1)
            
            add_button = st.form_submit_button("➕ 追加", use_container_width=True)
            
            if add_button and selected_variant_id:
                variant = db.query(ProductVariant).get(selected_variant_id)
                product = db.query(Product).get(selected_product_id)
                
                attrs = variant.attributes or {}
                attr_str = ", ".join([f"{k}: {v}" for k, v in attrs.items()])
                price = variant.price or product.base_price
                
                item = {
                    'product_id': product.id,
                    'variant_id': variant.id,
                    'name': product.name,
                    'variant': attr_str,
                    'price': price,
                    'quantity': quantity
                }
                st.session_state.quote_items.append(item)
                st.success("追加しました")
                st.rerun()
        
        # 選択中の商品一覧
        if st.session_state.quote_items:
            st.write("---")
            st.subheader("見積内容")
            
            total = 0
            for i, item in enumerate(st.session_state.quote_items):
                col1, col2, col3, col4, col5 = st.columns([3, 2, 1, 1, 1])
                
                with col1:
                    st.write(item['name'])
                with col2:
                    st.write(item['variant'])
                with col3:
                    st.write(f"¥{item['price']:,.0f}")
                with col4:
                    st.write(f"×{item['quantity']}")
                with col5:
                    subtotal = item['price'] * item['quantity']
                    total += subtotal
                    if st.button("🗑️", key=f"remove_quote_{i}"):
                        st.session_state.quote_items.pop(i)
                        st.rerun()
            
            st.write("---")
            st.write(f"### 合計: ¥{total:,.0f}")
            
            # 税込計算（10%）
            tax = int(total * 0.1)
            total_with_tax = total + tax
            st.write(f"消費税（10%）: ¥{tax:,.0f}")
            st.write(f"**税込合計: ¥{total_with_tax:,.0f}**")
            
            # PDF生成
            col1, col2 = st.columns([3, 1])
            with col2:
                if st.button("💰 見積書生成", type="primary", use_container_width=True):
                    if not client_name:
                        st.error("クライアント名は必須です")
                    else:
                        try:
                            # PDF生成
                            pdf_buffer = generate_quote_pdf(
                                client_name=client_name,
                                items=st.session_state.quote_items,
                                notes=notes,
                                company_name=company_name,
                                validity_days=validity_days
                            )
                            
                            # ダウンロードボタン
                            st.download_button(
                                label="⬇️ PDFダウンロード",
                                data=pdf_buffer,
                                file_name=f"quote_{client_name}_{datetime.now().strftime('%Y%m%d')}.pdf",
                                mime="application/pdf",
                                use_container_width=True
                            )
                            
                            st.success("✅ 見積書を作成しました！")
                        
                        except Exception as e:
                            st.error(f"エラー: {e}")
        else:
            st.info("商品を追加してください")
    
    finally:
        db.close()
