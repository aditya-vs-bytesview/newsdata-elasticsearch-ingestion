"""
Elasticsearch client configuration and connection
"""

from elasticsearch import Elasticsearch
from . import settings
import logging

logger = logging.getLogger(__name__)


def get_elasticsearch_client():
    """
    Create and return an Elasticsearch client instance
    
    Returns:
        Elasticsearch: Connected Elasticsearch client
        
    Raises:
        ValueError: If credentials are not properly configured
        ConnectionError: If unable to connect to Elasticsearch
    """
    
    # Option 1: Using Cloud ID and API Key (Recommended for Serverless)
    if settings.ELASTIC_CLOUD_ID and settings.ELASTIC_API_KEY:
        logger.info("Connecting to Elasticsearch using Cloud ID and API Key")
        es = Elasticsearch(
            cloud_id=settings.ELASTIC_CLOUD_ID,
            api_key=settings.ELASTIC_API_KEY,
            request_timeout=30,
            max_retries=3,
            retry_on_timeout=True
        )
    
    # Option 2: Using Endpoint and Username/Password
    elif settings.ELASTIC_ENDPOINT and settings.ELASTIC_USERNAME and settings.ELASTIC_PASSWORD:
        logger.info("Connecting to Elasticsearch using endpoint and credentials")
        es = Elasticsearch(
            hosts=[settings.ELASTIC_ENDPOINT],
            basic_auth=(settings.ELASTIC_USERNAME, settings.ELASTIC_PASSWORD),
            verify_certs=True,
            request_timeout=30,
            max_retries=3,
            retry_on_timeout=True
        )
    
    # Option 3: Using Endpoint and API Key
    elif settings.ELASTIC_ENDPOINT and settings.ELASTIC_API_KEY:
        logger.info("Connecting to Elasticsearch using endpoint and API Key")
        es = Elasticsearch(
            hosts=[settings.ELASTIC_ENDPOINT],
            api_key=settings.ELASTIC_API_KEY,
            verify_certs=True,
            request_timeout=30,
            max_retries=3,
            retry_on_timeout=True
        )
    
    else:
        raise ValueError(
            "Elasticsearch credentials not properly configured. "
            "Please set either ELASTIC_CLOUD_ID + ELASTIC_API_KEY or "
            "ELASTIC_ENDPOINT + ELASTIC_USERNAME + ELASTIC_PASSWORD in .env file"
        )
    
    # Test connection
    try:
        info = es.info()
        logger.info(f"Successfully connected to Elasticsearch: {info['version']['number']}")
        return es
    except Exception as e:
        logger.error(f"Failed to connect to Elasticsearch: {str(e)}")
        raise ConnectionError(f"Unable to connect to Elasticsearch: {str(e)}")


def test_connection():
    """
    Test Elasticsearch connection
    
    Returns:
        bool: True if connection successful, False otherwise
    """
    try:
        es = get_elasticsearch_client()
        info = es.info()
        print(f"✅ Connection successful!")
        print(f"Elasticsearch version: {info['version']['number']}")
        print(f"Cluster name: {info['cluster_name']}")
        return True
    except Exception as e:
        print(f"❌ Connection failed: {str(e)}")
        return False


if __name__ == "__main__":
    # Test connection when run directly
    test_connection()
