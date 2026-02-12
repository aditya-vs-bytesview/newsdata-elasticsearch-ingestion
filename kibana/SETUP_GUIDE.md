# Kibana Dashboard Setup Guide

This guide will help you set up visualizations and dashboards in Kibana for your news analytics data.

## Prerequisites

- Elasticsearch index created and populated with news data
- Access to Kibana (usually included with Elastic Cloud)
- Articles indexed into the `news-articles` index

## Step 1: Create Data View

1. Log into Kibana
2. Go to **Stack Management** → **Data Views** (or **Index Patterns** in older versions)
3. Click **Create data view**
4. Configure:
   - **Name**: `News Articles`
   - **Index pattern**: `news-articles`
   - **Timestamp field**: `pubDate` or `indexed_at`
5. Click **Save data view**

## Step 2: Explore Your Data

1. Go to **Discover**
2. Select your **News Articles** data view
3. You should see your indexed articles
4. Try searching and filtering to familiarize yourself with the data

## Step 3: Create Visualizations

### Visualization 1: Articles Over Time (Line Chart)

1. Go to **Visualize Library** → **Create visualization**
2. Select **Line** chart
3. Choose **News Articles** data view
4. Configuration:
   - **Vertical axis**: Count
   - **Horizontal axis**: `pubDate` (Date Histogram, Auto interval)
5. **Save** as "Articles Timeline"

### Visualization 2: Category Distribution (Pie Chart)

1. Create new visualization → **Pie** chart
2. Configuration:
   - **Slice by**: `category.keyword` (Terms, Top 10)
   - **Metric**: Count
3. **Save** as "Category Distribution"

### Visualization 3: Sentiment Analysis (Bar Chart)

1. Create new visualization → **Bar** chart
2. Configuration:
   - **Vertical axis**: Count
   - **Horizontal axis**: `sentiment.keyword` (Terms)
3. Optional: Add colors (green for positive, red for negative, gray for neutral)
4. **Save** as "Sentiment Breakdown"

### Visualization 4: Top News Sources (Bar Chart)

1. Create new visualization → **Bar** chart (horizontal)
2. Configuration:
   - **Vertical axis**: `source_id.keyword` (Terms, Top 15)
   - **Horizontal axis**: Count
3. **Save** as "Top Sources"

### Visualization 5: Article Count by Country (Map)

1. Create new visualization → **Maps**
2. Add layer → **Choropleth**
3. Configuration:
   - **Statistics source**: `news-articles`
   - **Join field**: `country.keyword`
   - **Metric**: Count
4. **Save** as "Geographic Distribution"

### Visualization 6: Trending Keywords (Tag Cloud)

1. Create new visualization → **Tag cloud**
2. Configuration:
   - **Tags**: `keywords.keyword` (Terms, Top 50)
   - **Size**: Count
3. **Save** as "Trending Keywords"

### Visualization 7: Recent Headlines (Data Table)

1. Create new visualization → **Table**
2. Configuration:
   - **Metrics**: Count
   - **Rows**: 
     - `title.keyword` (Top 20)
     - `source_id.keyword`
     - `pubDate`
     - `sentiment.keyword`
3. **Save** as "Recent Headlines"

### Visualization 8: Sentiment Score Distribution (Histogram)

1. Create new visualization → **Histogram**
2. Configuration:
   - **Horizontal axis**: `sentiment_score` (Histogram, Interval 0.1)
   - **Vertical axis**: Count
3. **Save** as "Sentiment Score Distribution"

## Step 4: Create Dashboard

1. Go to **Dashboard** → **Create dashboard**
2. Click **Add from library**
3. Add all the visualizations you created:
   - Articles Timeline
   - Category Distribution
   - Sentiment Breakdown
   - Top Sources
   - Geographic Distribution
   - Trending Keywords
   - Recent Headlines
   - Sentiment Score Distribution

4. Arrange them in a layout:
   ```
   +------------------+------------------+
   |  Timeline (full width)             |
   +------------------+------------------+
   | Category | Sentiment | Sources     |
   +----------+-----------+-------------+
   | Geographic Distribution            |
   +------------------------------------+
   | Trending Keywords | Recent Headlines|
   +------------------+------------------+
   ```

5. **Save** dashboard as "News Analytics Dashboard"

## Step 5: Add Filters and Controls

1. Edit your dashboard
2. Click **Add filter** to add quick filters:
   - Date range filter (already present by default)
   - Category filter: `category.keyword`
   - Sentiment filter: `sentiment.keyword`
   - Country filter: `country.keyword`
   - Source filter: `source_id.keyword`

3. Click **Options** → **Use controls** to add dropdown filters for better UX

## Step 6: Set Up Refresh

1. In dashboard view, click the time picker
2. Set **Auto-refresh** (e.g., every 5 minutes)
3. This keeps your dashboard updated with new data

## Advanced Features

### Create Alerts

1. Go to **Stack Management** → **Rules and Connectors**
2. Create rule:
   - **Rule type**: Elasticsearch query
   - **Index**: `news-articles`
   - **Query**: Monitor for specific keywords or sentiment
   - **Actions**: Send email/Slack notification

### Create Canvas Report

1. Go to **Canvas**
2. Create a presentation-style report
3. Add your visualizations in a storytelling format
4. Export as PDF for reports

### Scheduled Reports

1. Go to **Stack Management** → **Reporting**
2. Schedule PDF/CSV exports of your dashboard
3. Email automatically to stakeholders

## Tips for Best Results

1. **Time Range**: Always check the time range picker (top right)
2. **Filters**: Use saved searches for commonly used filters
3. **Performance**: Limit visualizations to necessary data ranges
4. **Refresh**: Balance auto-refresh frequency with query performance
5. **Mobile**: Dashboards are responsive - test on mobile devices

## Troubleshooting

### No Data Showing

- Check if index exists: `GET news-articles/_count` in Dev Tools
- Verify data view matches index name
- Check time range includes your data dates

### Slow Performance

- Reduce time range
- Limit number of visualizations per dashboard
- Use more specific filters
- Consider using sampling for large datasets

### Visualizations Not Loading

- Check browser console for errors
- Verify field types match visualization requirements
- Ensure fields are mapped correctly in index

## Sample Queries (Dev Tools)

```json
# Get total article count
GET news-articles/_count

# Get recent articles
GET news-articles/_search
{
  "size": 10,
  "sort": [{"pubDate": "desc"}]
}

# Get sentiment breakdown
GET news-articles/_search
{
  "size": 0,
  "aggs": {
    "sentiment_breakdown": {
      "terms": {"field": "sentiment.keyword"}
    }
  }
}

# Get top sources
GET news-articles/_search
{
  "size": 0,
  "aggs": {
    "top_sources": {
      "terms": {"field": "source_id.keyword", "size": 10}
    }
  }
}
```

## Next Steps

1. Customize visualizations colors and labels
2. Create multiple dashboards for different audiences
3. Set up alerts for breaking news or specific topics
4. Integrate with other tools (Slack, Teams, etc.)
5. Schedule automated reports

Happy analyzing! 📊
