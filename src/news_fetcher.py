"""
News fetcher module for newsdata.io API
"""

import requests
import logging
from typing import List, Dict, Optional
from config import settings

logger = logging.getLogger(__name__)


class NewsFetcher:
    """
    Client for fetching news from newsdata.io API
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize NewsFetcher
        
        Args:
            api_key: newsdata.io API key (optional, defaults to settings)
        """
        self.api_key = api_key or settings.NEWSDATA_API_KEY
        self.base_url = settings.NEWSDATA_API_URL
        
        if not self.api_key:
            raise ValueError("newsdata.io API key is required. Set NEWSDATA_API_KEY in .env file")
        
        logger.info("NewsFetcher initialized")
    
    def fetch_news(
        self,
        query: Optional[str] = None,
        category: Optional[str] = None,
        country: Optional[str] = None,
        language: str = 'en',
        page: Optional[str] = None,
        full_content: bool = False
    ) -> List[Dict]:
        """
        Fetch news articles from newsdata.io API
        
        Args:
            query: Search query/keywords
            category: News category (business, technology, sports, etc.)
            country: Country code (us, gb, in, etc.)
            language: Language code (default: en)
            page: Pagination token for next page
            full_content: Whether to fetch full article content (requires paid plan)
            
        Returns:
            List of article dictionaries
        """
        params = {
            'apikey': self.api_key,
            'language': language
        }
        
        if query:
            params['q'] = query
        if category:
            params['category'] = category
        if country:
            params['country'] = country
        if page:
            params['page'] = page
        if full_content:
            params['full_content'] = 1
        
        try:
            logger.info(f"Fetching news: query={query}, category={category}, country={country}")
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('status') == 'success':
                articles = data.get('results', [])
                logger.info(f"Successfully fetched {len(articles)} articles")
                
                # Add metadata about the search
                for article in articles:
                    article['search_query'] = query
                    article['search_category'] = category
                    article['search_country'] = country
                
                return articles
            else:
                logger.error(f"API returned error: {data}")
                return []
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching news: {str(e)}")
            return []
    
    def fetch_multiple_queries(
        self,
        queries: List[str],
        category: Optional[str] = None,
        country: Optional[str] = None,
        language: str = 'en'
    ) -> List[Dict]:
        """
        Fetch news for multiple queries
        
        Args:
            queries: List of search queries
            category: News category
            country: Country code
            language: Language code
            
        Returns:
            Combined list of articles from all queries
        """
        all_articles = []
        
        for query in queries:
            logger.info(f"Fetching articles for query: {query}")
            articles = self.fetch_news(
                query=query,
                category=category,
                country=country,
                language=language
            )
            all_articles.extend(articles)
        
        logger.info(f"Total articles fetched: {len(all_articles)}")
        return all_articles
    
    def fetch_by_categories(
        self,
        categories: List[str],
        country: Optional[str] = None,
        language: str = 'en'
    ) -> List[Dict]:
        """
        Fetch news for multiple categories
        
        Args:
            categories: List of categories
            country: Country code
            language: Language code
            
        Returns:
            Combined list of articles from all categories
        """
        all_articles = []
        
        for category in categories:
            logger.info(f"Fetching articles for category: {category}")
            articles = self.fetch_news(
                category=category,
                country=country,
                language=language
            )
            all_articles.extend(articles)
        
        logger.info(f"Total articles fetched: {len(all_articles)}")
        return all_articles


if __name__ == "__main__":
    # Test the fetcher
    fetcher = NewsFetcher()
    articles = fetcher.fetch_news(query='technology', country='us')
    print(f"Fetched {len(articles)} articles")
    
    if articles:
        print("\nFirst article:")
        print(f"Title: {articles[0].get('title')}")
        print(f"Source: {articles[0].get('source_id')}")
        print(f"Published: {articles[0].get('pubDate')}")
