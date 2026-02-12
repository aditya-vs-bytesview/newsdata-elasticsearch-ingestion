#!/usr/bin/env python3
"""
Utility script to delete Elasticsearch index
"""

import sys
import os
import logging
from logging.config import dictConfig

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import settings
from src.indexer import NewsIndexer

# Setup logging
os.makedirs('logs', exist_ok=True)
dictConfig(settings.LOGGING_CONFIG)
logger = logging.getLogger(__name__)


def main():
    """
    Delete Elasticsearch index
    """
    print("=" * 80)
    print("DELETE ELASTICSEARCH INDEX")
    print("=" * 80)
    
    try:
        indexer = NewsIndexer()
        
        print(f"\nIndex name: {settings.INDEX_NAME}")
        print("\n⚠️  WARNING: This will permanently delete the index and all its data!")
        response = input("\nAre you sure you want to continue? (yes/no): ")
        
        if response.lower() in ['yes', 'y']:
            print("\nDeleting index...")
            success = indexer.delete_index()
            
            if success:
                print("\n✅ Index deleted successfully")
            else:
                print("\n❌ Failed to delete index")
        else:
            print("\nℹ️  Operation cancelled. No changes made.")
    
    except Exception as e:
        logger.error(f"Delete failed: {str(e)}")
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
