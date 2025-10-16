import os
from google.cloud import storage
from google.oauth2 import service_account
import uuid


def is_gcs_configured():
    """GCS設定が有効かチェック"""
    bucket_name = os.getenv("GCS_BUCKET_NAME")
    credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

    if not bucket_name:
        return False

    if credentials_path and os.path.exists(credentials_path):
        return True

    return False


def upload_to_gcs(file_bytes, filename, content_type="image/jpeg"):
    """
    Google Cloud Storageにファイルをアップロード

    Args:
        file_bytes: ファイルのバイトデータ
        filename: 元のファイル名
        content_type: MIMEタイプ

    Returns:
        アップロードされたファイルの公開URL、失敗時はNone
    """
    if not is_gcs_configured():
        print("GCS未設定: アップロードをスキップします")
        return None

    try:
        bucket_name = os.getenv("GCS_BUCKET_NAME")
        credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

        # 認証情報を読み込む
        credentials = service_account.Credentials.from_service_account_file(
            credentials_path
        )

        # クライアント作成
        client = storage.Client(credentials=credentials)
        bucket = client.bucket(bucket_name)

        # ユニークなファイル名を生成
        ext = filename.split('.')[-1] if '.' in filename else 'jpg'
        unique_filename = f"{uuid.uuid4()}.{ext}"

        # Blobを作成してアップロード
        blob = bucket.blob(unique_filename)
        blob.upload_from_string(file_bytes, content_type=content_type)

        # 公開設定
        blob.make_public()

        # 公開URLを返す
        return blob.public_url

    except Exception as e:
        print(f"GCSアップロードエラー: {e}")
        return None


def delete_from_gcs(file_url):
    """
    GCSからファイルを削除

    Args:
        file_url: 削除するファイルの公開URL

    Returns:
        成功時True、失敗時False
    """
    if not is_gcs_configured():
        return False

    try:
        bucket_name = os.getenv("GCS_BUCKET_NAME")
        credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

        # URLからファイル名を抽出
        filename = file_url.split('/')[-1]

        # 認証情報を読み込む
        credentials = service_account.Credentials.from_service_account_file(
            credentials_path
        )

        # クライアント作成
        client = storage.Client(credentials=credentials)
        bucket = client.bucket(bucket_name)

        # Blobを削除
        blob = bucket.blob(filename)
        blob.delete()

        return True

    except Exception as e:
        print(f"GCS削除エラー: {e}")
        return False
