"""
News fetcher module for newsdata.io API
"""

import time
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
        full_content: bool = False,
        size: Optional[int] = None,
        max_pages: int = 1,
        max_results: Optional[int] = None,
        page_delay: float = 0.5
    ) -> List[Dict]:
        """
        Fetch news articles from newsdata.io API, with optional pagination.

        Args:
            query: Search query/keywords
            category: News category (business, technology, sports, etc.)
            country: Country code (us, gb, in, etc.)
            language: Language code (default: en)
            page: Pagination token to start from (defaults to the first page)
            full_content: Whether to fetch full article content (requires paid plan)
            size: Articles per page to request (1-50, paid plans only; free plan
                returns a fixed page size and this is ignored by the API)
            max_pages: Maximum number of pages to fetch by following the API's
                ``nextPage`` token (default: 1, i.e. no pagination)
            max_results: Hard cap on the total number of articles to return.
                Defaults to ``settings.FETCH_LIMIT``. Pass 0 or None for no cap.
            page_delay: Seconds to wait between page requests to ease rate limits

        Returns:
            List of article dictionaries
        """
        if max_results is None:
            max_results = settings.FETCH_LIMIT

        all_articles: List[Dict] = []
        current_page = page
        pages_fetched = 0

        logger.info(
            f"Fetching news: query={query}, category={category}, "
            f"country={country}, max_pages={max_pages}, max_results={max_results}"
        )

        while pages_fetched < max_pages:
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
            if current_page:
                params['page'] = current_page
            if full_content:
                params['full_content'] = 1
            if size:
                params['size'] = size

            try:
                response = requests.get(self.base_url, params=params, timeout=30)
                response.raise_for_status()
                data = response.json()
            except requests.exceptions.RequestException as e:
                logger.error(f"Error fetching news (page {pages_fetched + 1}): {str(e)}")
                break

            if data.get('status') != 'success':
                logger.error(f"API returned error: {data}")
                break

            articles = data.get('results', [])

            # Add metadata about the search
            for article in articles:
                article['search_query'] = query
                article['search_category'] = category
                article['search_country'] = country

            all_articles.extend(articles)
            pages_fetched += 1
            logger.info(
                f"Page {pages_fetched}: fetched {len(articles)} articles "
                f"(total so far: {len(all_articles)})"
            )

            # Respect the overall result cap
            if max_results and len(all_articles) >= max_results:
                all_articles = all_articles[:max_results]
                break

            # Follow pagination token, if any pages remain
            current_page = data.get('nextPage')
            if not current_page or pages_fetched >= max_pages:
                break

            if page_delay:
                time.sleep(page_delay)

        logger.info(f"Successfully fetched {len(all_articles)} articles")
        return all_articles
    
    def fetch_multiple_queries(
        self,
        queries: List[str],
        category: Optional[str] = None,
        country: Optional[str] = None,
        language: str = 'en',
        size: Optional[int] = None,
        max_pages: int = 1
    ) -> List[Dict]:
        """
        Fetch news for multiple queries

        Args:
            queries: List of search queries
            category: News category
            country: Country code
            language: Language code
            size: Articles per page to request (paid plans only)
            max_pages: Maximum pages to fetch per query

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
                language=language,
                size=size,
                max_pages=max_pages
            )
            all_articles.extend(articles)
        
        logger.info(f"Total articles fetched: {len(all_articles)}")
        return all_articles
    
    def fetch_by_categories(
        self,
        categories: List[str],
        country: Optional[str] = None,
        language: str = 'en',
        size: Optional[int] = None,
        max_pages: int = 1
    ) -> List[Dict]:
        """
        Fetch news for multiple categories

        Args:
            categories: List of categories
            country: Country code
            language: Language code
            size: Articles per page to request (paid plans only)
            max_pages: Maximum pages to fetch per category

        Returns:
            Combined list of articles from all categories
        """
        all_articles = []

        for category in categories:
            logger.info(f"Fetching articles for category: {category}")
            articles = self.fetch_news(
                category=category,
                country=country,
                language=language,
                size=size,
                max_pages=max_pages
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
