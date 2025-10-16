import streamlit as st
from database import SessionLocal, Product, ProductVariant, AttributeType
from gcs_storage import upload_to_gcs, is_gcs_configured
import itertools
import json


def show():
    st.header("🎨 バリエーション管理")
    
    db = SessionLocal()
    try:
        # 商品選択
        products = db.query(Product).all()
        
        if not products:
            st.warning("商品が登録されていません。まず「商品登録」から商品を追加してください。")
            return
        
        product_options = {p.name: p.id for p in products}
        selected_product_name = st.selectbox("商品を選択", list(product_options.keys()))
        selected_product_id = product_options[selected_product_name]
        product = db.query(Product).filter(Product.id == selected_product_id).first()
        
        st.write("---")
        
        # タブで機能を分ける
        tab1, tab2, tab3 = st.tabs(["自動生成", "手動追加", "一覧・編集"])
        
        # タブ1: 自動生成
        with tab1:
            st.subheader("バリエーション自動生成")
            st.write("属性を選択すると、すべての組み合わせを自動生成します")
            
            # 属性タイプ取得
            attr_types = db.query(AttributeType).all()
            predefined = [a for a in attr_types if a.is_predefined]
            
            # 属性選択
            selected_attributes = {}
            
            st.write("**事前定義属性**")
            for attr in predefined:
                use_attr = st.checkbox(f"{attr.name}を使用", key=f"use_{attr.name}")
                if use_attr:
                    values = st.multiselect(
                        f"{attr.name}の値を選択",
                        attr.values,
                        key=f"values_{attr.name}"
                    )
                    if values:
                        selected_attributes[attr.name] = values
            
            st.write("**カスタム属性**")
            custom_attr_name = st.text_input("カスタム属性名", key="custom_attr")
            if custom_attr_name:
                custom_values = st.text_input(
                    f"{custom_attr_name}の値（カンマ区切り）",
                    key="custom_values",
                    placeholder="例: コットン, ポリエステル, 混紡"
                )
                if custom_values:
                    values = [v.strip() for v in custom_values.split(',')]
                    selected_attributes[custom_attr_name] = values
            
            # 組み合わせプレビュー
            if selected_attributes:
                attr_names = list(selected_attributes.keys())
                attr_values = [selected_attributes[name] for name in attr_names]
                combinations = list(itertools.product(*attr_values))
                
                st.write(f"**生成される組み合わせ: {len(combinations)}パターン**")
                
                with st.expander("プレビュー"):
                    for combo in combinations[:10]:
                        combo_str = ", ".join([f"{name}: {val}" for name, val in zip(attr_names, combo)])
                        st.write(f"- {combo_str}")
                    if len(combinations) > 10:
                        st.write(f"... 他{len(combinations) - 10}件")
                
                # 価格設定
                use_base_price = st.checkbox("すべて基本価格を使用", value=True)
                custom_price = None
                if not use_base_price:
                    custom_price = st.number_input("カスタム価格", min_value=0, value=int(product.base_price))
                
                if st.button("🚀 バリエーションを生成", type="primary"):
                    created_count = 0
                    for combo in combinations:
                        # 属性辞書作成
                        attrs = {name: val for name, val in zip(attr_names, combo)}
                        
                        # SKU生成
                        sku_parts = [product.name[:3].upper()] + [str(v)[:2] for v in combo]
                        sku = "-".join(sku_parts)
                        
                        # バリエーション作成
                        variant = ProductVariant(
                            product_id=product.id,
                            sku=sku,
                            attributes=attrs,
                            price=custom_price
                        )
                        db.add(variant)
                        created_count += 1
                    
                    db.commit()
                    st.success(f"✅ {created_count}個のバリエーションを作成しました！")
                    st.rerun()
            else:
                st.info("属性を選択してください")
        
        # タブ2: 手動追加
        with tab2:
            st.subheader("バリエーション手動追加")
            
            with st.form("manual_variant_form"):
                st.write("**属性設定**")
                
                # 動的に属性を追加
                num_attrs = st.number_input("属性の数", min_value=1, max_value=5, value=2)
                
                manual_attrs = {}
                for i in range(num_attrs):
                    col1, col2 = st.columns(2)
                    with col1:
                        attr_name = st.text_input(f"属性名 {i+1}", key=f"m_name_{i}", placeholder="例: 色")
                    with col2:
                        attr_value = st.text_input(f"値 {i+1}", key=f"m_value_{i}", placeholder="例: 黒")
                    
                    if attr_name and attr_value:
                        manual_attrs[attr_name] = attr_value
                
                sku = st.text_input("SKU（任意）", placeholder="自動生成されます")
                price = st.number_input("価格（空欄で基本価格）", min_value=0, value=0)
                
                uploaded_image = st.file_uploader("バリエーション画像", type=['png', 'jpg', 'jpeg'], key="manual_image")
                
                submit_manual = st.form_submit_button("追加", use_container_width=True)
                
                if submit_manual:
                    if not manual_attrs:
                        st.error("少なくとも1つの属性を設定してください")
                    else:
                        # SKU生成（未入力の場合）
                        if not sku:
                            sku_parts = [product.name[:3].upper()] + [v[:2] for v in manual_attrs.values()]
                            sku = "-".join(sku_parts)
                        
                        # 画像アップロード
                        image_url = None
                        if uploaded_image and is_gcs_configured():
                            file_bytes = uploaded_image.read()
                            image_url = upload_to_gcs(file_bytes, uploaded_image.name, folder=f"variants/{product.id}")
                        
                        variant = ProductVariant(
                            product_id=product.id,
                            sku=sku,
                            attributes=manual_attrs,
                            price=price if price > 0 else None,
                            image_url=image_url
                        )
                        db.add(variant)
                        db.commit()
                        st.success("✅ バリエーションを追加しました！")
                        st.rerun()
        
        # タブ3: 一覧・編集
        with tab3:
            st.subheader("現在のバリエーション")
            
            variants = db.query(ProductVariant).filter(ProductVariant.product_id == product.id).all()
            
            if not variants:
                st.info("まだバリエーションが登録されていません")
            else:
                st.write(f"**{len(variants)}個のバリエーション**")
                
                for i, variant in enumerate(variants):
                    with st.expander(f"{variant.sku or f'バリエーション {i+1}'}", expanded=False):
                        col1, col2, col3 = st.columns([2, 2, 1])
                        
                        with col1:
                            attrs = variant.attributes or {}
                            st.write("**属性:**")
                            for k, v in attrs.items():
                                st.write(f"- {k}: {v}")
                            
                            st.write(f"**SKU:** {variant.sku or 'なし'}")
                            price = variant.price or product.base_price
                            st.write(f"**価格:** ¥{price:,.0f}")
                        
                        with col2:
                            if variant.image_url:
                                try:
                                    st.image(variant.image_url, width=150)
                                except:
                                    st.write("画像読み込みエラー")
                            else:
                                st.write("画像なし")
                        
                        with col3:
                            if st.button("🗑️ 削除", key=f"del_var_{variant.id}"):
                                db.delete(variant)
                                db.commit()
                                st.success("削除しました")
                                st.rerun()
    
    finally:
        db.close()
