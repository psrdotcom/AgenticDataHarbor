# System Architecture

## Overview

DBMigration is a multi-agentic AI system designed for intelligent Oracle to PostgreSQL database migration. The system leverages Google's Agent Development Kit (ADK) and Vertex AI to provide automated, intelligent migration capabilities.

## Core Components

### 1. User Interface Layer

#### Streamlit Chatbot UI (`frontend/chat_ui.py`)
- Conversational interface for natural language requests
- Real-time plan visualization
- Approval workflow
- Progress tracking
- Results display

#### CLI Interface (`cli/migrate.py`)
- Interactive wizard mode
- Direct command execution
- Rich terminal UI with progress bars
- Batch operations

### 2. Natural Language Processing

#### NaturalLanguagePlanner (`src/nlp/natural_language_planner.py`)
- Powered by Gemini Pro
- Converts natural language to structured migration plans
- Generates task sequences
- Provides CLI command equivalents

### 3. Agent System

#### BaseAgent (`src/agents/base_agent.py`)
- Abstract base class for all agents
- Gemini model integration
- Function calling support
- Conversation management
- Error handling

#### Specialized Agents

**SchemaAgent** (`src/agents/schema_agent.py`)
- Schema analysis and migration
- DDL conversion
- Constraint handling
- Index migration

**DataAgent** (`src/agents/data_agent.py`)
- Batch data transfer
- Progress tracking
- Error recovery
- Memory-efficient streaming

**ValidationAgent** (`src/agents/validation_agent.py`)
- Row count validation
- Schema structure comparison
- Sample data verification
- Quality assessment

**QueryAgent** (`src/agents/query_agent.py`)
- SQL query conversion
- Dialect translation
- Optimization suggestions

#### AgentRouter (`src/agents/agent_router.py`)
- Intelligent task routing
- Workflow orchestration
- Parallel execution
- Result aggregation

### 4. Migration Engine

#### DatabaseConnector (`src/migration/db_connector.py`)
- Oracle and PostgreSQL connections
- Connection pooling
- Transaction management
- Metadata extraction

#### TypeMapper (`src/migration/type_mapper.py`)
- Oracle to PostgreSQL type conversion
- Precision and scale handling
- Custom mappings

#### SchemaConverter (`src/migration/schema_converter.py`)
- DDL parsing and conversion
- Constraint translation
- Index conversion
- Sequence handling

#### DataMigrator (`src/migration/data_migrator.py`)
- Batch processing
- Configurable batch sizes
- Error handling
- Progress reporting

### 5. Configuration Management

#### ConfigLoader (`src/config/config_loader.py`)
- YAML configuration parsing
- Environment variable substitution
- Pydantic models for type safety
- Centralized configuration access

## Data Flow

```
User Request (Natural Language or CLI)
    ↓
NaturalLanguagePlanner
    ↓
MigrationPlan (structured tasks)
    ↓
AgentRouter
    ↓
Specialized Agents (Schema/Data/Validation/Query)
    ↓
Migration Engine (Connectors, Converters, Migrators)
    ↓
Database Operations (Oracle → PostgreSQL)
    ↓
Results & Validation
```

## Agent Communication

Agents communicate through:
1. **Task Dictionary**: Structured task definitions
2. **Result Dictionary**: Standardized result format
3. **Function Calling**: Gemini function calling for tool use
4. **Conversation History**: Maintained for context

## Technology Stack

### Core Technologies
- **Python 3.10+**: Primary language
- **Google ADK**: Agent framework
- **Gemini Pro**: LLM for intelligence
- **Vertex AI**: Enterprise deployment

### Database
- **cx_Oracle**: Oracle database driver
- **psycopg2**: PostgreSQL database driver

### UI/UX
- **Streamlit**: Web UI framework
- **Click**: CLI framework
- **Rich**: Terminal UI enhancements

### Data & Configuration
- **Pydantic**: Data validation
- **PyYAML**: Configuration management
- **python-dotenv**: Environment variables

### Deployment
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration
- **Google Cloud Build**: CI/CD

## Design Principles

### 1. Modularity
- Each agent is independent and replaceable
- Clear separation of concerns
- Pluggable architecture

### 2. Intelligence
- LLM-powered decision making
- Adaptive task routing
- Context-aware processing

### 3. Reliability
- Comprehensive error handling
- Retry logic with exponential backoff
- Transaction management
- Validation at multiple levels

### 4. Scalability
- Batch processing for large datasets
- Configurable parallelism
- Memory-efficient streaming
- Vertex AI deployment ready

### 5. Transparency
- Detailed logging
- Progress tracking
- Explainable decisions
- CLI command equivalents

## Security Considerations

- Credentials stored in environment variables
- Google Cloud IAM for access control
- Encrypted connections to databases
- No hardcoded secrets
- Service account authentication

## Performance Optimization

- Connection pooling
- Batch processing
- Parallel execution where possible
- Efficient memory usage
- Configurable batch sizes

## Extension Points

The system can be extended through:
1. **New Agents**: Add specialized agents for new tasks
2. **Custom Tools**: Add tools to existing agents
3. **Type Mappings**: Extend type mapper for custom types
4. **Validation Rules**: Add custom validation checks
5. **UI Components**: Add new interfaces

## Future Enhancements

- Stored procedure conversion
- View migration
- Trigger migration
- Incremental migration
- Real-time CDC
- Multi-database support
- Advanced analytics
