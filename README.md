# N8N + Supabase + Cloudflare Tunnel RAG Chatbot Stack

Build an Agentic RAG (Retrieval-Augmented Generation) Chatbot with N8N, Google Drive, Supabase (PostgreSQL 16 + pgvector), and optional Cloudflare Tunnel for secure remote access.

## 🚀 What's New in This Version

- ✅ **Cloudflare Tunnel Integration** - Securely expose your local services to the internet
- ✅ **Comprehensive Environment Validation** - Prevents startup with insecure defaults
- ✅ **Health Checks** - Automatic service availability verification
- ✅ **Port Conflict Detection** - Warns about port conflicts before starting
- ✅ **Shell Script Wrappers** - Easy-to-use `n8n.sh` / `n8n.bat` commands
- ✅ **Security Hardening** - Removed all insecure defaults
- ✅ **Bug Fixes** - Fixed critical issues in exception handling and validation

See [OPTIMIZATIONS.md](OPTIMIZATIONS.md) for complete details.

## Inspiration

This project was inspired by:
- [local-ai-packaged](https://github.com/coleam00/local-ai-packaged)
- [n8n-io/self-hosted-ai-starter-kit](https://github.com/n8n-io/self-hosted-ai-starter-kit)

While these projects are excellent, I didn't want to run the LLM locally and I needed something simpler that would allow me to:
- Quickly start and stop the services
- Generate new environment variables easily
- Manage local development without complexity

## Requirements

The project requires:
- Python 3.6+
- Docker
- Docker Compose
- Git


## Prerequisites

### 1. Git
- **Windows**: Download and install from [Git for Windows](https://gitforwindows.org/)
- **macOS**:
  ```bash
  # If you don't have brew see https://brew.sh/
  brew install git
  ```
- **Linux**:
  ```bash
  sudo apt update
  sudo apt install git
  ```

After installation, configure your Git identity:
```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

### 2. Python (3.6 or higher)
- **Windows**: Download from [Python.org](https://www.python.org/downloads/)
- **macOS**: 
  ```bash
  brew install python
  ```
- **Linux**:
  ```bash
  sudo apt update
  sudo apt install python3 python3-pip
  ```

### 2. Docker
- Download and install [Docker Desktop](https://www.docker.com/products/docker-desktop)

## Setup

1. **Clone the repository**


   _If you don't already know how to do this just click "Code" top right and "Download ZIP"_

2. **Create and activate virtual environment**
   
   Windows:
   ```cmd
   python -m venv venv
   .\venv\Scripts\activate
   ```

   macOS/Linux:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## 🎯 Quick Start

### Method 1: Using Shell Wrapper (Recommended)

The easiest way to get started:

**Unix/Linux/macOS:**
```bash
chmod +x n8n.sh
./n8n.sh init    # Initialize project
./n8n.sh start   # Start all services
```

**Windows:**
```cmd
n8n.bat init     # Initialize project
n8n.bat start    # Start all services
```

The shell wrappers automatically:
- Create and activate virtual environment
- Install dependencies
- Run the appropriate Python commands

### Method 2: Traditional Python Method

All commands should be run from the project root directory with the virtual environment activated.

**Setup virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate  # Unix/Linux/macOS
# or
.\venv\Scripts\activate   # Windows
```

**Install dependencies:**
```bash
pip install -r requirements.txt
```

## 📋 Available Commands

### Core Commands

| Command | Description |
|---------|-------------|
| `init` | Initialize the project (clone Supabase, setup env) |
| `start` | Start all services with health checks |
| `stop` | Stop all running containers |
| `update_env` | Update/generate environment variables |
| `generate_env_vars` | Generate new secure secrets |
| `reset` | ⚠️ Delete all data and reset project |

### Cloudflare Tunnel Commands (NEW)

| Command | Description |
|---------|-------------|
| `cloudflare setup` | Complete setup wizard for Cloudflare Tunnel |
| `cloudflare quick` | Start temporary tunnel for testing |
| `cloudflare start` | Start configured tunnel |
| `cloudflare start --daemon` | Install tunnel as system service |
| `cloudflare stop` | Stop tunnel service |
| `cloudflare status` | Show tunnel status |
| `cloudflare login` | Login to Cloudflare |

### Examples

**Initialize and start:**
```bash
./n8n.sh init
./n8n.sh start
```

**Setup Cloudflare Tunnel:**
```bash
./n8n.sh cloudflare setup
./n8n.sh cloudflare start
```

**Quick temporary tunnel (no setup needed):**
```bash
./n8n.sh cloudflare quick
```

**Stop everything:**
```bash
./n8n.sh stop
```

**Reset and start fresh:**
```bash
./n8n.sh reset    # ⚠️ Deletes all data!
./n8n.sh init
./n8n.sh start
```

## 🌐 Accessing Services

After starting the services:

### Local Access
- **N8N Workflow Editor**: http://localhost:5678
- **Supabase Dashboard**: http://localhost:8000
- **Supabase from N8N**: http://host.docker.internal:8000

### Remote Access (via Cloudflare Tunnel)

After setting up Cloudflare Tunnel, your services will be accessible via:
- **N8N**: https://n8n.yourdomain.com
- **Supabase**: https://supabase.yourdomain.com

## 🏗️ Architecture

This stack includes:

1. **N8N** - Workflow automation platform
   - Port: 5678
   - PostgreSQL backend for persistence
   - Auto-imports workflows from `n8n/backup/workflows/`
   - Includes Basic Supabase RAG workflow

2. **Supabase** - Backend-as-a-Service
   - Dashboard: Port 8000
   - PostgreSQL 16 with pgvector extension
   - REST API, Auth, Storage, Realtime
   - Vector similarity search for RAG

3. **PostgreSQL** - Dual databases
   - N8N database (internal)
   - Supabase database with pgvector (for RAG)

4. **Cloudflare Tunnel** (Optional)
   - Secure remote access without port forwarding
   - Free SSL/TLS certificates
   - DDoS protection

## 🤖 Agentic RAG Chatbot

This project includes a pre-configured RAG workflow:
- **File**: `n8n/backup/workflows/Basic_Supabase_RAG.json`
- **Features**:
  - Document ingestion from Google Drive
  - Text extraction (PDF, CSV, Docs)
  - Embeddings with OpenAI (text-embedding-3-large)
  - Vector storage in Supabase pgvector
  - Conversational interface with memory
  - AI Agent for decision-making

**Requirements:**
- OpenAI API key for embeddings and chat
- Google Drive credentials for document sync

## 🔒 Security Features

### Environment Validation
Before starting services, the system validates:
- All required environment variables are set
- Passwords meet minimum length requirements
- No insecure default values are used
- JWT tokens are properly formatted
- Encryption keys match expected patterns

### Pre-flight Checks
- Docker installation verification
- Port availability checking
- Environment variable validation
- Health verification after startup

### Secure Defaults
- All passwords auto-generated with strong entropy
- No demo tokens in production
- Comprehensive security documentation

## Troubleshooting

1. **Docker not running**
   - Ensure Docker Desktop is running (Windows/macOS)
   - On Linux, check Docker service: `sudo systemctl status docker`

2. **Port conflicts**
   - Ensure ports 5678 (N8N) and 8000 (Supabase) are not in use
   - Stop any existing containers: `python -m script stop`

3. **Permission issues**
   - Windows: Run terminal as Administrator
   - Linux: Ensure your user is in the docker group or use sudo

4. **Virtual environment issues**
   - If `venv` activation fails, ensure Python is properly installed
   - Try removing and recreating the virtual environment