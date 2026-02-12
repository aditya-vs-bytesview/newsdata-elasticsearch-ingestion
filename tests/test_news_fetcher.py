"""
Tests for news fetcher module
"""

import pytest
from unittest.mock import patch, Mock
from src.news_fetcher import NewsFetcher


@pytest.fixture
def mock_api_response():
    """Mock newsdata.io API response"""
    return {
        'status': 'success',
        'results': [
            {
                'title': 'Test Article 1',
                'description': 'Test description 1',
                'link': 'https://example.com/article1',
                'source_id': 'test-source',
                'pubDate': '2024-02-10 12:00:00',
                'category': ['technology'],
                'country': ['us']
            },
            {
                'title': 'Test Article 2',
                'description': 'Test description 2',
                'link': 'https://example.com/article2',
                'source_id': 'test-source',
                'pubDate': '2024-02-10 13:00:00',
                'category': ['business'],
                'country': ['us']
            }
        ]
    }


def test_news_fetcher_initialization():
    """Test NewsFetcher initialization"""
    with patch.dict('os.environ', {'NEWSDATA_API_KEY': 'test-key'}):
        fetcher = NewsFetcher(api_key='test-key')
        assert fetcher.api_key == 'test-key'


def test_news_fetcher_requires_api_key():
    """Test that NewsFetcher requires API key"""
    with patch.dict('os.environ', {}, clear=True):
        with pytest.raises(ValueError, match='API key is required'):
            NewsFetcher()


@patch('src.news_fetcher.requests.get')
def test_fetch_news_success(mock_get, mock_api_response):
    """Test successful news fetching"""
    mock_response = Mock()
    mock_response.json.return_value = mock_api_response
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response
    
    fetcher = NewsFetcher(api_key='test-key')
    articles = fetcher.fetch_news(query='technology', country='us')
    
    assert len(articles) == 2
    assert articles[0]['title'] == 'Test Article 1'
    assert articles[0]['search_query'] == 'technology'


@patch('src.news_fetcher.requests.get')
def test_fetch_news_api_error(mock_get):
    """Test handling of API errors"""
    mock_response = Mock()
    mock_response.json.return_value = {'status': 'error', 'results': []}
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response
    
    fetcher = NewsFetcher(api_key='test-key')
    articles = fetcher.fetch_news(query='technology')
    
    assert len(articles) == 0


@patch('src.news_fetcher.requests.get')
def test_fetch_multiple_queries(mock_get, mock_api_response):
    """Test fetching multiple queries"""
    mock_response = Mock()
    mock_response.json.return_value = mock_api_response
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response
    
    fetcher = NewsFetcher(api_key='test-key')
    articles = fetcher.fetch_multiple_queries(
        queries=['ai', 'blockchain'],
        country='us'
    )
    
    assert len(articles) == 4  # 2 articles × 2 queries
