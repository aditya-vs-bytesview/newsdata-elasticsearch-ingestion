# Getting Started Guide

Complete step-by-step guide to set up and run the News Elasticsearch Pipeline.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Running the Pipeline](#running-the-pipeline)
5. [Viewing Results](#viewing-results)
6. [Scheduling](#scheduling)
7. [Troubleshooting](#troubleshooting)

## Prerequisites

### 1. Python Environment

Ensure you have Python 3.8 or higher installed:

```bash
python --version
# Should show Python 3.8.0 or higher
```

### 2. newsdata.io API Key

1. Visit [newsdata.io](https://newsdata.io/)
2. Sign up for a free account
3. Navigate to your dashboard
4. Copy your API key
5. Free tier includes 200 requests per day

### 3. Elasticsearch Serverless

#### Option A: Elastic Cloud (Recommended)

1. Visit [Elastic Cloud](https://cloud.elastic.co/)
2. Sign up for free trial (14 days, no credit card required)
3. Create a deployment:
   - Click "Create deployment"
   - Choose "Elasticsearch" service
   - Select serverless option
   - Note down the Cloud ID
4. Create API key:
   - Go to deployment settings
   - Navigate to "API keys"
   - Create new API key
   - Save the key securely (shown only once)

#### Option B: Self-hosted Elasticsearch

If using self-hosted:
1. Note your Elasticsearch endpoint URL
2. Note your username (usually 'elastic')
3. Note your password

## Installation

### 1. Clone or Download the Repository

```bash
git clone https://github.com/yourusername/news-elasticsearch-pipeline.git
cd news-elasticsearch-pipeline
```

Or download and extract the ZIP file.

### 2. Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- elasticsearch (8.11.0+)
- requests
- python-dotenv
- textblob
- python-json-logger
- pytest (for testing)

### 4. Download TextBlob Data

TextBlob requires additional data for sentiment analysis:

```bash
python -m textblob.download_corpora
```

## Configuration

### 1. Create Environment File

Copy the example environment file:

```bash
cp .env.example .env
```

### 2. Edit .env File

Open `.env` in your text editor and fill in your credentials:

#### For Elastic Cloud (Serverless):

```env
# newsdata.io API
NEWSDATA_API_KEY=your_actual_api_key_here

# Elasticsearch Serverless (Cloud ID method)
ELASTIC_CLOUD_ID=your_cloud_id_here
ELASTIC_API_KEY=your_elastic_api_key_here

# Application Settings
INDEX_NAME=news-articles
LOG_LEVEL=INFO
FETCH_LIMIT=100
```

#### For Self-hosted Elasticsearch:

```env
# newsdata.io API
NEWSDATA_API_KEY=your_actual_api_key_here

# Elasticsearch Self-hosted
ELASTIC_ENDPOINT=https://your-elasticsearch.com:9200
ELASTIC_USERNAME=elastic
ELASTIC_PASSWORD=your_password_here

# Application Settings
INDEX_NAME=news-articles
LOG_LEVEL=INFO
FETCH_LIMIT=100
```

### 3. Customize Settings (Optional)

Edit `config/settings.py` to customize what news to fetch:

```python
# Topics to search for
SEARCH_QUERIES = [
    'artificial intelligence',
    'cryptocurrency',
    'climate change',
    # Add your topics here
]

# Categories to fetch
CATEGORIES = ['technology', 'business', 'science', 'sports']

# Countries
COUNTRIES = ['us', 'gb', 'in']

# Languages
LANGUAGES = ['en']
```

## Running the Pipeline

### Step 1: Test Connection

First, verify your Elasticsearch connection:

```bash
python -c "from config.elasticsearch import test_connection; test_connection()"
```

You should see:
```
✅ Connection successful!
Elasticsearch version: 8.x.x
Cluster name: ...
```

### Step 2: Create Index

Run the setup script to create the Elasticsearch index:

```bash
python scripts/setup_index.py
```

Expected output:
```
================================================================================
NEWS ELASTICSEARCH PIPELINE - INDEX SETUP
================================================================================

1. Connecting to Elasticsearch...
✅ Connected successfully

2. Checking index: news-articles
✅ Index 'news-articles' does not exist yet

3. Creating index...
✅ Index created successfully

5. Verifying index...
✅ Index is ready with 17 fields

================================================================================
✅ SETUP COMPLETE!
================================================================================
```

### Step 3: Fetch and Index News

Run the main script to fetch news and index it:

```bash
python scripts/fetch_news.py
```

Expected output:
```
================================================================================
NEWS ELASTICSEARCH PIPELINE - FETCH & INDEX
================================================================================

1. Initializing components...
✅ Components initialized

2. Checking Elasticsearch index: news-articles
✅ Index exists

3. Fetching news articles...
   Queries: ['artificial intelligence', 'machine learning', 'technology', 'business']
   Categories: ['technology', 'business', 'science', 'top', 'sports']

   Fetching by search queries...
   - artificial intelligence: 15 articles
   - machine learning: 12 articles
   - technology: 20 articles
   - business: 18 articles

   Fetching by categories...
   - technology: 25 articles
   - business: 22 articles
   - science: 15 articles
   - top: 30 articles
   - sports: 18 articles

✅ Total articles fetched: 175

4. Article statistics:
   - Unique sources: 45
   - Categories: 5
   - Countries: 3

6. Indexing articles into Elasticsearch...

✅ Indexing complete:
   - Successfully indexed: 168
   - Duplicates skipped: 7
   - Failed: 0

📊 Total articles in index: 168

================================================================================
✅ PROCESS COMPLETE!
================================================================================
```

## Viewing Results

### 1. Access Kibana

For Elastic Cloud:
1. Go to your [Elastic Cloud Console](https://cloud.elastic.co/)
2. Click on your deployment
3. Click "Open Kibana"
4. Log in with your credentials

### 2. Create Data View

1. In Kibana, go to **Stack Management** → **Data Views**
2. Click **Create data view**
3. Enter:
   - **Name**: News Articles
   - **Index pattern**: news-articles
   - **Timestamp field**: pubDate
4. Click **Save**

### 3. Explore Data

1. Go to **Discover**
2. Select "News Articles" data view
3. You should see your articles
4. Try filtering by category, sentiment, source, etc.

### 4. Create Visualizations

Follow the detailed guide in `kibana/SETUP_GUIDE.md` to create:
- Timeline charts
- Pie charts for categories
- Sentiment analysis visualizations
- Top sources
- Geographic maps
- And more!

## Scheduling

### Option 1: Cron (Linux/macOS)

```bash
# Edit crontab
crontab -e

# Add this line to run every 6 hours
0 */6 * * * cd /path/to/news-elasticsearch-pipeline && /path/to/venv/bin/python scripts/fetch_news.py >> logs/cron.log 2>&1
```

### Option 2: Task Scheduler (Windows)

1. Open Task Scheduler
2. Click "Create Basic Task"
3. Name: "News Pipeline"
4. Trigger: Daily or Custom
5. Action: Start a program
   - Program: `C:\path\to\venv\Scripts\python.exe`
   - Arguments: `scripts\fetch_news.py`
   - Start in: `C:\path\to\news-elasticsearch-pipeline`
6. Finish

### Option 3: systemd Service (Linux)

Create `/etc/systemd/system/news-pipeline.timer`:

```ini
[Unit]
Description=News Pipeline Timer

[Timer]
OnCalendar=0/6:00:00
Persistent=true

[Install]
WantedBy=timers.target
```

Create `/etc/systemd/system/news-pipeline.service`:

```ini
[Unit]
Description=News Pipeline Service

[Service]
Type=oneshot
User=youruser
WorkingDirectory=/path/to/news-elasticsearch-pipeline
ExecStart=/path/to/venv/bin/python scripts/fetch_news.py
```

Enable and start:
```bash
sudo systemctl enable news-pipeline.timer
sudo systemctl start news-pipeline.timer
```

## Troubleshooting

### Issue: "newsdata.io API key is required"

**Solution**: Check your `.env` file has `NEWSDATA_API_KEY=your_key_here`

### Issue: "Unable to connect to Elasticsearch"

**Solutions**:
1. Verify credentials in `.env` file
2. Check if Elasticsearch is running
3. For Elastic Cloud, check if IP is whitelisted
4. Test connection: `python -c "from config.elasticsearch import test_connection; test_connection()"`

### Issue: "Index already exists" error

**Solution**: Delete and recreate:
```bash
python scripts/delete_index.py
python scripts/setup_index.py
```

### Issue: No articles fetched

**Solutions**:
1. Check API key is valid
2. Verify you haven't exceeded rate limits (200/day for free tier)
3. Try different search queries
4. Check logs: `cat logs/app.log`

### Issue: Sentiment analysis errors

**Solution**: Download TextBlob data:
```bash
python -m textblob.download_corpora
```

### Issue: Permission denied on logs directory

**Solution**: Create logs directory:
```bash
mkdir logs
```

### Checking Logs

All operations are logged to `logs/app.log`:

```bash
# View recent logs
tail -f logs/app.log

# Search for errors
grep ERROR logs/app.log

# View all logs
cat logs/app.log
```

## Next Steps

1. **Customize** topics in `config/settings.py`
2. **Create dashboards** in Kibana (see `kibana/SETUP_GUIDE.md`)
3. **Set up scheduling** to run automatically
4. **Set up alerts** in Kibana for specific keywords
5. **Export** dashboards and share with team

## Getting Help

- Check `README.md` for overview
- Read `kibana/SETUP_GUIDE.md` for visualization help
- Review logs in `logs/app.log`
- Open an issue on GitHub
- Check newsdata.io documentation
- Check Elasticsearch documentation

Happy news monitoring! 📰🚀
