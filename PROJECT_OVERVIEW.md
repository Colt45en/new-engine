# World Engine IDE - Project Overview

## 🎯 Project Status: INITIALIZED

Your full-scale World Engine IDE workspace has been successfully created with a complete project structure ready for development.

## 📁 Directory Structure

```
new-engine/
├── backend/                          # Python FastAPI Backend
│   ├── app/
│   │   ├── main.py                  # FastAPI application entry point
│   │   ├── __init__.py
│   │   ├── api/                     # REST API endpoints
│   │   │   ├── __init__.py
│   │   │   ├── health.py            # Health check endpoints
│   │   │   ├── worlds.py            # World CRUD operations
│   │   │   ├── entities.py          # Entity management
│   │   │   └── scripts.py           # Script execution
│   │   ├── websockets/              # WebSocket handlers
│   │   │   ├── __init__.py
│   │   │   ├── manager.py           # Connection manager
│   │   │   └── ws_handler.py        # WebSocket handling
│   │   ├── services/                # Business logic layer
│   │   ├── models/                  # Data models
│   │   └── utils/                   # Helper utilities
│   ├── tests/                       # Test suite
│   ├── requirements.txt             # Python dependencies
│   ├── .env.example                 # Environment template
│   └── README.md
│
├── frontend/                         # Next.js React Frontend
│   ├── src/
│   │   ├── pages/                   # Next.js pages/routes
│   │   │   ├── _app.tsx             # App wrapper
│   │   │   ├── index.tsx            # Home page
│   │   │   ├── worlds.tsx           # Worlds management
│   │   │   ├── editor.tsx           # World editor
│   │   │   └── render.tsx           # Rendering view
│   │   ├── components/              # Reusable React components
│   │   │   ├── Dashboard.tsx        # Main dashboard
│   │   │   ├── Navigation.tsx       # Top navigation
│   │   │   └── RenderView.tsx       # Rendering component
│   │   ├── services/                # API and WebSocket clients
│   │   │   ├── api.ts               # Axios instance
│   │   │   ├── worldService.ts      # World API client
│   │   │   └── websocketService.ts  # WebSocket client
│   │   ├── hooks/                   # Custom React hooks
│   │   ├── styles/                  # Global styles
│   │   │   └── globals.css          # Tailwind + global styles
│   │   └── utils/                   # Utility functions
│   ├── public/                      # Static assets
│   ├── package.json                 # Node dependencies
│   ├── tsconfig.json                # TypeScript config
│   ├── next.config.js               # Next.js config
│   ├── tailwind.config.js           # Tailwind config
│   ├── postcss.config.js            # PostCSS config
│   └── README.md
│
├── rendering-engine/                # C++ Rendering Engine
│   ├── src/
│   │   ├── main.cpp                 # Engine entry point
│   │   ├── core/
│   │   │   └── engine.cpp           # Core engine logic
│   │   ├── graphics/                # Rendering system
│   │   │   ├── renderer.cpp
│   │   │   ├── shader.cpp
│   │   │   └── mesh.cpp
│   │   ├── physics/                 # Physics simulation
│   │   │   └── physics_engine.cpp
│   │   └── world/                   # World management
│   │       ├── world.cpp
│   │       └── entity.cpp
│   ├── include/                     # Header files
│   │   ├── engine.h
│   │   ├── renderer.h
│   │   └── entity.h
│   ├── build/                       # Build output directory
│   ├── CMakeLists.txt               # CMake configuration
│   └── README.md (to be created)
│
├── shared/                          # Shared Code & Types
│   ├── types/
│   │   ├── types.py                 # Python type definitions
│   │   └── types.ts                 # TypeScript type definitions
│   ├── constants/
│   │   └── constants.py             # Shared constants
│   ├── protocols/
│   │   ├── websocket_protocol.py    # Python WebSocket schemas
│   │   └── websocket_protocol.ts    # TypeScript WebSocket schemas
│   └── README.md
│
├── docs/                            # Documentation
│   ├── README.md                    # Docs index
│   ├── ARCHITECTURE.md              # System architecture
│   └── (API.md, WEBSOCKET.md, etc. to be created)
│
├── README.md                        # Project README
├── SETUP.md                         # Detailed setup guide
├── package.json                     # Root workspace config
└── .gitignore                       # Git ignore rules
```

## 🚀 Quick Start Commands

### Start Everything
```bash
npm install              # Install root dependencies
npm run dev             # Run backend + frontend concurrently
```

### Backend Only
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or: venv\Scripts\activate (Windows)
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

### Frontend Only
```bash
cd frontend
npm install
npm run dev
```

### Rendering Engine
```bash
cd rendering-engine
mkdir build && cd build
cmake ..
cmake --build .
./bin/world-engine
```

## 📡 Access Points

Once everything is running:

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **WebSocket**: ws://localhost:8000/ws/{client_id}

## 🏗️ Technology Stack

| Layer | Technologies |
|-------|--------------|
| **Frontend** | Next.js 14, React 18, TypeScript, Tailwind CSS, WebSocket |
| **Backend** | FastAPI, Python 3.9+, SQLAlchemy, Pydantic, AsyncIO |
| **Rendering** | C++20, OpenGL, CMake, GLM, Physics Engine |
| **Databases** | PostgreSQL, MongoDB, Redis |
| **DevOps** | Docker, Docker Compose, GitHub Actions |

## ✨ Key Features

### 🎮 Game Engine
- Real-time 3D rendering with OpenGL/C++
- Physics simulation system
- Entity component system
- Asset management and streaming

