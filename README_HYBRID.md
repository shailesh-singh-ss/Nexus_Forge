# Nexus Forge: AI-Powered Collaborative World-Building Environment

A sophisticated platform that combines **PostgreSQL** for user management with **Neo4j** knowledge graphs for world-building data, orchestrated by multi-agent AI systems for intelligent content generation.

## 🏗️ Architecture

### Hybrid Database System

- **PostgreSQL**: User authentication, world metadata, collaboration management
- **Neo4j**: Knowledge graph for world entities, relationships, and complex queries
- **Multi-Agent AI**: Specialized agents for different world-building tasks

### Key Benefits

- **Optimized Data Storage**: Each database handles what it does best
- **Scalable Architecture**: Independent scaling of user data vs. world content
- **Rich Relationships**: Neo4j enables complex world entity relationships
- **Production Ready**: Proper authentication, permissions, and session management

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Neo4j 5.0+
- UV package manager

### Installation

1. **Clone the repository**

```bash
git clone <repository-url>
cd Nexus_Forge
```

2. **Install dependencies with UV**

```bash
uv install
```

3. **Set up environment variables**

```bash
cp .env.example .env
# Edit .env with your database credentials
```

Required environment variables:

```env
# PostgreSQL Configuration
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=nexus_forge
POSTGRES_USER=your_username
POSTGRES_PASSWORD=your_password

# Neo4j Configuration
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_neo4j_password

# Security
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30
SESSION_EXPIRE_DAYS=7
```

4. **Initialize the database**

```bash
uv run python scripts/init_db.py
```

5. **Start the development server**

```bash
uv run python main.py
```

The API will be available at:

- **Application**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 📊 Database Schema

### PostgreSQL Tables

- **users**: User accounts and authentication
- **worlds**: World metadata and ownership
- **world_collaborators**: Collaboration permissions
- **user_sessions**: Authentication session management
- **worldbuilding_sessions**: Activity tracking
- **generated_content**: AI-generated content history
- **audit_logs**: System audit trail

### Neo4j Graph Schema

- **Entities**: Characters, locations, objects, concepts
- **Relationships**: Complex interconnections between world elements
- **Properties**: Rich metadata for each node and relationship

## 🔐 Authentication

The system uses JWT-based authentication with secure session management:

### Register a new user

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "worldbuilder",
    "email": "user@example.com",
    "password": "securepassword",
    "full_name": "World Builder"
  }'
```

### Login

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "worldbuilder",
    "password": "securepassword"
  }'
```

## 🛠️ Development

### Project Structure

```
nexus_forge/
├── database/           # SQLAlchemy models, schemas, repositories
│   ├── models.py      # PostgreSQL table definitions
│   ├── schemas.py     # Pydantic API schemas
│   ├── repositories.py # Database operations
│   └── connection.py  # Database connection management
├── backend/
│   ├── services/      # Business logic services
│   ├── routes/        # FastAPI route handlers
│   └── main.py        # FastAPI application
├── knowledge_graph/   # Neo4j integration
├── agents/           # Multi-agent AI system
└── config.py         # Configuration management
```

### Running Tests

```bash
uv run pytest
```

### Code Quality

```bash
# Type checking
uv run mypy nexus_forge/

# Linting
uv run ruff check nexus_forge/

# Formatting
uv run ruff format nexus_forge/
```

## 🤖 AI Agents

The multi-agent system includes specialized agents for:

- **Character Agent**: Creating and developing characters
- **Location Agent**: Designing places and environments
- **Plot Agent**: Developing storylines and narratives
- **Lore Agent**: Managing world history and mythology
- **Relationship Agent**: Defining connections between entities
- **Image Agent**: Generating visual content

## 🌐 API Endpoints

### Authentication

- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - User login
- `POST /api/auth/refresh` - Refresh access token
- `POST /api/auth/logout` - User logout
- `GET /api/auth/me` - Get current user info

### System

- `GET /` - System information
- `GET /health` - Health check (PostgreSQL + Neo4j)

_Additional endpoints for world-building, collaboration, and AI agents will be added as development progresses._

## 📈 Monitoring

The system provides comprehensive health monitoring:

- PostgreSQL connection status
- Neo4j connection status
- Session management
- API response times
- Error tracking

## 🔧 Configuration

Key configuration options in `config.py`:

- Database connection settings
- JWT token configuration
- CORS policies
- Logging configuration
- Environment-specific settings

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Run quality checks
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:

- Check the API documentation at `/docs`
- Review the health endpoint at `/health`
- Examine logs for debugging information

---

**Nexus Forge** - Where imagination meets intelligent technology for collaborative world-building.
