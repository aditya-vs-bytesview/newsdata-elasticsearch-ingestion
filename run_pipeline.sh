#!/bin/bash
# Cron job script for News Elasticsearch Pipeline
# 
# Usage:
# 1. Make this script executable: chmod +x run_pipeline.sh
# 2. Add to crontab: crontab -e
# 3. Add line: 0 */6 * * * /path/to/run_pipeline.sh

# Set the project directory
PROJECT_DIR="/path/to/news-elasticsearch-pipeline"
cd "$PROJECT_DIR" || exit 1

# Activate virtual environment
source venv/bin/activate

# Run the pipeline
python scripts/fetch_news.py

# Deactivate virtual environment
deactivate

# Optional: Clean old logs (keep last 30 days)
find logs/ -name "*.log" -type f -mtime +30 -delete
