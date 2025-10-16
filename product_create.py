import streamlit as st
from database import SessionLocal, Product, ProductImage
from gcs_storage import upload_to_gcs, is_gcs_configured


def show():
    st.header("➕ 商品登録")
    
    with st.form("product_form"):
        st.subheader("基本情報")
        
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("商品名 *", placeholder="例: オリジナルTシャツ")
            category = st.text_input("カテゴリー", placeholder="例: アパレル")
        
        with col2:
            base_price = st.number_input("基本価格 *", min_value=0, value=3000, step=100)
        
        description = st.text_area("説明", placeholder="商品の詳細説明を入力してください")
        
        st.subheader("画像アップロード")
        st.write("※ 画像がない場合はスキップできます")
        
        uploaded_file = st.file_uploader("メイン画像", type=['png', 'jpg', 'jpeg'])
        
        submit = st.form_submit_button("登録", use_container_width=True)
        
        if submit:
            if not name:
                st.error("商品名は必須です")
                return
            
            db = SessionLocal()
            try:
                # 商品作成
                product = Product(
                    name=name,
                    description=description,
                    base_price=base_price,
                    category=category
                )
                db.add(product)
                db.flush()  # IDを取得
                
                # 画像アップロード
                image_url = None
                if uploaded_file is not None:
                    if is_gcs_configured():
                        file_bytes = uploaded_file.read()
                        image_url = upload_to_gcs(file_bytes, uploaded_file.name)
                        
                        if image_url:
                            product_image = ProductImage(
                                product_id=product.id,
                                image_url=image_url,
                                image_type='main'
                            )
                            db.add(product_image)
                        else:
                            st.warning("画像のアップロードに失敗しましたが、商品は登録されます")
                    else:
                        st.warning("GCS未設定のため、画像はアップロードされません")
                
                db.commit()
                st.success(f"✅ {name} を登録しました！")
                st.info("次は「バリエーション管理」でサイズや色を設定してください。")
                
            except Exception as e:
                db.rollback()
                st.error(f"エラーが発生しました: {e}")
            finally:
                db.close()
