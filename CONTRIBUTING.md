# Contributing to News Elasticsearch Pipeline

Thank you for considering contributing to this project! Here are some guidelines to help you get started.

## How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Your environment (Python version, OS, etc.)
- Relevant logs from `logs/app.log`

### Suggesting Enhancements

We welcome suggestions! Please create an issue describing:
- The enhancement you'd like to see
- Why it would be useful
- Any implementation ideas you have

### Pull Requests

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Make your changes**
4. **Test your changes**: Run tests with `pytest tests/`
5. **Commit with clear messages**: `git commit -m 'Add amazing feature'`
6. **Push to your fork**: `git push origin feature/amazing-feature`
7. **Open a Pull Request**

## Development Setup

```bash
# Clone your fork
git clone https://github.com/yourusername/news-elasticsearch-pipeline.git
cd news-elasticsearch-pipeline

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -e ".[dev]"

# Set up environment variables
cp .env.example .env
# Edit .env with your credentials
```

## Coding Standards

- Follow PEP 8 style guide
- Use meaningful variable and function names
- Add docstrings to functions and classes
- Write tests for new features
- Keep functions focused and modular

## Testing

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_news_fetcher.py
```

## Code Style

We use Black for code formatting:

```bash
# Format all Python files
black .

# Check without making changes
black --check .
```

## Areas for Contribution

We'd especially welcome contributions in these areas:

- Additional news sources integration
- More sophisticated sentiment analysis
- Enhanced deduplication algorithms
- Additional Kibana visualizations
- Performance optimizations
- Documentation improvements
- More comprehensive tests
- Support for other languages

## Questions?

Feel free to open an issue with the "question" label if you need help or clarification.

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Help others learn and grow
- Focus on what's best for the community

Thank you for contributing! 🎉
