#!/usr/bin/env python3
"""
Main script to fetch news from newsdata.io and index into Elasticsearch
"""

import sys
import os
import logging
from logging.config import dictConfig

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import settings
from src.news_fetcher import NewsFetcher
from src.indexer import NewsIndexer
from src.utils import get_stats_summary, print_article_summary

# Setup logging
os.makedirs('logs', exist_ok=True)
dictConfig(settings.LOGGING_CONFIG)
logger = logging.getLogger(__name__)


def main():
    """
    Fetch news articles and index them into Elasticsearch
    """
    print("=" * 80)
    print("NEWS ELASTICSEARCH PIPELINE - FETCH & INDEX")
    print("=" * 80)
    
    try:
        # Initialize components
        print("\n1. Initializing components...")
        fetcher = NewsFetcher()
        indexer = NewsIndexer()
        print("✅ Components initialized")
        
        # Check index exists
        print(f"\n2. Checking Elasticsearch index: {settings.INDEX_NAME}")
        if not indexer.es.indices.exists(index=settings.INDEX_NAME):
            print(f"❌ Index '{settings.INDEX_NAME}' does not exist")
            print("Please run 'python scripts/setup_index.py' first")
            sys.exit(1)
        print("✅ Index exists")
        
        # Fetch news
        print("\n3. Fetching news articles...")
        print(f"   Queries: {settings.SEARCH_QUERIES}")
        print(f"   Categories: {settings.CATEGORIES}")
        
        all_articles = []
        
        # Fetch by search queries
        if settings.SEARCH_QUERIES:
            print("\n   Fetching by search queries...")
            for query in settings.SEARCH_QUERIES:
                articles = fetcher.fetch_news(query=query, country='us')
                all_articles.extend(articles)
                print(f"   - {query}: {len(articles)} articles")
        
        # Fetch by categories
        if settings.CATEGORIES:
            print("\n   Fetching by categories...")
            for category in settings.CATEGORIES:
                articles = fetcher.fetch_news(category=category, country='us')
                all_articles.extend(articles)
                print(f"   - {category}: {len(articles)} articles")
        
        print(f"\n✅ Total articles fetched: {len(all_articles)}")
        
        if not all_articles:
            print("\n⚠️  No articles fetched. Please check:")
            print("1. Your newsdata.io API key is valid")
            print("2. You haven't exceeded API rate limits")
            print("3. Check logs/app.log for more details")
            return
        
        # Show statistics
        print("\n4. Article statistics:")
        stats = get_stats_summary(all_articles)
        print(f"   - Unique sources: {stats['source_count']}")
        print(f"   - Categories: {stats['category_count']}")
        print(f"   - Countries: {stats['country_count']}")
        
        # Show sample article
        if all_articles:
            print("\n5. Sample article:")
            print_article_summary(all_articles[0])
        
        # Index articles
        print("\n6. Indexing articles into Elasticsearch...")
        result = indexer.index_articles(all_articles)
        
        print(f"\n✅ Indexing complete:")
        print(f"   - Successfully indexed: {result['success']}")
        print(f"   - Duplicates skipped: {result['skipped']}")
        print(f"   - Failed: {result['failed']}")
        
        # Get total count
        total_count = indexer.get_article_count()
        print(f"\n📊 Total articles in index: {total_count}")
        
        print("\n" + "=" * 80)
        print("✅ PROCESS COMPLETE!")
        print("=" * 80)
        print("\nNext steps:")
        print("1. Access Kibana to view your data")
        print("2. Create visualizations and dashboards")
        print("3. Set up scheduling (cron or task scheduler) to run this script regularly")
        print("=" * 80)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Process interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Process failed: {str(e)}", exc_info=True)
        print(f"\n❌ Error: {str(e)}")
        print("\nPlease check:")
        print("1. Your .env file has correct credentials")
        print("2. Your API keys are valid and not rate-limited")
        print("3. Check logs/app.log for more details")
        sys.exit(1)


if __name__ == "__main__":
    main()
