# 🎸 ツアーグッズ管理システム

ツアーグッズの企画・提案段階での認識統一を支援する管理システムです。
商品のバリエーション（色・サイズなど）を効率的に管理し、提案書・見積書の作成、CSV出力まで一貫して行えます。

## 主な機能

### 📦 商品管理
- 商品の基本情報登録（名前、説明、価格、カテゴリー）
- 画像アップロード（Google Cloud Storage対応）
- 商品一覧・検索

### 🎨 バリエーション管理
- **自動生成**: 色×サイズなどの組み合わせを自動作成
- **手動追加**: カスタム属性で個別登録
- 事前定義属性（色、サイズ）とカスタム属性のハイブリッド方式
- 各バリエーションに個別の価格・画像を設定可能

### 📄 提案書・見積書作成
- 商品とバリエーションを選択して提案書/見積書を作成
- PDF形式で出力・ダウンロード
- 会社ロゴ、ヘッダー、フッター付き
- 見積有効期間の設定

### 📊 CSV出力
- **Square用CSV**: Square POSシステムへのインポート対応
- **Shopify用CSV**: Shopifyストアへのインポート対応
- **汎用CSV**: 全データを含む汎用形式

## 技術スタック

- **フロントエンド**: Streamlit (Python)
- **バックエンド**: Python
- **データベース**: PostgreSQL
- **ストレージ**: Google Cloud Storage
- **PDF生成**: ReportLab
- **デプロイ**: Docker + Docker Compose

## セットアップ

### 前提条件

- Docker & Docker Compose
- Google Cloud Storageアカウント（画像アップロード用、オプション）

### 1. リポジトリのクローン

```bash
git clone <repository-url>
cd tour-merch-system
```

### 2. 環境変数の設定

```bash
cp .env.example .env
```

`.env`ファイルを編集して必要な値を設定してください。

### 3. GCSの設定（オプション）

画像アップロード機能を使う場合：

1. Google Cloud Consoleでサービスアカウントを作成
2. JSONキーをダウンロードして`gcs-key.json`として保存
3. `.env`ファイルでバケット名を設定

**注意**: GCS未設定でもシステムは動作します（画像なしモード）

### 4. 起動

```bash
docker-compose up --build
```

ブラウザで `http://localhost:8501` にアクセスしてください。

## 使い方

### 1. 商品登録
1. サイドバーから「商品登録」を選択
2. 商品名、価格、説明などを入力
3. 画像をアップロード（オプション）
4. 登録ボタンをクリック

### 2. バリエーション設定

#### 自動生成の場合
1. 「バリエーション管理」から商品を選択
2. 「自動生成」タブを開く
3. 色やサイズなど属性を選択
4. 「バリエーションを生成」をクリック
5. すべての組み合わせが自動作成されます

#### 手動追加の場合
1. 「手動追加」タブを開く
2. 属性名と値を入力（例: 素材 - コットン）
3. SKU、価格、画像を設定
4. 追加ボタンをクリック

### 3. 提案書作成
1. 「提案書作成」を選択
2. タイトルとクライアント名を入力
3. 商品とバリエーションを選択して追加
4. 「PDF生成」でダウンロード

### 4. CSV出力
1. 「CSV出力」を選択
2. 出力対象の商品を選択（空欄で全商品）
3. Square/Shopify/汎用のいずれかを選択
4. ダウンロードしたCSVを各サービスにインポート

## データベーススキーマ

### products（商品）
- id, name, description, base_price, category

### product_variants（バリエーション）
- id, product_id, sku, attributes (JSON), price, image_url, stock_quantity

### attribute_types（属性タイプ）
- id, name, is_predefined, values (JSON)

### product_images（商品画像）
- id, product_id, image_url, image_type, description

### proposals（提案書）
- id, title, client_name, created_at, items (JSON), notes, pdf_url

## トラブルシューティング

### データベース接続エラー
```bash
docker-compose down -v
docker-compose up --build
```

### GCS画像アップロードエラー
- `gcs-key.json`が正しい場所にあるか確認
- サービスアカウントに適切な権限があるか確認
- バケットが存在し、アクセス可能か確認

### ポートが使用中
`.env`ファイルまたは`docker-compose.yml`でポートを変更してください。

## 開発

### ローカル開発環境

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

### データベースマイグレーション

データベーススキーマを変更した場合：

```bash
docker-compose down
docker volume rm tour-merch-system_postgres_data
docker-compose up --build
```

## ライセンス

MIT License

## サポート

問題が発生した場合は、GitHubのIssuesで報告してください。

## 今後の機能追加予定

- [ ] ユーザー認証・権限管理
- [ ] 在庫管理機能
- [ ] 発注管理
- [ ] ダッシュボード（売上分析）
- [ ] 多言語対応
- [ ] モバイル最適化
