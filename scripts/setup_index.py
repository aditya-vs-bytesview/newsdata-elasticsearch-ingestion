#!/usr/bin/env python3
"""
Setup script to create Elasticsearch index with proper mapping
"""

import sys
import os
import logging
from logging.config import dictConfig

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import settings
from config.elasticsearch import get_elasticsearch_client
from src.indexer import NewsIndexer

# Setup logging
os.makedirs('logs', exist_ok=True)
dictConfig(settings.LOGGING_CONFIG)
logger = logging.getLogger(__name__)


def main():
    """
    Create Elasticsearch index with mapping
    """
    print("=" * 80)
    print("NEWS ELASTICSEARCH PIPELINE - INDEX SETUP")
    print("=" * 80)
    
    try:
        # Get Elasticsearch client
        print("\n1. Connecting to Elasticsearch...")
        es = get_elasticsearch_client()
        print("✅ Connected successfully")
        
        # Create indexer
        indexer = NewsIndexer(es_client=es)
        
        # Check if index already exists
        print(f"\n2. Checking index: {settings.INDEX_NAME}")
        if es.indices.exists(index=settings.INDEX_NAME):
            print(f"⚠️  Index '{settings.INDEX_NAME}' already exists")
            response = input("Do you want to delete and recreate it? (yes/no): ")
            
            if response.lower() in ['yes', 'y']:
                print("\n3. Deleting existing index...")
                indexer.delete_index()
                print("✅ Index deleted")
                
                print("\n4. Creating new index...")
                indexer.create_index()
                print("✅ Index created successfully")
            else:
                print("\nℹ️  Keeping existing index. No changes made.")
                return
        else:
            print(f"✅ Index '{settings.INDEX_NAME}' does not exist yet")
            print("\n3. Creating index...")
            indexer.create_index()
            print("✅ Index created successfully")
        
        # Verify index
        print("\n5. Verifying index...")
        mapping = es.indices.get_mapping(index=settings.INDEX_NAME)
        print(f"✅ Index is ready with {len(mapping[settings.INDEX_NAME]['mappings']['properties'])} fields")
        
        print("\n" + "=" * 80)
        print("✅ SETUP COMPLETE!")
        print("=" * 80)
        print(f"\nIndex name: {settings.INDEX_NAME}")
        print("\nNext steps:")
        print("1. Run 'python scripts/fetch_news.py' to fetch and index news articles")
        print("2. Access Kibana to view your data and create visualizations")
        print("=" * 80)
        
    except Exception as e:
        logger.error(f"Setup failed: {str(e)}")
        print(f"\n❌ Error: {str(e)}")
        print("\nPlease check:")
        print("1. Your .env file has correct Elasticsearch credentials")
        print("2. Your Elasticsearch cluster is running and accessible")
        print("3. Check logs/app.log for more details")
        sys.exit(1)


if __name__ == "__main__":
    main()
