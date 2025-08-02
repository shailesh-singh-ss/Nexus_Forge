 # Nexus Forge 🌟

> **AI-Powered Collaborative World-Building Environment**

An advanced full-stack application that leverages multi-agent AI systems and knowledge graphs to help creative professionals build rich, consistent fictional worlds.

[![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green.svg)](https://fastapi.tiangolo.com)
[![Neo4j](https://img.shields.io/badge/Neo4j-5.15+-red.svg)](https://neo4j.com)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://docker.com)

## 🎯 Vision

Nexus Forge addresses a critical challenge in creative industries: maintaining consistency and depth in fictional worlds. Traditional world-building tools are either too simple (basic generators) or too complex (overwhelming databases). Nexus Forge provides an intelligent middle ground—an AI-powered creative partner that helps build deep, interconnected worlds while maintaining perfect consistency.

## 🚀 Key Features

### 🧠 Multi-Agent Intelligence

- **Orchestrator Agent**: Master planner using Plan-and-Execute pattern
- **Lore Master Agent**: Primary content creator using ReAct reasoning
- **Consistency Guardian**: Proactive contradiction detection and resolution
- **Character Architect**: Specialized character design and backstory creation
- **Visualizer Agent**: Multi-modal content generation (text-to-image)
- **User Interaction Agent**: Intelligent conversation management

### 📊 Knowledge Graph Backend

- **Neo4j-powered**: Stores world entities and relationships as first-class citizens
- **Canon-aware**: All AI agents query and update the centralized knowledge graph
- **Consistency validation**: Real-time relationship conflict detection
- **Rich querying**: Complex multi-hop relationship exploration

### 🎨 Creative Workflow

- **Natural language interface**: Describe what you want, the system handles the complexity
- **Interactive refinement**: AI asks clarifying questions and offers alternatives
- **Visual generation**: Concept art, character portraits, and location imagery
- **Collaborative editing**: Multi-user world development (roadmap)

## 🏗️ Architecture

```mermaid
graph TB
    A[Frontend - Next.js] --> B[Backend API - FastAPI]
    B --> C[Agentic Core - LangChain]
    C --> D[Knowledge Graph - Neo4j]
    C --> E[External APIs]
    E --> F[Image Generation]
    E --> G[Web Search]

    subgraph "Multi-Agent System"
        C --> H[Orchestrator]
        C --> I[Lore Master]
        C --> J[Consistency Guardian]
        C --> K[Character Architect]
        C --> L[Visualizer]
        C --> M[User Interaction]
    end
```

### Technology Stack

| Component      | Technology           | Purpose                                        |
| -------------- | -------------------- | ---------------------------------------------- |
| **Frontend**   | Next.js + React      | Responsive, server-rendered UI                 |
| **Backend**    | FastAPI + Python     | High-performance API with automatic validation |
| **Agents**     | LangChain            | Custom multi-agent orchestration               |
| **LLM**        | GPT-4 / Claude 3.5   | Core reasoning and content generation          |
| **Database**   | Neo4j AuraDB         | Graph-based world model storage                |
| **Images**     | Stable Diffusion API | AI-generated concept art                       |
| **Deployment** | Docker + Cloud       | Containerized, scalable deployment             |

## 📋 Installation

### Prerequisites

- Python 3.12+
- uv (package manager)
- Neo4j AuraDB instance or local Neo4j
- API keys for OpenAI/Anthropic and image generation

### Quick Start

1. **Clone the repository**

```bash
git clone https://github.com/yourusername/nexus-forge.git
cd nexus-forge
```

2. **Install dependencies**

```bash
uv sync
```

3. **Configure environment**

```bash
cp .env.example .env
# Edit .env with your API keys and database credentials
```

4. **Run the application**

```bash
uv run python main.py
```

5. **Access the application**

- API Documentation: http://localhost:8000/docs
- API Endpoints: http://localhost:8000/api/v1
- Health Check: http://localhost:8000/health

### Docker Deployment

```bash
# Build and run with Docker Compose
cd docker
docker-compose up --build

# The application will be available at http://localhost:8000
```

## 🎮 Usage Examples

### Creating Your First World

```bash
# Register a user
curl -X POST "http://localhost:8000/api/v1/auth/register" \
     -H "Content-Type: application/json" \
     -d '{"username": "worldbuilder", "email": "user@example.com", "password": "secure_password"}'

# Login to get token
curl -X POST "http://localhost:8000/api/v1/auth/login" \
     -H "Content-Type: application/json" \
     -d '{"username": "worldbuilder", "password": "secure_password"}'

# Create world content
curl -X POST "http://localhost:8000/api/v1/worldbuilding/create" \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"prompt": "Create a steampunk city powered by magical crystals"}'
```

### Advanced Workflows

**The "First Spark" Workflow**: Transform a simple concept into a rich world

- Input: "A world where magic and technology coexist"
- Output: Detailed magic system, historical events, key locations, concept art

**Consistency Validation**: Prevent narrative contradictions

- Before: "Create a character who can cast spells without magical energy"
- System: "⚠️ Conflicts with Law of Equivalent Exchange. Suggest alternatives?"
- After: Interactive resolution with multiple options

**Character Deep Dive**: Generate complex, interconnected characters

- Input: "A rogue with ties to the recent civil war"
- Output: Full backstory, relationships, stats, portrait, world connections

## 🧪 API Reference

### Core Endpoints

| Endpoint                                   | Method | Description                   |
| ------------------------------------------ | ------ | ----------------------------- |
| `/api/v1/worldbuilding/create`             | POST   | Main world-building interface |
| `/api/v1/worldbuilding/consistency-check`  | POST   | Validate proposed changes     |
| `/api/v1/worldbuilding/generate-character` | POST   | Create detailed characters    |
| `/api/v1/worldbuilding/generate-image`     | POST   | Generate visual content       |
| `/api/v1/kg/summary`                       | GET    | Knowledge graph overview      |
| `/api/v1/kg/query`                         | POST   | Execute custom Cypher queries |

### Knowledge Graph Schema

```cypher
// Core node types
(:Character {name, species, backstory, abilities, status})
(:Faction {name, ideology, leader, territory})
(:Location {name, description, coordinates, climate})
(:Event {name, date, description, outcome})
(:Item {name, description, powers, origin})
(:Concept {name, rules, limitations})

// Relationship types
-[:MEMBER_OF {rank, join_date}]->
-[:ALLIED_WITH {treaty_date, strength}]->
-[:ENEMY_OF {conflict_start_date}]->
-[:LOCATED_IN {since_date}]->
-[:PARTICIPATED_IN {role}]->
-[:POSSESSES {acquisition_method}]->
-[:DERIVED_FROM {description}]->
```

## 🔬 The Innovation: Consistency-Aware AI

Traditional AI suffers from inconsistency and hallucination. Nexus Forge solves this through:

1. **Centralized Canon**: All world facts stored in a queryable knowledge graph
2. **Agent Validation**: Every change validated against existing lore before commitment
3. **Conflict Resolution**: Interactive handling of contradictions with user guidance
4. **Contextual Generation**: AI agents always query the knowledge graph before creating content

**Example Consistency Check**:

```python
# User wants to create: "Wizard who creates matter from nothing"
# System queries knowledge graph for magic rules
# Finds: "Law of Equivalent Exchange - magic requires material components"
# Response: "Conflict detected. Suggested resolutions: [1] Modify ability [2] Make exception [3] Retcon rule"
```

## 📊 Evaluation Framework

### Automated Metrics

- **Uptime & Performance**: API response times, error rates
- **Graph Integrity**: Orphaned nodes, relationship validation
- **Agent Coordination**: Task completion rates, reasoning chain quality

### Human-in-the-Loop

- **Thumbs up/down** on generated content
- **Likert scale ratings** for coherence, consistency, creativity, relevance
- **User study results** comparing to existing tools

### Portfolio Metrics

```
✅ Multi-agent system with 6 specialized agents
✅ Knowledge graph with 100+ interconnected entities
✅ Real-time consistency validation
✅ Full-stack deployment with Docker
✅ Comprehensive test coverage
✅ Professional documentation
```

## 🛣️ Roadmap

### Phase 1: Foundation ✅

- [x] Knowledge graph backend
- [x] Core agentic system
- [x] FastAPI backend
- [x] Basic consistency checking

### Phase 2: Enhancement 🚧

- [ ] Next.js frontend
- [ ] Advanced image generation
- [ ] Web search integration
- [ ] User session management

### Phase 3: Scale 📋

- [ ] Multi-user collaboration
- [ ] Dynamic event simulation
- [ ] Game engine export
- [ ] Advanced visualization

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **LangChain**: For providing the agent orchestration framework
- **Neo4j**: For the powerful graph database platform
- **FastAPI**: For the high-performance web framework
- **OpenAI/Anthropic**: For the foundational language models

## 📞 Contact

- **Project Lead**: [Your Name](mailto:your.email@example.com)
- **Documentation**: [GitHub Pages](https://yourusername.github.io/nexus-forge)
- **Issues**: [GitHub Issues](https://github.com/yourusername/nexus-forge/issues)

---

**Built with ❤️ for the creative community**

_"Every great story begins with a single spark of imagination. Nexus Forge transforms that spark into entire worlds."_
