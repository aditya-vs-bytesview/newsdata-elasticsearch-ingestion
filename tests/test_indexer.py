"""
Tests for indexer module
"""

import pytest
from unittest.mock import Mock, patch
from src.indexer import NewsIndexer


@pytest.fixture
def mock_es_client():
    """Mock Elasticsearch client"""
    es = Mock()
    es.indices.exists.return_value = True
    es.indices.create.return_value = {'acknowledged': True}
    es.indices.delete.return_value = {'acknowledged': True}
    es.index.return_value = {'result': 'created'}
    es.count.return_value = {'count': 100}
    return es


@pytest.fixture
def sample_article():
    """Sample article for testing"""
    return {
        'title': 'Test Article',
        'description': 'Test description',
        'link': 'https://example.com/article',
        'source_id': 'test-source',
        'pubDate': '2024-02-10 12:00:00',
        'category': ['technology'],
        'country': ['us'],
        'sentiment': 'positive',
        'sentiment_score': 0.5
    }


def test_indexer_initialization(mock_es_client):
    """Test NewsIndexer initialization"""
    indexer = NewsIndexer(es_client=mock_es_client, index_name='test-index')
    assert indexer.index_name == 'test-index'
    assert indexer.es == mock_es_client


def test_create_index(mock_es_client):
    """Test index creation"""
    mock_es_client.indices.exists.return_value = False
    
    indexer = NewsIndexer(es_client=mock_es_client)
    result = indexer.create_index()
    
    assert result is True
    mock_es_client.indices.create.assert_called_once()


def test_delete_index(mock_es_client):
    """Test index deletion"""
    indexer = NewsIndexer(es_client=mock_es_client)
    result = indexer.delete_index()
    
    assert result is True
    mock_es_client.indices.delete.assert_called_once()


def test_prepare_document(mock_es_client, sample_article):
    """Test document preparation"""
    indexer = NewsIndexer(es_client=mock_es_client)
    doc = indexer.prepare_document(sample_article)
    
    assert 'article_id' in doc
    assert doc['title'] == 'Test Article'
    assert doc['sentiment'] == 'positive'
    assert 'indexed_at' in doc


def test_index_article(mock_es_client, sample_article):
    """Test indexing single article"""
    indexer = NewsIndexer(es_client=mock_es_client)
    result = indexer.index_article(sample_article)
    
    assert result is True
    mock_es_client.index.assert_called_once()


def test_get_article_count(mock_es_client):
    """Test getting article count"""
    indexer = NewsIndexer(es_client=mock_es_client)
    count = indexer.get_article_count()
    
    assert count == 100
