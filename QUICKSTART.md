# 🚀 クイックスタートガイド

## 最速で始める（ローカル環境）

### 1. Docker起動

```bash
cd tour-merch-system
docker-compose up --build
```

ブラウザで http://localhost:8501 を開く

### 2. 最初の商品を登録

1. サイドバーから「➕ 商品登録」
2. 以下を入力：
   - 商品名: オリジナルTシャツ
   - 基本価格: 3000
   - カテゴリー: アパレル
   - 説明: ツアーロゴ入りTシャツ
3. 「登録」をクリック

### 3. バリエーションを自動生成

1. サイドバーから「🎨 バリエーション管理」
2. 「オリジナルTシャツ」を選択
3. 「自動生成」タブで：
   - ✅ 色を使用: 黒、白、グレー を選択
   - ✅ サイズを使用: S、M、L、XL を選択
4. 「🚀 バリエーションを生成」をクリック
5. → 12パターン（3色 × 4サイズ）が自動作成されます！

### 4. 提案書を作成

1. サイドバーから「📄 提案書作成」
2. 基本情報を入力：
   - タイトル: 2025年春ツアーグッズ提案
   - クライアント名: サンプル株式会社
3. 商品を追加：
   - 商品: オリジナルTシャツ
   - バリエーション: 黒, M を選択
   - 数量: 50
   - 「➕ 追加」をクリック
4. 他のバリエーションも同様に追加
5. 「📄 PDF生成」→「⬇️ PDFダウンロード」

### 5. CSV出力（Square/Shopifyへ）

1. サイドバーから「📊 CSV出力」
2. 「📦 Square用CSV」または「🛒 Shopify用CSV」をクリック
3. 「⬇️ ダウンロード」
4. SquareまたはShopifyの管理画面からインポート

## GCS（画像アップロード）を使う場合

### 準備

1. Google Cloud Consoleでプロジェクト作成
2. Cloud Storageでバケット作成（例: `my-tour-merch-images`）
3. サービスアカウント作成 → JSONキーをダウンロード
4. JSONキーを `gcs-key.json` として保存

### 設定

`.env` ファイルを作成（`.env.example`をコピー）：

```env
DATABASE_URL=postgresql://postgres:postgres@db:5432/tour_merch
GCS_BUCKET_NAME=my-tour-merch-images
GOOGLE_APPLICATION_CREDENTIALS=/app/gcs-key.json
```

### 起動

```bash
docker-compose up --build
```

これで商品登録時に画像をアップロードできます！

## よくある質問

### Q: GCS設定なしで使える？
A: はい、画像アップロード以外の全機能が使えます

### Q: データを消したい
```bash
docker-compose down -v
docker-compose up --build
```

### Q: ポート8501が使えない
`docker-compose.yml` の `ports` を変更：
```yaml
ports:
  - "8502:8501"  # 8502に変更
```

### Q: バリエーションを一括削除したい
1. 商品一覧から商品を削除
2. 関連するバリエーションもすべて削除されます

## トラブルシューティング

### Streamlitが起動しない
```bash
docker-compose logs app
```
でエラーログを確認

### データベース接続エラー
```bash
docker-compose restart db
docker-compose restart app
```

### 画像が表示されない
- GCS設定を確認
- バケットが公開設定になっているか確認

## 次のステップ

1. カスタム属性を試す（例: 素材、プリント方法）
2. 複数商品でバリエーション作成
3. 実際のクライアントに提案書を送る
4. CSV出力してSquare/Shopifyで販売開始！

## サポート

問題があれば GitHub Issues で報告してください。
