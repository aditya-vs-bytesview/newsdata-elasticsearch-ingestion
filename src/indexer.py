"""
Elasticsearch indexer module for news articles
"""

import logging
from datetime import datetime
from typing import List, Dict, Optional
from elasticsearch import Elasticsearch
from elasticsearch.helpers import parallel_bulk
from config.elasticsearch import get_elasticsearch_client
from config import settings
from .sentiment import batch_process_sentiment
from .utils import generate_article_id, deduplicate_articles

logger = logging.getLogger(__name__)


class NewsIndexer:
    """
    Handles indexing news articles into Elasticsearch
    """
    
    def __init__(self, es_client: Optional[Elasticsearch] = None, index_name: Optional[str] = None):
        """
        Initialize NewsIndexer
        
        Args:
            es_client: Elasticsearch client (optional, will create if not provided)
            index_name: Index name (optional, defaults to settings)
        """
        self.es = es_client or get_elasticsearch_client()
        self.index_name = index_name or settings.INDEX_NAME
        logger.info(f"NewsIndexer initialized with index: {self.index_name}")
    
    def create_index(self, delete_if_exists: bool = False) -> bool:
        """
        Create Elasticsearch index with mapping
        
        Args:
            delete_if_exists: Delete index if it already exists
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Check if index exists
            if self.es.indices.exists(index=self.index_name):
                if delete_if_exists:
                    logger.warning(f"Deleting existing index: {self.index_name}")
                    self.es.indices.delete(index=self.index_name)
                else:
                    logger.info(f"Index {self.index_name} already exists")
                    return True
            
            # Create index with mapping
            logger.info(f"Creating index: {self.index_name}")
            self.es.indices.create(
                index=self.index_name,
                body=settings.INDEX_MAPPING
            )
            logger.info(f"✅ Index {self.index_name} created successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error creating index: {str(e)}")
            return False
    
    def delete_index(self) -> bool:
        """
        Delete the Elasticsearch index
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if self.es.indices.exists(index=self.index_name):
                self.es.indices.delete(index=self.index_name)
                logger.info(f"✅ Index {self.index_name} deleted successfully")
                return True
            else:
                logger.warning(f"Index {self.index_name} does not exist")
                return False
        except Exception as e:
            logger.error(f"Error deleting index: {str(e)}")
            return False
    
    def prepare_document(self, article: Dict) -> Dict:
        """
        Prepare article document for indexing
        
        Args:
            article: Raw article dictionary from newsdata.io
            
        Returns:
            Prepared document for Elasticsearch
        """
        # Generate unique article ID
        article_id = generate_article_id(article)
        
        doc = {
            'article_id': article_id,
            'title': article.get('title'),
            'description': article.get('description'),
            'content': article.get('content'),
            'link': article.get('link'),
            'source_id': article.get('source_id'),
            'source_name': article.get('source_name'),
            'source_url': article.get('source_url'),
            'source_icon': article.get('source_icon'),
            'creator': article.get('creator'),
            'video_url': article.get('video_url'),
            'pubDate': article.get('pubDate'),
            'image_url': article.get('image_url'),
            'country': article.get('country', []),
            'category': article.get('category', []),
            'language': article.get('language'),
            'keywords': article.get('keywords', []),
            'indexed_at': datetime.utcnow().isoformat(),
            'search_query': article.get('search_query')
        }
        
        # Add sentiment fields ONLY if available (paid plan)
        if article.get('sentiment_available'):
            doc['sentiment'] = article.get('sentiment')
            doc['sentiment_available'] = True
            
            # Add sentiment score if available
            if article.get('sentiment_score') is not None:
                doc['sentiment_score'] = article.get('sentiment_score')
            
            # Add detailed sentiment stats if available
            if article.get('sentiment_stats'):
                doc['sentiment_stats'] = article.get('sentiment_stats')
        else:
            # No sentiment available (free plan)
            doc['sentiment_available'] = False
            # Don't add sentiment, sentiment_score, or sentiment_stats fields
        
        return doc
    
    def index_article(self, article: Dict) -> bool:
        """
        Index a single article
        
        Args:
            article: Article dictionary
            
        Returns:
            True if successful, False otherwise
        """
        try:
            doc = self.prepare_document(article)
            article_id = doc['article_id']
            
            # Index with article_id as document ID (for deduplication)
            self.es.index(
                index=self.index_name,
                id=article_id,
                document=doc
            )
            logger.debug(f"Indexed article: {article_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error indexing article: {str(e)}")
            return False
    
    def index_articles(self, articles: List[Dict], process_sentiment: bool = True) -> Dict:
        """
        Bulk index multiple articles
        
        Args:
            articles: List of article dictionaries
            process_sentiment: Whether to process sentiment from newsdata.io
            
        Returns:
            Dictionary with indexing statistics
        """
        if not articles:
            logger.warning("No articles to index")
            return {'success': 0, 'failed': 0, 'skipped': 0}
        
        logger.info(f"Starting bulk indexing of {len(articles)} articles")
        
        # Deduplicate articles
        unique_articles = deduplicate_articles(articles)
        dedup_count = len(articles) - len(unique_articles)
        if dedup_count > 0:
            logger.info(f"Removed {dedup_count} duplicate articles")
        
        # Process sentiment from newsdata.io (not TextBlob)
        if process_sentiment:
            unique_articles = batch_process_sentiment(unique_articles)
        
        # Prepare documents for bulk indexing
        actions = []
        for article in unique_articles:
            doc = self.prepare_document(article)
            action = {
                '_index': self.index_name,
                '_id': doc['article_id'],
                '_source': doc
            }
            actions.append(action)
        
        # Perform bulk indexing
        try:
            success_count = 0
            failed_list = []
            
            # Use parallel_bulk which yields results
            for success, info in parallel_bulk(
                self.es,
                actions,
                raise_on_error=False,
                raise_on_exception=False,
                chunk_size=100
            ):
                if success:
                    success_count += 1
                else:
                    failed_list.append(info)
                    # Log first few errors for debugging
                    if len(failed_list) <= 5:
                        logger.error(f"Failed to index document: {info}")
            
            failed_count = len(failed_list)
            
            logger.info(f"✅ Bulk indexing complete: {success_count} successful, {failed_count} failed")
            
            return {
                'success': success_count,
                'failed': failed_count,
                'skipped': dedup_count
            }
            
        except Exception as e:
            logger.error(f"Error during bulk indexing: {str(e)}", exc_info=True)
            return {'success': 0, 'failed': len(unique_articles), 'skipped': dedup_count}
    
    def get_article_count(self) -> int:
        """
        Get total number of articles in the index
        
        Returns:
            Article count
        """
        try:
            count = self.es.count(index=self.index_name)
            return count['count']
        except Exception as e:
            logger.error(f"Error getting article count: {str(e)}")
            return 0
    
    def get_sentiment_stats(self) -> Dict:
        """
        Get sentiment statistics from indexed articles
        
        Returns:
            Dictionary with sentiment counts
        """
        try:
            # Query for articles with sentiment available
            response = self.es.search(
                index=self.index_name,
                body={
                    "size": 0,
                    "aggs": {
                        "sentiment_available_count": {
                            "filter": {
                                "term": {"sentiment_available": True}
                            }
                        },
                        "sentiment_distribution": {
                            "terms": {
                                "field": "sentiment",
                                "size": 10
                            }
                        }
                    }
                }
            )
            
            total = self.get_article_count()
            with_sentiment = response['aggregations']['sentiment_available_count']['doc_count']
            sentiment_buckets = response['aggregations']['sentiment_distribution']['buckets']
            
            distribution = {}
            for bucket in sentiment_buckets:
                distribution[bucket['key']] = bucket['doc_count']
            
            return {
                'total_articles': total,
                'with_sentiment': with_sentiment,
                'without_sentiment': total - with_sentiment,
                'distribution': distribution
            }
            
        except Exception as e:
            logger.error(f"Error getting sentiment stats: {str(e)}")
            return {}
    
    def search_articles(self, query: str, size: int = 10) -> List[Dict]:
        """
        Search articles in the index
        
        Args:
            query: Search query
            size: Number of results to return
            
        Returns:
            List of matching articles
        """
        try:
            response = self.es.search(
                index=self.index_name,
                body={
                    "query": {
                        "multi_match": {
                            "query": query,
                            "fields": ["title^3", "description^2", "content"]
                        }
                    },
                    "size": size
                }
            )
            
            hits = response['hits']['hits']
            articles = [hit['_source'] for hit in hits]
            return articles
            
        except Exception as e:
            logger.error(f"Error searching articles: {str(e)}")
            return []


if __name__ == "__main__":
    # Test the indexer
    indexer = NewsIndexer()
    print(f"Connected to index: {indexer.index_name}")
    print(f"Total articles: {indexer.get_article_count()}")
    
    # Get sentiment stats
    sentiment_stats = indexer.get_sentiment_stats()
    if sentiment_stats:
        print(f"\nSentiment Statistics:")
        print(f"  Total: {sentiment_stats['total_articles']}")
        print(f"  With sentiment: {sentiment_stats['with_sentiment']}")
        print(f"  Without sentiment: {sentiment_stats['without_sentiment']}")
        print(f"  Distribution: {sentiment_stats['distribution']}")