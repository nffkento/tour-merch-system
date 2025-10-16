import pandas as pd
from typing import List, Dict
from io import StringIO


def generate_square_csv(variants: List[Dict]) -> str:
    """
    Square用のCSVを生成
    
    Square CSV形式:
    Item Name, Description, Category, SKU, Variation Name, Price, Current Quantity
    
    Args:
        variants: バリエーションリスト
    
    Returns:
        CSV文字列
    """
    rows = []
    for variant in variants:
        row = {
            'Item Name': variant.get('product_name', ''),
            'Description': variant.get('description', ''),
            'Category': variant.get('category', ''),
            'SKU': variant.get('sku', ''),
            'Variation Name': variant.get('variant_name', ''),
            'Price': variant.get('price', 0),
            'Current Quantity': variant.get('quantity', 0),
        }
        rows.append(row)
    
    df = pd.DataFrame(rows)
    return df.to_csv(index=False)


def generate_shopify_csv(variants: List[Dict]) -> str:
    """
    Shopify用のCSVを生成
    
    Shopify CSV形式:
    Handle, Title, Body (HTML), Vendor, Type, Tags, Published, Option1 Name, Option1 Value,
    Option2 Name, Option2 Value, Variant SKU, Variant Price, Variant Inventory Qty
    
    Args:
        variants: バリエーションリスト
    
    Returns:
        CSV文字列
    """
    rows = []
    
    # 商品ごとにグループ化
    products = {}
    for variant in variants:
        product_name = variant.get('product_name', '')
        if product_name not in products:
            products[product_name] = []
        products[product_name].append(variant)
    
    # Shopify形式に変換
    for product_name, product_variants in products.items():
        for i, variant in enumerate(product_variants):
            # 最初の行のみ商品情報を含める
            if i == 0:
                title = product_name
                body = variant.get('description', '')
                vendor = ''
                product_type = variant.get('category', '')
            else:
                title = ''
                body = ''
                vendor = ''
                product_type = ''
            
            # 属性を抽出
            attributes = variant.get('attributes', {})
            option1_name = ''
            option1_value = ''
            option2_name = ''
            option2_value = ''
            
            attr_items = list(attributes.items())
            if len(attr_items) > 0:
                option1_name, option1_value = attr_items[0]
            if len(attr_items) > 1:
                option2_name, option2_value = attr_items[1]
            
            row = {
                'Handle': product_name.lower().replace(' ', '-'),
                'Title': title,
                'Body (HTML)': body,
                'Vendor': vendor,
                'Type': product_type,
                'Tags': '',
                'Published': 'TRUE',
                'Option1 Name': option1_name,
                'Option1 Value': option1_value,
                'Option2 Name': option2_name,
                'Option2 Value': option2_value,
                'Variant SKU': variant.get('sku', ''),
                'Variant Price': variant.get('price', 0),
                'Variant Inventory Qty': variant.get('quantity', 0),
                'Variant Image': variant.get('image_url', ''),
            }
            rows.append(row)
    
    df = pd.DataFrame(rows)
    return df.to_csv(index=False)


def generate_generic_csv(variants: List[Dict]) -> str:
    """
    汎用CSV（全データ含む）を生成
    
    Args:
        variants: バリエーションリスト
    
    Returns:
        CSV文字列
    """
    rows = []
    for variant in variants:
        attributes = variant.get('attributes', {})
        attr_str = ', '.join([f"{k}: {v}" for k, v in attributes.items()])
        
        row = {
            '商品名': variant.get('product_name', ''),
            '説明': variant.get('description', ''),
            'カテゴリー': variant.get('category', ''),
            'SKU': variant.get('sku', ''),
            'バリエーション': attr_str,
            '価格': variant.get('price', 0),
            '在庫数': variant.get('quantity', 0),
            '画像URL': variant.get('image_url', ''),
        }
        rows.append(row)
    
    df = pd.DataFrame(rows)
    return df.to_csv(index=False)
