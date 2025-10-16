from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from io import BytesIO
from datetime import datetime
from typing import List, Dict
import os


def generate_proposal_pdf(
    title: str,
    client_name: str,
    items: List[Dict],
    notes: str = "",
    company_name: str = "Your Company Name",
    company_logo_path: str = None
) -> BytesIO:
    """
    提案書PDFを生成
    
    Args:
        title: 提案書タイトル
        client_name: クライアント名
        items: 商品リスト [{"name": "", "variant": "", "price": 0, "quantity": 1}]
        notes: 備考
        company_name: 会社名
        company_logo_path: ロゴ画像パス
    
    Returns:
        PDFのバイトストリーム
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=20*mm, bottomMargin=20*mm)
    
    # スタイル定義
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=12
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#34495e'),
        spaceAfter=8
    )
    
    # コンテンツを構築
    elements = []
    
    # ヘッダー（ロゴ + 会社名）
    if company_logo_path and os.path.exists(company_logo_path):
        try:
            logo = Image(company_logo_path, width=40*mm, height=40*mm)
            elements.append(logo)
        except:
            pass
    
    elements.append(Paragraph(company_name, title_style))
    elements.append(Spacer(1, 10*mm))
    
    # タイトル
    elements.append(Paragraph(f"提案書: {title}", title_style))
    elements.append(Spacer(1, 5*mm))
    
    # クライアント情報
    elements.append(Paragraph(f"お客様: {client_name}", heading_style))
    elements.append(Paragraph(f"作成日: {datetime.now().strftime('%Y年%m月%d日')}", styles['Normal']))
    elements.append(Spacer(1, 10*mm))
    
    # 商品テーブル
    elements.append(Paragraph("提案商品", heading_style))
    
    # テーブルデータ作成
    table_data = [['商品名', 'バリエーション', '単価', '数量', '小計']]
    total = 0
    
    for item in items:
        name = item.get('name', '')
        variant = item.get('variant', '-')
        price = item.get('price', 0)
        quantity = item.get('quantity', 1)
        subtotal = price * quantity
        total += subtotal
        
        table_data.append([
            name,
            variant,
            f"¥{price:,.0f}",
            str(quantity),
            f"¥{subtotal:,.0f}"
        ])
    
    # 合計行
    table_data.append(['', '', '', '合計', f"¥{total:,.0f}"])
    
    # テーブルスタイル
    table = Table(table_data, colWidths=[60*mm, 40*mm, 30*mm, 20*mm, 30*mm])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -2), colors.beige),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#ecf0f1')),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    
    elements.append(table)
    elements.append(Spacer(1, 10*mm))
    
    # 備考
    if notes:
        elements.append(Paragraph("備考", heading_style))
        elements.append(Paragraph(notes, styles['Normal']))
        elements.append(Spacer(1, 10*mm))
    
    # フッター
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.grey
    )
    elements.append(Spacer(1, 20*mm))
    elements.append(Paragraph(f"© {datetime.now().year} {company_name}. All rights reserved.", footer_style))
    
    # PDF生成
    doc.build(elements)
    buffer.seek(0)
    return buffer


def generate_quote_pdf(
    client_name: str,
    items: List[Dict],
    notes: str = "",
    company_name: str = "Your Company Name",
    validity_days: int = 30
) -> BytesIO:
    """
    見積書PDFを生成
    
    Args:
        client_name: クライアント名
        items: 商品リスト
        notes: 備考
        company_name: 会社名
        validity_days: 見積有効期間（日数）
    
    Returns:
        PDFのバイトストリーム
    """
    # 提案書と同じ構造だが、タイトルを変更
    buffer = generate_proposal_pdf(
        title=f"御見積書 - {client_name} 様",
        client_name=client_name,
        items=items,
        notes=f"{notes}\n\n※本見積書は発行日より{validity_days}日間有効です。",
        company_name=company_name
    )
    return buffer
