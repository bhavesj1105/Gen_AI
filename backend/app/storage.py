# S3/MinIO storage handler
import boto3
from botocore.client import Config
from .config import get_settings

settings = get_settings()


class StorageService:
    def __init__(self):
        self.s3_client = boto3.client(
            's3',
            endpoint_url=settings.S3_ENDPOINT,
            aws_access_key_id=settings.S3_KEY,
            aws_secret_access_key=settings.S3_SECRET,
            config=Config(signature_version='s3v4'),
        )
        self.bucket_name = "visaguard-documents"
    
    def upload_file(self, file_data: bytes, file_name: str, content_type: str = "application/pdf"):
        """Upload file to S3/MinIO"""
        try:
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=file_name,
                Body=file_data,
                ContentType=content_type
            )
            return f"{settings.S3_ENDPOINT}/{self.bucket_name}/{file_name}"
        except Exception as e:
            raise Exception(f"Failed to upload file: {str(e)}")
    
    def get_file(self, file_name: str):
        """Retrieve file from S3/MinIO"""
        try:
            response = self.s3_client.get_object(Bucket=self.bucket_name, Key=file_name)
            return response['Body'].read()
        except Exception as e:
            raise Exception(f"Failed to retrieve file: {str(e)}")
    
    def delete_file(self, file_name: str):
        """Delete file from S3/MinIO"""
        try:
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=file_name)
            return True
        except Exception as e:
            raise Exception(f"Failed to delete file: {str(e)}")


storage_service = StorageService()
