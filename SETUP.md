# World Engine Project Setup Guide

## Overview

This is a comprehensive full-stack project structure for a world engine IDE with:

- **Backend**: Python FastAPI with WebSocket support
- **Frontend**: Next.js with React and TypeScript
- **Rendering Engine**: C++ with OpenGL graphics
- **Shared**: TypeScript/Python type definitions and protocols

## Quick Start

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Run the server
uvicorn app.main:app --reload
```

Backend runs on `http://localhost:8000`
API docs available at `http://localhost:8000/docs`

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend runs on `http://localhost:3000`

### 3. Rendering Engine Setup

```bash
cd rendering-engine

# Create build directory
mkdir build
cd build

# Build with CMake
cmake ..
cmake --build .

# Run executable
./bin/world-engine
```

## Project Structure

### Backend (`backend/`)

- `app/main.py` - FastAPI application entry point
- `app/api/` - REST API endpoints
  - `health.py` - Health check endpoints
  - `worlds.py` - World management
  - `entities.py` - Entity management
  - `scripts.py` - Script execution
- `app/websockets/` - WebSocket handlers
  - `manager.py` - Connection manager
  - `ws_handler.py` - Connection handling
- `app/services/` - Business logic
- `app/models/` - Data models
- `requirements.txt` - Python dependencies

### Frontend (`frontend/`)

- `src/pages/` - Next.js pages
  - `index.tsx` - Home page
  - `worlds.tsx` - Worlds management
  - `editor.tsx` - World editor
  - `render.tsx` - Rendering view
- `src/components/` - React components
  - `Dashboard.tsx`
  - `Navigation.tsx`
  - `RenderView.tsx`
- `src/services/` - API and WebSocket clients
- `src/styles/` - CSS and Tailwind
- `package.json` - Dependencies

### Rendering Engine (`rendering-engine/`)

- `src/main.cpp` - Entry point
- `src/core/` - Engine core
- `src/graphics/` - Rendering system
- `src/physics/` - Physics simulation
- `src/world/` - World management
- `include/` - Header files
- `CMakeLists.txt` - Build configuration

### Shared (`shared/`)

- `types/` - Type definitions (Python & TypeScript)
- `constants/` - Shared constants
- `protocols/` - Communication protocols

## Features

### 🎮 Game Engine
- Real-time 3D rendering with C++
- Physics simulation
- Entity component system
- Asset management

### 📖 Story Builder
- Narrative tools
- Dialogue systems
- Event scripting

### 🧮 Math Tools
- Equation solving
- Graph visualization
- Calculator tools

### 📝 Language Processing
- Natural Language Processing
- Localization support
- Text analysis

### 🔗 Real-time Collaboration
- WebSocket communication
- Live entity synchronization
- Multi-client support

### 🖼️ Multi-view Rendering
- Main render view
- iframe mirror vision
- Split-screen editing

## API Endpoints

### Worlds
- `GET /api/worlds` - List all worlds
- `POST /api/worlds` - Create new world
- `GET /api/worlds/{id}` - Get world details
- `PUT /api/worlds/{id}` - Update world
- `DELETE /api/worlds/{id}` - Delete world

### Entities
- `GET /api/entities/world/{world_id}` - List entities
- `POST /api/entities` - Create entity
- `GET /api/entities/{id}` - Get entity
- `PUT /api/entities/{id}` - Update entity
- `DELETE /api/entities/{id}` - Delete entity

### Scripts
- `GET /api/scripts/entity/{entity_id}` - List scripts
- `POST /api/scripts` - Create script
- `POST /api/scripts/{id}/execute` - Execute script
- `GET /api/scripts/{id}` - Get script
- `DELETE /api/scripts/{id}` - Delete script

## WebSocket Events

- `world:update` - World state changed
- `entity:create` - Entity created
- `entity:delete` - Entity deleted
- `entity:update` - Entity properties changed
- `script:execute` - Execute script
- `script:result` - Script execution result
- `vision:mirror` - Mirror view update

## Environment Variables

Copy `.env.example` to `.env` and configure:

```env
DEBUG=True
SERVER_HOST=0.0.0.0
SERVER_PORT=8000

ALLOWED_ORIGINS=http://localhost:3000

DATABASE_URL=postgresql://user:password@localhost/worldengine
MONGODB_URL=mongodb://localhost:27017/worldengine

SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

REDIS_URL=redis://localhost:6379

RENDER_ENGINE_HOST=localhost
RENDER_ENGINE_PORT=9000
```

## Development Workflow

1. **Backend Development**: Edit files in `backend/app/`, changes auto-reload
2. **Frontend Development**: Edit files in `frontend/src/`, changes auto-refresh
3. **Rendering Engine**: Rebuild with CMake after changes
4. **Shared Types**: Update both Python and TypeScript versions

## Testing

### Backend
```bash
cd backend
pytest tests/
```

### Frontend
```bash
cd frontend
npm test
```

## Deployment

### Docker

Each component can be containerized:

```dockerfile
# Backend
FROM python:3.11
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend ./
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0"]

# Frontend
FROM node:18
WORKDIR /app
COPY frontend/package*.json .
RUN npm ci
COPY frontend .
RUN npm run build
CMD ["npm", "start"]
```

### Production Build

```bash
# Frontend
npm run build
npm start

# Backend
gunicorn app.main:app
```

## Troubleshooting

### Backend issues
- Ensure Python 3.9+ is installed
- Check `requirements.txt` is up to date
- Verify all dependencies are installed

### Frontend issues
- Clear `node_modules` and reinstall: `rm -rf node_modules && npm install`
- Clear `.next` cache: `rm -rf .next`
- Check Node.js version (14+)

### Rendering Engine issues
- Ensure CMake 3.20+ is installed
- Check for C++20 compiler support
- Verify OpenGL and GLFW are installed

## Contributing

1. Keep Python and TypeScript types synchronized
2. Follow folder structure conventions
3. Update documentation when adding features
4. Test changes before committing

## License

MIT

## Support

For issues and questions:
- Check documentation in `/docs`
- Review API docs at `http://localhost:8000/docs`
- Check WebSocket protocol in `shared/protocols/`
