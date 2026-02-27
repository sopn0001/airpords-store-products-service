import os
from datetime import datetime, timedelta
from azure.storage.blob import (
    BlobServiceClient,
    ContentSettings,
    generate_blob_sas,
    BlobSasPermissions
)

BLOB_CONN_STRING = os.getenv("BLOB_CONN_STRING")
BLOB_CONTAINER = os.getenv("BLOB_CONTAINER", "product-images")

BLOB_ACCOUNT_NAME = os.getenv("BLOB_ACCOUNT_NAME")
BLOB_ACCOUNT_KEY = os.getenv("BLOB_ACCOUNT_KEY")

blob_service = BlobServiceClient.from_connection_string(BLOB_CONN_STRING)
container_client = blob_service.get_container_client(BLOB_CONTAINER)

def upload_product_image(product_id: int, filename: str, data: bytes, content_type: str) -> str:
    safe_name = filename.replace(" ", "_")
    blob_name = f"products/{product_id}/{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{safe_name}"

    blob_client = container_client.get_blob_client(blob_name)
    blob_client.upload_blob(
        data,
        overwrite=True,
        content_settings=ContentSettings(content_type=content_type)
    )

    # Create a temporary read-only SAS URL (POC: 1 hour)
    sas = generate_blob_sas(
        account_name=BLOB_ACCOUNT_NAME,
        container_name=BLOB_CONTAINER,
        blob_name=blob_name,
        account_key=BLOB_ACCOUNT_KEY,
        permission=BlobSasPermissions(read=True),
        expiry=datetime.utcnow() + timedelta(hours=1)
    )

    print(f"SAS URL: {blob_client.url}?{sas}")
    return f"{blob_client.url}?{sas}"