# Taharrur (تحرر - Liberation)

**Evidence-Based Digital Therapeutic Platform for Behavioral Addiction Management**

[![Version](https://img.shields.io/badge/version-0.1.0-blue)](https://github.com/h9-tec/Taharrur)
[![Python](https://img.shields.io/badge/python-3.9+-green)](https://www.python.org/)
[![React](https://img.shields.io/badge/react-18+-61dafb)](https://react.dev/)
[![Privacy](https://img.shields.io/badge/privacy-100%25%20local-orange)](https://github.com/h9-tec/Taharrur)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

---

## Executive Summary

Taharrur is an open-source, privacy-preserving digital therapeutic system designed to support individuals recovering from problematic pornography use (PPU) and compulsive sexual behavior. Built on evidence-based Cognitive Behavioral Therapy (CBT) principles, the platform leverages local AI inference to provide immediate, judgment-free support while maintaining complete user privacy.

**Core Value Proposition:**
- **Privacy-First Architecture**: All data processing occurs locally—no cloud dependencies, no telemetry, no external API calls
- **Clinical Foundation**: Implements validated CBT techniques including cognitive restructuring, urge surfing, and behavioral activation
- **Cultural Competency**: Full Arabic language support with cultural sensitivity for MENA region users
- **Accessibility**: Web-based interface accessible from any modern browser
- **Open Source**: Transparent, auditable codebase with no proprietary lock-in

---

## System Architecture

### High-Level Overview

```
┌──────────────────────────────────────────────────────────┐
│                   Web Application Layer                   │
│         React + TypeScript + Vite (Port 3000)            │
│  • Real-time chat interface with markdown support        │
│  • LocalStorage persistence for session continuity       │
│  • RTL/LTR support for Arabic/English                    │
└─────────────────────┬────────────────────────────────────┘
                      │ REST API (HTTP)
┌─────────────────────▼────────────────────────────────────┐
│                 FastAPI Backend (Port 8000)               │
│  • RESTful API endpoints                                 │
│  • Request validation & sanitization                     │
│  • Session management                                    │
│  • Safety filtering layer                                │
└─────────────────────┬────────────────────────────────────┘
                      │
┌─────────────────────▼────────────────────────────────────┐
│              CBT Therapeutic Engine Core                  │
│  • Thought analysis & cognitive distortion detection     │
│  • Intervention generation & personalization             │
│  • Progress tracking & analytics                         │
│  • Crisis detection & escalation                         │
└─────────────────────┬────────────────────────────────────┘
                      │
┌─────────────────────▼────────────────────────────────────┐
│             AI Inference Layer (Ollama)                   │
│  • Local LLM: Aya 8B (Multilingual, Arabic-optimized)   │
│  • Context window: 4096 tokens                           │
│  • Temperature: 0.7 (balanced creativity/determinism)    │
│  • Streaming responses for real-time feedback            │
└─────────────────────┬────────────────────────────────────┘
                      │
┌─────────────────────▼────────────────────────────────────┐
│              Data Persistence Layer                       │
│  • SQLite database (future: encrypted SQLCipher)         │
│  • Conversation history                                  │
│  • User progress metrics                                 │
│  • Trigger logs & patterns                               │
└──────────────────────────────────────────────────────────┘
```

### Technology Stack

#### Frontend (Web Application)
- **Framework**: React 18+ with TypeScript
- **Build Tool**: Vite 5.x (fast HMR, optimized production builds)
- **Styling**: Custom CSS with CSS Variables (themeable)
- **State Management**: React Hooks (useState, useEffect, useRef)
- **Markdown Rendering**: ReactMarkdown + remark-gfm (GitHub Flavored Markdown)
- **Internationalization**: Built-in bilingual support (AR/EN) with RTL handling

#### Backend (API Server)
- **Framework**: FastAPI (Python 3.9+)
- **ASGI Server**: Uvicorn
- **CORS**: Configured for local development (localhost:3000 ↔ localhost:8000)
- **Validation**: Pydantic models for request/response schemas
- **Async Support**: Full async/await for non-blocking I/O

#### AI/ML Infrastructure
- **LLM Runtime**: Ollama (local inference engine)
- **Model**: Cohere Aya 8B (multilingual, Arabic-native support)
- **Inference**: GPU-accelerated (CUDA) or CPU fallback
- **Context**: 4096 token window for conversation continuity

#### Data Layer
- **Database**: SQLite3 (lightweight, zero-config, portable)
- **Future Encryption**: SQLCipher integration planned
- **Storage**: Browser LocalStorage for session data
- **Backup**: Export/import functionality (planned)

---

## Installation & Deployment

### Prerequisites

**System Requirements:**
- **OS**: Linux (Ubuntu 20.04+), macOS (12+), or Windows 10/11 with WSL2
- **Python**: 3.9 or higher
- **Node.js**: 18.x or higher (for webapp)
- **RAM**: 8GB minimum (16GB recommended for optimal AI performance)
- **GPU**: NVIDIA GPU with 6GB+ VRAM recommended (CPU inference supported but slower)

### Step 1: Clone Repository

```bash
git clone https://github.com/h9-tec/Taharrur.git
cd "Taharrur (تحرر - Liberation)"
```

### Step 2: Backend Setup

```bash
# Create Python virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt

# Install and configure Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull the Aya 8B model (optimized for Arabic)
ollama pull aya:8b

# Start Ollama service (in separate terminal)
ollama serve

# Start FastAPI backend (development mode with hot reload)
python api_server.py
```

**Backend will be accessible at**: `http://localhost:8000`

### Step 3: Frontend Setup

```bash
# Navigate to webapp directory
cd webapp

# Install Node.js dependencies
npm install

# Start Vite development server with HMR
npm run dev
```

**Frontend will be accessible at**: `http://localhost:3000`

### Step 4: Verification

1. Open browser to `http://localhost:3000`
2. Verify connection status shows "متصل الآن" (Connected now)
3. Send test message: "مرحبا" (Hello)
4. Confirm AI response with proper Arabic rendering

---

## Usage Guide

### Web Interface Features

**1. Chat Interface**
- Real-time conversation with AI therapist
- Markdown formatting for rich responses (headers, lists, code blocks)
- Auto-scroll with manual override detection
- Message persistence across page reloads

**2. Quick Replies**
- Pre-configured common scenarios for faster onboarding
- "First time trying to quit"
- "Relapsed after long period"
- "Unsure if I have addiction"
- "Need 7-day structured plan"

**3. New Chat**
- Clear conversation history
- Reset session while maintaining privacy
- No server-side data retained

**4. Bilingual Support**
- Seamless Arabic/English interface
- RTL layout for Arabic text
- Context-aware language detection

### CBT Techniques Implemented

The system employs evidence-based therapeutic interventions:

#### Cognitive Distortions Detection
- **Objectification (تشييء)**: Viewing people as objects for gratification
- **Catastrophizing (تهويل)**: Overestimating negative outcomes
- **All-or-Nothing Thinking (أبيض أو أسود)**: Binary categorization of purity
- **Mind Reading (قراءة الأفكار)**: Assuming others' intentions
- **Emotional Reasoning (استنتاج عاطفي)**: "I feel it, therefore it's true"
- **Should Statements (عبارات الإلزام)**: Rigid self-imposed rules
- **Labeling (وصم الذات)**: Self-stigmatization ("I'm broken")

#### Therapeutic Interventions
1. **Thought Records**: Structured analysis of automatic thoughts (ABC model)
2. **Socratic Questioning**: Evidence-based challenge of distorted cognitions
3. **Cognitive Defusion**: Creating psychological distance from intrusive thoughts
4. **Urge Surfing**: Non-judgmental observation of craving waves (15-20 min peak)
5. **Behavioral Activation**: Scheduling value-aligned alternative activities
6. **Values Clarification**: Connecting recovery to personal meaning systems

---

## Project Structure

```
Taharrur/
├── webapp/                          # React frontend
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatInterface.tsx    # Main chat UI component
│   │   │   └── Sidebar.tsx          # Progress tracker sidebar
│   │   ├── services/
│   │   │   └── api.ts               # Backend API client
│   │   ├── styles/
│   │   │   └── index.css            # Global styles with CSS variables
│   │   ├── App.tsx                  # Root application component
│   │   └── main.tsx                 # Vite entry point
│   ├── public/                      # Static assets
│   ├── index.html                   # HTML template
│   ├── package.json                 # Node dependencies
│   ├── tsconfig.json                # TypeScript configuration
│   └── vite.config.ts               # Vite build configuration
│
├── src/                             # Python backend
│   ├── core/
│   │   ├── cbt_engine.py            # CBT intervention orchestration
│   │   ├── ollama_client.py         # Ollama API wrapper
│   │   └── arabic_nlp.py            # Arabic language processing
│   ├── data/
│   │   ├── database.py              # SQLite operations
│   │   └── models.py                # Pydantic data models
│   └── utils/
│       └── safety.py                # Content safety filters
│
├── data/                            # User data storage (gitignored)
│   └── taharrur.db                  # SQLite database
│
├── tests/                           # Test suite
│   └── test_cbt_engine.py
│
├── docs/                            # Documentation
│   ├── user_guide_ar.md
│   ├── user_guide_en.md
│   └── developer_guide.md
│
├── api_server.py                    # FastAPI application entry point
├── requirements.txt                 # Python dependencies
├── .gitignore                       # Git ignore rules
├── LICENSE                          # MIT License
└── README.md                        # This file
```

---

## Configuration

### Environment Variables

Create `.env` file in project root:

```bash
# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=aya:8b
OLLAMA_TIMEOUT=120

# API Server
API_HOST=0.0.0.0
API_PORT=8000
API_DEBUG=true

# Database
DB_PATH=data/taharrur.db
DB_ENCRYPTION=false  # Set to true for SQLCipher

# CORS (Development)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

### Ollama Model Parameters

Optimized for 8GB VRAM:

```bash
# Modelfile (auto-configured)
PARAMETER num_gpu 1
PARAMETER num_thread 8
PARAMETER num_ctx 4096
PARAMETER temperature 0.7
PARAMETER top_p 0.9
PARAMETER repeat_penalty 1.1

# Expected performance:
# - Inference: 30-50 tokens/sec (GPU) or 5-10 tokens/sec (CPU)
# - VRAM usage: 5-6 GB
# - First token latency: 500-1000ms
```

---

## Safety & Privacy

### Privacy Guarantees

1. **No Cloud Dependencies**: All processing occurs on local machine
2. **No Telemetry**: Zero analytics, tracking, or usage statistics
3. **No API Keys**: No external services or API authentication required
4. **Encrypted Storage**: User data protected with SQLCipher (planned)
5. **Session Isolation**: Each browser session maintains independent state
6. **Data Sovereignty**: User maintains complete control over all data

### Safety Mechanisms

#### Input Filtering
- Pattern matching for explicit content requests
- Illegal content detection with escalation protocols
- Self-harm keyword detection

#### Output Validation
- AI response scanning for harmful content
- Therapeutic boundary enforcement
- Crisis escalation triggers

#### Ethical Safeguards
- Never diagnoses psychiatric conditions
- Never provides medical advice outside CBT scope
- Never enables or normalizes harmful behaviors
- Maintains non-judgmental therapeutic stance

---

## Performance Optimization

### Frontend Optimization
- **Code Splitting**: Dynamic imports for route-based chunking
- **Lazy Loading**: Images and heavy components loaded on-demand
- **Memoization**: React.memo for expensive component re-renders
- **Virtual Scrolling**: Efficient chat log rendering for long conversations

### Backend Optimization
- **Async I/O**: Non-blocking request handling with async/await
- **Connection Pooling**: Reused database connections
- **Response Streaming**: Chunked transfer for real-time AI responses
- **Caching**: Model context caching in Ollama

### AI Optimization
- **Context Management**: Sliding window for conversation history (last 4096 tokens)
- **Batch Processing**: Grouped inference requests when possible
- **GPU Offloading**: CUDA acceleration for matrix operations
- **Quantization**: INT8 model weights for reduced VRAM usage

---

## Development Roadmap

### Phase 1: Core Stability (Current)
- [x] Web-based chat interface
- [x] FastAPI backend with Ollama integration
- [x] Arabic language support
- [x] Basic CBT interventions
- [x] LocalStorage persistence
- [ ] Unit test coverage (target: 80%)
- [ ] Integration tests for API endpoints

### Phase 2: Enhanced Features (Q1 2025)
- [ ] Database encryption with SQLCipher
- [ ] Progress tracking dashboard
- [ ] Trigger pattern analysis with visualizations
- [ ] Export/import conversation history
- [ ] Multi-device sync (optional, still privacy-first)
- [ ] PWA support for offline usage

### Phase 3: Clinical Validation (Q2 2025)
- [ ] Randomized controlled trial (RCT) design
- [ ] IRB approval for human subjects research
- [ ] Outcome measurement instrumentation (CPUI, PPCS)
- [ ] Longitudinal efficacy study
- [ ] Peer-reviewed publication submission

### Phase 4: Ecosystem Expansion (Q3 2025)
- [ ] Mobile applications (React Native)
- [ ] Desktop clients (Electron)
- [ ] Plugin architecture for extensibility
- [ ] Multi-language support (French, German, Urdu)
- [ ] Community-driven content library

---

## Contributing

We welcome contributions from developers, clinicians, and UX designers. Areas of high impact:

### Technical Contributions
- **Backend**: FastAPI performance optimization, database query efficiency
- **Frontend**: Accessibility improvements, responsive design enhancements
- **AI/ML**: Prompt engineering for improved therapeutic responses
- **Testing**: Comprehensive test suites, edge case coverage

### Clinical Contributions
- **CBT Techniques**: Additional evidence-based interventions
- **Safety Protocols**: Enhanced crisis detection algorithms
- **Cultural Adaptation**: Localization for specific cultural contexts

### Documentation
- **User Guides**: Step-by-step tutorials with screenshots
- **Developer Docs**: Architecture deep-dives, API references
- **Research**: Literature reviews, efficacy studies

**Contribution Guidelines**: See `CONTRIBUTING.md` for code style, pull request process, and review criteria.

---

## Disclaimer

**MEDICAL & LEGAL NOTICE:**

This software is provided as-is for educational and research purposes. Taharrur is a **complementary tool**, not a substitute for professional mental health treatment.

**This system does NOT:**
- Diagnose psychiatric conditions (e.g., CSBD, ADHD, depression)
- Provide medical advice or prescribe treatments
- Replace licensed therapists, psychiatrists, or counselors
- Guarantee recovery outcomes or symptom reduction

**This system DOES:**
- Offer evidence-based CBT techniques as psychoeducation
- Provide 24/7 self-help support for thought management
- Maintain complete user privacy without data collection
- Encourage professional help-seeking when appropriate

**Crisis Resources:**
- **Egypt Mental Health Hotline**: 0220816831
- **Egypt Emergency Services**: 123
- **Shezlong Online Therapy**: [www.shezlong.com](https://www.shezlong.com)
- **International Association for Suicide Prevention**: [www.iasp.info](https://www.iasp.info/resources/Crisis_Centres/)

If you are experiencing suicidal ideation, self-harm urges, or severe psychological distress, **contact emergency services immediately**.

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

**Open Source Commitment:**
- ✅ Free to use, modify, and distribute
- ✅ Commercial use permitted
- ✅ No warranty or liability (use at your own risk)
- ✅ Attribution appreciated but not required

---

## Acknowledgments

**Scientific Foundation:**
- Beck, A. T. (1976). *Cognitive therapy and the emotional disorders*. International Universities Press.
- Marlatt, G. A., & Gordon, J. R. (1985). *Relapse prevention: Maintenance strategies in the treatment of addictive behaviors*. Guilford Press.
- Kraus, S. W., et al. (2018). Compulsive sexual behaviour disorder in ICD-11. *World Psychiatry*, 17(1), 109-110.

**Technology Stack:**
- [Ollama](https://ollama.com) - Local LLM inference engine
- [Cohere Aya](https://cohere.com/research/aya) - Multilingual language model
- [FastAPI](https://fastapi.tiangolo.com) - Modern Python web framework
- [React](https://react.dev) - Component-based UI library
- [Vite](https://vitejs.dev) - Next-generation frontend tooling

**Community:**
- The r/pornfree and NoFap communities for destigmatization efforts
- Open-source mental health software movement
- MENA tech community for Arabic NLP resources

---

## Citation

If you use Taharrur in academic research, please cite:

```bibtex
@software{taharrur2024,
  author = {Taharrur Contributors},
  title = {Taharrur: Evidence-Based Digital Therapeutic Platform for Behavioral Addiction Management},
  year = {2024},
  url = {https://github.com/h9-tec/Taharrur},
  version = {0.1.0}
}
```

---

## Contact & Support

**For Technical Issues:**
- GitHub Issues: [github.com/h9-tec/Taharrur/issues](https://github.com/h9-tec/Taharrur/issues)
- Email: heshamharoon19@gmail.com

**For Research Collaboration:**
- Email: heshamharoon19@gmail.com

**Privacy Notice:** We do not collect support tickets, error logs, or usage analytics. All troubleshooting is performed locally.

---

## Vision Statement

**Recovery is not a destination—it's a continuous process of growth and self-discovery.**

Taharrur aims to democratize access to evidence-based mental health support by:
- **Eliminating Barriers**: No cost, no insurance, no geographic limitations
- **Ensuring Privacy**: No fear of judgment, exposure, or data breaches
- **Respecting Culture**: Linguistically and culturally appropriate care
- **Empowering Users**: Understanding the "why" behind thoughts and behaviors
- **Advancing Science**: Open data for reproducible research

**تحرر (Taharrur) means Liberation.**

Freedom from compulsion. Freedom from shame. Freedom to become the person you aspire to be.

---

**Developed with compassion for those seeking freedom. You are not alone. Recovery is possible.** 💙
