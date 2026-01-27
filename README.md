# World Engine IDE

[![CI](https://github.com/<OWNER>/<REPO>/actions/workflows/ci-smoke.yml/badge.svg)](https://github.com/<OWNER>/<REPO>/actions/workflows/ci-smoke.yml) <!-- replace <OWNER>/<REPO> -->
[![Dependabot Status](https://img.shields.io/badge/dependabot-updates-blue.svg)](https://github.com/<OWNER>/<REPO>/network/updates)

A comprehensive full-stack IDE/engine supporting games, stories, math, language processing, and multi-language development with real-time collaboration.

> Tip: replace the badge URL owner/repo with your GitHub repo to show live CI status.

## CI / Dependabot

- Dependabot is configured to open daily dependency updates for the backend (`backend/requirements.txt`) and frontend (`frontend/package.json`).
- To enable safe auto-merge for Dependabot PRs, add the label `automerge` to a Dependabot PR (the repository also supports an opt-in `automerge-candidate` label). The CI will run automatically on those PRs and the bot can auto-merge when checks are green.
- CI runs on push/PR and on a nightly schedule; a weekly full run checks GitHub Actions updates.

## Tech Stack

### Backend

- **Framework**: FastAPI (Python)
- **WebSockets**: Real-time communication
- **Database**: PostgreSQL/MongoDB (configurable)
- **Authentication**: JWT

### Frontend

- **Framework**: Next.js 14+ with React
- **Routing**: React Router v6+
- **UI State**: React Context/Redux
- **Styling**: Tailwind CSS / CSS Modules
- **Real-time**: WebSocket client integration

### Rendering Engine

- **Language**: C++ / C#
- **Graphics**: OpenGL / DirectX
- **Physics**: Custom physics engine
- **Asset Management**: Model/texture streaming

### Shared

- **Type Definitions**: TypeScript interfaces
- **Communication Protocols**: WebSocket message schemas
- **Constants**: Shared across services

## Project Structure

````text
new-engine/
├── backend/                    # Python FastAPI backend
│   ├── app/
│   │   ├── api/               # REST endpoints
│   │   ├── websockets/        # WebSocket handlers
│   │   ├── services/          # Business logic
│   │   ├── models/            # Data models
│   │   └── utils/             # Helper functions
│   ├── tests/                 # Unit tests
│   └── requirements.txt
│
├── frontend/                   # Next.js React frontend
│   ├── src/
│   │   ├── pages/             # Next.js pages/routes
│   │   ├── components/        # React components
│   │   ├── hooks/             # Custom React hooks
│   │   ├── services/          # API/WebSocket clients
│   │   ├── styles/            # Global styles
│   │   └── utils/             # Frontend utilities
│   ├── public/                # Static assets
│   └── package.json
│
├── rendering-engine/          # C++/C# rendering core
│   ├── src/
│   │   ├── core/              # Engine core
│   │   ├── graphics/          # Rendering system
│   │   ├── physics/           # Physics simulation
│   │   └── world/             # World management
│   ├── include/               # Header files
│   └── CMakeLists.txt
│
├── shared/                     # Shared code/types
│   ├── types/                 # TypeScript/shared types
│   ├── constants/             # Shared constants
│   └── protocols/             # Communication protocols
│
└── docs/                       # Documentation

## Getting Started

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
````

### Example: Off-policy RL + Preference Reward (PyTorch)

- A compact, runnable example lives at `tools/offpolicy_pref_rl.py`.
  - Install PyTorch: `pip install torch`
  - Run: `python tools/offpolicy_pref_rl.py`
- A fast import + basic-run smoke test is available at `backend/tests/test_offpolicy_pref_rl.py`.
  - Run just that test: `pytest backend/tests/test_offpolicy_pref_rl.py`

Note: The repository contains a CI job that runs a lightweight smoke test and `ruff` on PRs (`.github/workflows/offpolicy-pref-ci.yml`).

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

### Rendering Engine Setup

```bash
cd rendering-engine
mkdir build
cd build
cmake ..
cmake --build .
```

## Features

- 🎮 **Game Engine**: Real-time 3D rendering with physics
- 📖 **Story Builder**: Narrative design tools
- 🧮 **Math Tools**: Equation solver, visualization
- 📝 **Language Processing**: NLP tools, localization
- 🔗 **WebSocket Communication**: Real-time sync
- 🖼️ **iframe Mirror Vision**: Multi-view rendering
- 📊 **React Dashboard**: Analytics and monitoring
- 🌐 **Multi-language Support**: TypeScript/JavaScript/C++/C#

## Communication Protocol

WebSocket events for real-time collaboration:

- `world:update` - World state changes
- `entity:create` - Create game entity
- `entity:delete` - Delete entity
- `script:execute` - Execute script
- `vision:mirror` - Mirror rendering views

## Development Workflow

1. Start backend: `cd backend && uvicorn app.main:app --reload`
2. Start frontend: `cd frontend && npm run dev`
3. Build rendering engine: `cd rendering-engine && cmake --build build`
4. Access IDE at `http://localhost:3000`

## API Documentation

FastAPI automatically generates Swagger docs at `/docs` after backend starts.

## License

MIT

## Contributors

Your team here
# new-engine
