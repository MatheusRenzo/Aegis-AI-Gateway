# 🛡️ Aegis AI Gateway

![Aegis AI](https://img.shields.io/badge/Aegis-AI%20Gateway-0ea5e9?style=for-the-badge&logo=shield)
![Next.js](https://img.shields.io/badge/Next.js-14-black?style=for-the-badge&logo=next.js)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688?style=for-the-badge&logo=fastapi)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python)

**Enterprise-grade AI Security Gateway with Hybrid AI Architecture**

Aegis AI Gateway is a full-stack portfolio application that simulates a corporate AI environment with a hybrid AI architecture: local security validation (CPU-optimized) + Google Gemini API for general intelligence.

## ✨ Features

- 🔒 **Security Validation**: Local GGUF model for content filtering before processing
- 🧠 **Intelligent Responses**: Google Gemini API for high-quality AI responses
- 📊 **Audit Logging**: All interactions logged to PostgreSQL for compliance
- ⚡ **CPU Optimized**: Uses TinyLlama Q4 quantization for Intel i3 compatibility
- 🎨 **Modern UI**: Next.js 14 with TailwindCSS and glassmorphism design

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────────────────────────────┐
│                 │    │              Backend (FastAPI)           │
│   Frontend      │    │  ┌─────────────┐    ┌───────────────┐  │
│   (Next.js)     │───▶│  │   Security  │───▶│    Gemini     │  │
│                 │    │  │  Validator  │    │     API       │  │
│                 │◀───│  │  (Local LLM)│    └───────────────┘  │
└─────────────────┘    │  └─────────────┘                        │
                       │         │                                │
                       │         ▼                                │
                       │  ┌─────────────────┐                    │
                       │  │   PostgreSQL    │                    │
                       │  │     (Neon)      │                    │
                       │  └─────────────────┘                    │
                       └─────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- TinyLlama GGUF model file

### Download the Model

Download the TinyLlama GGUF model from HuggingFace:
- **Model**: [TinyLlama-1.1B-Chat-v1.0.Q4_K_M.gguf](https://huggingface.co/TheBloke/TinyLlama-1.1B-Chat-v1.0-GGUF/blob/main/tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf)
- **Size**: ~700MB
- **Optimized for**: CPU inference (Intel i3 compatible)

Place the model file in the project root or update `MODEL_PATH` in `.env`.

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Configure environment
# Edit .env with your credentials

# Run the server
uvicorn main:app --reload
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

### Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 📁 Project Structure

```
Aegis AI Gateway/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── chat.py       # Chat endpoint
│   │   │       └── health.py     # Health checks
│   │   ├── core/
│   │   │   ├── config.py         # Settings management
│   │   │   └── logging.py        # Loguru configuration
│   │   ├── db/
│   │   │   └── database.py       # SQLAlchemy setup
│   │   ├── models/
│   │   │   └── interaction_log.py # Database models
│   │   ├── schemas/
│   │   │   └── chat.py           # Pydantic schemas
│   │   └── services/
│   │       └── ai/
│   │           ├── agent.py           # AI orchestrator
│   │           ├── gemini_service.py  # Gemini API
│   │           └── security_validator.py # Local LLM
│   ├── main.py                   # FastAPI application
│   ├── requirements.txt          # Python dependencies
│   └── .env                      # Environment variables
│
├── frontend/
│   ├── app/
│   │   ├── globals.css           # Global styles
│   │   ├── layout.tsx            # Root layout
│   │   └── page.tsx              # Home page
│   ├── components/
│   │   └── ChatInterface.tsx     # Chat component
│   └── tailwind.config.ts        # Tailwind configuration
│
└── tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf  # Local model
```

## 🔧 Configuration

### Backend (.env)

```env
DATABASE_URL=postgresql://user:password@host.neon.tech/dbname?sslmode=require
GEMINI_API_KEY=your_gemini_api_key
MODEL_PATH=C:/path/to/tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf
```

### Frontend (.env.local)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 🔐 Security Flow

1. **User Input**: User sends a message through the chat interface
2. **Security Check**: Local TinyLlama model analyzes the message for:
   - Malicious code requests
   - Sensitive data exposure attempts
   - Jailbreak/prompt injection attempts
3. **Safe Processing**: If approved, message is sent to Gemini API
4. **Blocked Requests**: Dangerous requests are blocked with explanation
5. **Audit Log**: All interactions are logged to PostgreSQL

## 📝 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/chat` | Send a message to AI |
| GET | `/health` | Health check |
| GET | `/docs` | Swagger documentation |

## 🛠️ Technologies

### Backend
- **FastAPI** - Modern web framework
- **SQLAlchemy** - ORM for PostgreSQL
- **llama-cpp-python** - Local GGUF inference
- **Google Generative AI** - Gemini API
- **Pydantic** - Data validation
- **Loguru** - Advanced logging

### Frontend
- **Next.js 14** - React framework with App Router
- **TailwindCSS** - Utility-first CSS
- **TypeScript** - Type safety

### Database
- **Neon PostgreSQL** - Serverless PostgreSQL

## 📄 License

MIT License - Feel free to use for portfolio and learning purposes.

---

Built with ❤️ for demonstrating enterprise AI architecture patterns.
