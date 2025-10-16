# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **Tour Merchandise Management System (ツアーグッズ管理システム)** - a Streamlit-based web application for managing tour merchandise with product variations, proposals, quotes, and CSV exports for Square/Shopify POS systems. The application is written primarily in Japanese.

## Development Commands

### Starting the Application

```bash
docker-compose up --build
```
Access the application at http://localhost:8501

### Local Development (without Docker)

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

### Database Reset

When schema changes are made or to reset all data:

```bash
docker-compose down -v
docker-compose up --build
```

## Architecture

### Application Structure

This is a **multi-page Streamlit application** with a modular architecture:

- Each Python module contains a `show()` function that renders a specific page
- Modules are imported and called by a main app.py file (likely in parent directory or Docker container)
- All UI text is in Japanese

### Page Modules

- `product_create.py` - Product registration (商品登録)
- `products_list.py` - Product listing and search (商品一覧)
- `variant_management.py` - Variation management with auto-generation (バリエーション管理)
- `proposal_create.py` - Proposal creation with PDF export (提案書作成)
- `quote_create.py` - Quote/estimate creation (見積書作成)
- `csv_export.py` - CSV export for Square/Shopify/generic formats (CSV出力)

### Core Utilities

- `pdf_generator.py` - PDF generation using ReportLab for proposals/quotes
- `csv_generator.py` - CSV formatting for different POS systems
- `database.py` - SQLAlchemy models and session management (not in current directory)
- `gcs_storage.py` - Google Cloud Storage integration for images (not in current directory)

### Database Schema

**products** - Base product information
- id, name, description, base_price, category

**product_variants** - Product variations (色・サイズなど)
- id, product_id, sku, attributes (JSON), price, image_url, stock_quantity

**attribute_types** - Predefined and custom attribute definitions
- id, name, is_predefined, values (JSON)

**product_images** - Product image metadata
- id, product_id, image_url, image_type, description

**proposals** - Saved proposals
- id, title, client_name, created_at, items (JSON), notes, pdf_url

### Key Features

1. **Variation Auto-Generation**: Automatically creates all combinations from selected attributes (e.g., 3 colors × 4 sizes = 12 variants)
2. **Hybrid Attribute System**: Supports both predefined attributes (色, サイズ) and custom attributes
3. **PDF Generation**: Creates professional proposals/quotes with company logos and Japanese formatting
4. **Multi-Platform CSV Export**: Generates POS-ready CSVs for Square, Shopify, or generic formats
5. **GCS Image Storage**: Optional Google Cloud Storage integration (system works without it)

### State Management

- Uses `st.session_state` for managing selected items in proposals/quotes
- Session state keys like `proposal_items` persist across page interactions
- Database session management via SQLAlchemy's `SessionLocal()`

## Configuration

### Environment Variables

Create `.env` from `env.example`:

```env
DATABASE_URL=postgresql://postgres:postgres@db:5432/tour_merch
GCS_BUCKET_NAME=your-bucket-name
GOOGLE_APPLICATION_CREDENTIALS=/app/gcs-key.json
COMPANY_NAME=Your Company Name
```

### GCS Setup (Optional)

Place `gcs-key.json` in project root. The application gracefully handles missing GCS configuration by disabling image upload features.

## Development Notes

### Japanese Language

- All UI labels, messages, and documentation are in Japanese
- PDF generation requires Japanese font support (handled by ReportLab)
- When modifying UI text, maintain consistency with existing Japanese terminology

### Database Sessions

Each page module follows this pattern:
```python
db = SessionLocal()
try:
    # Database operations
finally:
    db.close()
```

Always close sessions in finally blocks to prevent connection leaks.

### Variation Attributes

- Attributes stored as JSON in `product_variants.attributes`
- Format: `{"色": "黒", "サイズ": "M"}`
- Auto-generation uses `itertools.product()` for cartesian combinations

### CSV Export Formats

- **Square**: Item Name, Description, Category, SKU, Variation Name, Price, Current Quantity
- **Shopify**: Handle, Title, Body (HTML), Vendor, Type, Tags, Options, Variant SKU/Price/Inventory
- **Generic**: All fields including full product and variant data
