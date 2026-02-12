"""
Application settings and configuration
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# newsdata.io API Configuration
NEWSDATA_API_KEY = os.getenv('NEWSDATA_API_KEY', '')
NEWSDATA_API_URL = 'https://newsdata.io/api/1/latest'

# Elasticsearch Configuration
ELASTIC_CLOUD_ID = os.getenv('ELASTIC_CLOUD_ID', '')
ELASTIC_API_KEY = os.getenv('ELASTIC_API_KEY', '')
ELASTIC_ENDPOINT = os.getenv('ELASTIC_ENDPOINT', '')
ELASTIC_USERNAME = os.getenv('ELASTIC_USERNAME', 'elastic')
ELASTIC_PASSWORD = os.getenv('ELASTIC_PASSWORD', '')

# Application Settings
INDEX_NAME = os.getenv('INDEX_NAME', 'news-articles')
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
FETCH_LIMIT = int(os.getenv('FETCH_LIMIT', '100'))

# News Fetching Configuration
SEARCH_QUERIES = [
    'artificial intelligence',
    'machine learning',
    'technology',
    'business',
]

CATEGORIES = ['technology', 'business', 'science', 'top', 'sports']
COUNTRIES = ['us', 'gb', 'in']
LANGUAGES = ['en']

# Elasticsearch Index Mapping
# Note: sentiment fields are optional (only for paid newsdata.io plans)
INDEX_MAPPING = {
    "mappings": {
        "properties": {
            "article_id": {"type": "keyword"},
            "title": {
                "type": "text",
                "fields": {
                    "keyword": {"type": "keyword"}
                }
            },
            "description": {"type": "text"},
            "content": {"type": "text"},
            "link": {"type": "keyword"},
            "source_id": {"type": "keyword"},
            "source_name": {
                "type": "text",
                "fields": {
                    "keyword": {"type": "keyword"}
                }
            },
            "source_url": {"type": "keyword"},
            "source_icon": {"type": "keyword"},
            "creator": {"type": "keyword"},
            "video_url": {"type": "keyword"},
            "pubDate": {
                "type": "date",
                "format": "yyyy-MM-dd HH:mm:ss||strict_date_optional_time||epoch_millis"
            },
                        "image_url": {"type": "keyword"},
            "country": {"type": "keyword"},
            "category": {"type": "keyword"},
            "language": {"type": "keyword"},
            "keywords": {"type": "keyword"},
            "indexed_at": {"type": "date"},
            "search_query": {"type": "keyword"},
            
            # Sentiment fields (optional - only for paid plans)
            "sentiment_available": {"type": "boolean"},
            "sentiment": {
                "type": "keyword",
                "null_value": "not_available"  # Default value if missing
            },
            "sentiment_score": {"type": "float"},
            "sentiment_stats": {"type": "object", "enabled": False}  # Store as-is from API
        }
    },
}

# Logging Configuration
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        },
        'detailed': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
        }
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'level': LOG_LEVEL,
            'formatter': 'standard',
            'stream': 'ext://sys.stdout'
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'level': LOG_LEVEL,
            'formatter': 'detailed',
            'filename': 'logs/app.log',
            'maxBytes': 10485760,  # 10MB
            'backupCount': 5
        }
    },
    'loggers': {
        '': {  # Root logger
            'handlers': ['console', 'file'],
            'level': LOG_LEVEL,
            'propagate': True
        }
    }
}