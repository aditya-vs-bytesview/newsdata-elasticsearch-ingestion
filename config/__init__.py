"""
Configuration package for News Elasticsearch Pipeline
"""

from .settings import *
from .elasticsearch import get_elasticsearch_client

__all__ = ['get_elasticsearch_client']