### 📖 Story Builder
- Narrative design tools
- Dialogue systems
- Event scripting and triggers

### 🧮 Math & Language
- Equation solving and visualization
- Natural language processing
- Localization and translation support
- Text analysis tools

### 🔗 Real-time Collaboration
- WebSocket-powered synchronization
- Live entity updates
- Multi-client support
- Presence awareness

### 🖼️ Advanced Rendering
- Main 3D render view
- iframe mirror vision (split-screen)
- Multi-viewport support
- Performance profiling

### 📊 Dashboard & Editor
- React-based UI components
- World browser and management
- Entity hierarchy browser
- Properties inspector
- Script editor

## 📝 API Examples

### Create World
```bash
curl -X POST http://localhost:8000/api/worlds \
  -H "Content-Type: application/json" \
  -d '{"name": "My World", "description": "Test world"}'
```

### Create Entity
```bash
curl -X POST http://localhost:8000/api/entities \
  -H "Content-Type: application/json" \
  -d '{
    "world_id": "world_1",
    "name": "Player",
    "entity_type": "character",
    "position": {"x": 0, "y": 0, "z": 0}
  }'
```

### WebSocket Communication
```javascript
// Connect
const ws = new WebSocket('ws://localhost:8000/ws/client-1');

// Send message
ws.send(JSON.stringify({
  type: 'entity:create',
  timestamp: new Date().toISOString(),
  client_id: 'client-1',
  payload: {
    world_id: 'world_1',
    name: 'Enemy',
    entity_type: 'character'
  }
}));
```

## 🔄 Development Workflow

1. **Backend Changes**
   - Edit files in `backend/app/`
   - Changes auto-reload with Uvicorn
   - Check `/docs` for updated API

2. **Frontend Changes**
   - Edit files in `frontend/src/`
   - Changes auto-refresh with Next.js
   - TypeScript provides type safety

3. **Engine Changes**
   - Edit files in `rendering-engine/src/`
   - Rebuild with CMake
   - Test with executable

4. **Shared Types**
   - Update both `shared/types/types.py` and `shared/types/types.ts`
   - Keep in sync for consistency
   - Update protocols in `shared/protocols/`

## 📚 Documentation

- [SETUP.md](SETUP.md) - Detailed setup instructions
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) - System architecture
- [backend/README.md](backend/README.md) - Backend documentation
- [frontend/README.md](frontend/README.md) - Frontend documentation
- [shared/README.md](shared/README.md) - Shared types documentation

## 🧪 Testing

### Backend
```bash
cd backend
pytest tests/ -v
```

### Frontend
```bash
cd frontend
npm test
```

## 🐳 Docker Support

Build and run with Docker:

```bash
docker build -f backend/Dockerfile -t world-engine-backend .
docker build -f frontend/Dockerfile -t world-engine-frontend .
docker-compose up
```

## 📦 Dependencies

### Backend (`requirements.txt`)
- fastapi >= 0.109.0
- uvicorn >= 0.27.0
- pydantic >= 2.5.2
- sqlalchemy >= 2.0.23
- websockets >= 12.0
- psycopg2-binary >= 2.9.9
- pytest >= 7.4.3

### Frontend (`package.json`)
- react >= 18.2.0
- next >= 14.0.0
- react-router-dom >= 6.20.0
- typescript >= 5.3.0
- tailwindcss >= 3.3.0
- axios >= 1.6.0

### Rendering Engine (`CMakeLists.txt`)
- OpenGL
- GLFW3
- GLM
- C++20 compiler

## 🔒 Security Considerations

- JWT authentication for API
- WebSocket connection validation
- Input validation with Pydantic
- CORS configuration
- Rate limiting ready
- Password hashing with bcrypt
- Environment variable management

## 📈 Performance Tips

1. **Frontend**
   - Use React.memo for components
   - Lazy load routes
   - Optimize images
   - Use CDN for assets

2. **Backend**
   - Enable query caching
   - Use connection pooling
   - Implement pagination
   - Use async endpoints

3. **Rendering**
   - Frustum culling
   - LOD systems
   - Texture atlasing
   - Batch rendering

## 🐛 Troubleshooting

### Backend won't start
- Check Python version (3.9+)
- Verify all dependencies: `pip install -r requirements.txt`
- Check port 8000 is available

### Frontend won't load
- Clear node_modules: `rm -rf node_modules && npm install`
- Clear Next.js cache: `rm -rf .next`
- Check Node.js version (14+)

### WebSocket connection fails
- Ensure backend is running
- Check CORS settings in backend
- Verify WebSocket URL in frontend

### Rendering engine won't compile
- Install CMake 3.20+
- Verify C++20 compiler support
- Check OpenGL and GLFW installation

## 📞 Support & Contributing

1. Check existing documentation
2. Review API docs at http://localhost:8000/docs
3. Check WebSocket protocol in `shared/protocols/`
4. Review type definitions in `shared/types/`

## 📄 License

MIT License - See LICENSE file (to be created)

## 🎉 Next Steps

1. **Complete Setup**: Run the setup commands above
2. **Explore Frontend**: Visit http://localhost:3000
3. **Check API Docs**: Visit http://localhost:8000/docs
4. **Read Architecture**: Review docs/ARCHITECTURE.md
5. **Start Developing**: Edit files and see changes reload!

---

**Happy Coding!** 🚀

For detailed setup instructions, see [SETUP.md](SETUP.md)
