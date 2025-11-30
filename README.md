# DBMigration: Intelligent Oracle to PostgreSQL Migration System

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A production-ready multi-agentic AI system for intelligent Oracle to PostgreSQL database migration, powered by **Google ADK** and **Vertex AI**.

## 🌟 Features

- **🤖 Multi-Agent Architecture**: Specialized AI agents for schema, data, validation, and query conversion
- **🧠 Natural Language Interface**: Describe migrations in plain English
- **💬 Interactive Chatbot UI**: Streamlit-based conversational interface
- **⌨️ Powerful CLI**: Command-line tools with interactive wizard mode
- **✅ Automated Validation**: Comprehensive quality assurance checks
- **🔄 Batch Processing**: Efficient data migration with configurable batch sizes
- **📊 Real-time Progress**: Live updates and detailed logging
- **☁️ Vertex AI Ready**: Deploy to Google Cloud for enterprise scale

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    User Interfaces                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  Chatbot UI  │  │ Interactive  │  │  Direct CLI  │     │
│  │  (Streamlit) │  │     CLI      │  │   Commands   │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│              Natural Language Planner (Gemini)              │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│                     Agent Router                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│  │  Schema  │  │   Data   │  │Validation│  │  Query   │  │
│  │  Agent   │  │  Agent   │  │  Agent   │  │  Agent   │  │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘  │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│                  Migration Engine                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Database   │  │    Schema    │  │     Data     │     │
│  │  Connector   │  │  Converter   │  │   Migrator   │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│              Oracle DB  →  PostgreSQL DB                    │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- Oracle Instant Client
- Google Cloud account with Vertex AI enabled
- Gemini API key

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd AgenticDataHarbor
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Configure Google Cloud credentials**
   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS="path/to/service-account-key.json"
   export GEMINI_API_KEY="your-gemini-api-key"
   ```

### Running the Chatbot UI

```bash
streamlit run frontend/chat_ui.py
```

Navigate to `http://localhost:8501` and start migrating!

### Using the CLI

**Interactive Mode:**
```bash
python cli/migrate.py --interactive
```

**Direct Migration:**
```bash
python cli/migrate.py migrate --source oracle --target postgres --validate
```

**Query Conversion:**
```bash
python cli/migrate.py convert-query "SELECT ROWNUM, TO_CHAR(order_date, 'YYYY-MM-DD') FROM orders WHERE ROWNUM <= 10" --explain
```

**Validation Only:**
```bash
python cli/migrate.py validate
```

## 📖 Usage Examples

### Example 1: Full Migration via Chatbot

1. Open the chatbot UI
2. Enter: "Migrate all tables from Oracle to PostgreSQL and validate the results"
3. Review the generated plan
4. Click "Approve & Run"
5. Monitor progress and view results

### Example 2: Schema-Only Migration via CLI

```bash
python cli/migrate.py migrate --schema-only --schema MYSCHEMA
```

### Example 3: Query Conversion

```bash
python cli/migrate.py convert-query "SELECT * FROM orders WHERE ROWNUM <= 100"
```

Output:
```sql
SELECT * FROM orders LIMIT 100
```

## 🔧 Configuration

Edit `config/config.yaml` to customize:

- Agent settings (models, temperature, instructions)
- Database connections
- Migration parameters (batch size, workers)
- Logging configuration
- Feature flags

## 🧪 Testing

Run tests with pytest:

```bash
# Unit tests
pytest tests/unit/ -v

# Integration tests (requires Docker)
docker-compose up -d
pytest tests/integration/ -v

# With coverage
pytest --cov=src --cov-report=html
```

## 🐳 Docker Deployment

### Development Environment

```bash
docker-compose up -d
```

This starts:
- Oracle XE database
- PostgreSQL database
- Application container

### Production Deployment to Vertex AI

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for detailed instructions.

## 📚 Documentation

- [Setup Guide](docs/SETUP.md) - Detailed installation and configuration
- [Architecture](docs/ARCHITECTURE.md) - System design and components
- [API Reference](docs/API.md) - Agent interfaces and CLI commands
- [Deployment Guide](docs/DEPLOYMENT.md) - Vertex AI deployment instructions

## 🤝 Contributing

Contributions are welcome! Please read our contributing guidelines before submitting PRs.

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built with [Google ADK](https://github.com/google/adk)
- Powered by [Google Gemini](https://ai.google.dev/)
- Deployed on [Vertex AI](https://cloud.google.com/vertex-ai)

## 📧 Support

For issues and questions:
- Open an issue on GitHub
- Check the [documentation](docs/)
- Contact the development team

---

**Made with ❤️ using Google ADK and Vertex AI**
