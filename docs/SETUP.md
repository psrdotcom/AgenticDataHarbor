# Setup Guide

## Prerequisites

### 1. Python Environment
- Python 3.10 or higher
- pip package manager
- Virtual environment (recommended)

### 2. Oracle Instant Client

**macOS:**
```bash
# Download from Oracle website or use Homebrew
brew tap InstantClientTap/instantclient
brew install instantclient-basic
```

**Linux:**
```bash
# Download from Oracle
wget https://download.oracle.com/otn_software/linux/instantclient/instantclient-basiclite-linuxx64.zip
unzip instantclient-basiclite-linuxx64.zip
sudo mv instantclient_* /opt/oracle/
echo /opt/oracle/instantclient_* | sudo tee /etc/ld.so.conf.d/oracle-instantclient.conf
sudo ldconfig
```

**Windows:**
- Download Oracle Instant Client from Oracle website
- Extract to `C:\oracle\instantclient`
- Add to PATH environment variable

### 3. Google Cloud Setup

1. **Create Google Cloud Project**
   ```bash
   gcloud projects create your-project-id
   gcloud config set project your-project-id
   ```

2. **Enable APIs**
   ```bash
   gcloud services enable aiplatform.googleapis.com
   gcloud services enable generativelanguage.googleapis.com
   ```

3. **Create Service Account**
   ```bash
   gcloud iam service-accounts create dbmigration-sa
   gcloud projects add-iam-policy-binding your-project-id \
     --member="serviceAccount:dbmigration-sa@your-project-id.iam.gserviceaccount.com" \
     --role="roles/aiplatform.user"
   ```

4. **Download Credentials**
   ```bash
   gcloud iam service-accounts keys create credentials.json \
     --iam-account=dbmigration-sa@your-project-id.iam.gserviceaccount.com
   ```

5. **Get Gemini API Key**
   - Visit https://ai.google.dev/
   - Create API key
   - Save for later use

## Installation

### 1. Clone Repository
```bash
git clone <repository-url>
cd AgenticDataHarbor
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment

Copy the example environment file:
```bash
cp .env.example .env
```

Edit `.env` with your configuration:
```bash
# Google Cloud
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_REGION=us-central1
GOOGLE_APPLICATION_CREDENTIALS=/path/to/credentials.json
GEMINI_API_KEY=your-gemini-api-key

# Oracle Database
ORACLE_HOST=localhost
ORACLE_PORT=1521
ORACLE_SERVICE_NAME=XE
ORACLE_USER=system
ORACLE_PASSWORD=oracle

# PostgreSQL Database
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=migrated_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
```

## Database Setup

### Option 1: Docker (Recommended)

```bash
docker-compose up -d
```

This starts Oracle XE and PostgreSQL databases.

### Option 2: Manual Setup

**Oracle:**
- Install Oracle Database XE
- Create user and grant permissions
- Load sample schema: `sqlplus system/oracle @tests/sample_data/create_oracle_schema.sql`

**PostgreSQL:**
- Install PostgreSQL
- Create database: `createdb migrated_db`

## Verification

### Test Database Connections

```bash
# Test Oracle
python -c "import cx_Oracle; print('Oracle client OK')"

# Test PostgreSQL
python -c "import psycopg2; print('PostgreSQL client OK')"
```

### Test Gemini API

```bash
python -c "import google.generativeai as genai; genai.configure(api_key='your-key'); print('Gemini API OK')"
```

### Run Application

**Chatbot UI:**
```bash
streamlit run frontend/chat_ui.py
```

**CLI:**
```bash
python cli/migrate.py --help
```

## Troubleshooting

### Oracle Instant Client Issues

**Error: "DPI-1047: Cannot locate a 64-bit Oracle Client library"**
- Ensure Oracle Instant Client is installed
- Check LD_LIBRARY_PATH (Linux/Mac) or PATH (Windows)
- Verify architecture matches (64-bit)

### Gemini API Issues

**Error: "API key not found"**
- Set GEMINI_API_KEY environment variable
- Verify API key is valid
- Check API quotas

### Database Connection Issues

**Error: "ORA-12541: TNS:no listener"**
- Verify Oracle database is running
- Check host and port configuration
- Test with sqlplus

**Error: "FATAL: password authentication failed"**
- Verify PostgreSQL credentials
- Check pg_hba.conf for authentication settings

## Next Steps

- Read [Architecture Documentation](ARCHITECTURE.md)
- Review [API Reference](API.md)
- See [Deployment Guide](DEPLOYMENT.md) for production deployment
