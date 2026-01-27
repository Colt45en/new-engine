# Architecture

## System Overview

The World Engine is a full-stack system with three main components:

```
┌─────────────────────────────────────────────────────────────┐
│                    Browser / Frontend                        │
│         (Next.js + React + TypeScript + WebSocket)           │
│                                                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  Dashboard   │  │    Editor    │  │   Render     │      │
│  │  Component   │  │  Component   │  │   Component  │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│                                                               │
└─────────────────────────────────────────────────────────────┘
                              │
                    WebSocket + REST API
                              │
┌─────────────────────────────────────────────────────────────┐
│                  FastAPI Server (Python)                     │
│                                                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │     REST     │  │  WebSocket   │  │   Services   │      │
│  │  Endpoints   │  │   Handlers   │  │   Layer      │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│                                                               │
└─────────────────────────────────────────────────────────────┘
                              │
                      Database / Storage
                              │
          ┌────────────────────┼────────────────────┐
          │                    │                    │
    ┌──────────┐         ┌──────────┐        ┌──────────┐
    │PostgreSQL│         │ MongoDB  │        │  Redis   │
    └──────────┘         └──────────┘        └──────────┘
          │
          └─── IPC ──────────┐
                              │
            ┌─────────────────────────────┐
            │   Rendering Engine (C++)    │
            │                             │
            │  ┌─────────────────────┐   │
            │  │  Graphics (OpenGL)  │   │
            │  ├─────────────────────┤   │
            │  │ Physics Engine      │   │
            │  ├─────────────────────┤   │
            │  │ World Management    │   │
            │  └─────────────────────┘   │
            │                             │
            └─────────────────────────────┘
```

## Component Details

### Frontend Layer

**Technology Stack**:

- Next.js 14+ for server-side rendering and routing
- React 18+ for UI components
- TypeScript for type safety
- Tailwind CSS for styling
- WebSocket client for real-time updates

**Responsibilities**:

- User interface rendering
- Real-time synchronization with backend
- Local state management (Zustand/Context)
- User input handling
- Dashboard and visualization

### Backend Layer

**Technology Stack**:

- FastAPI for REST API and WebSocket support
- Pydantic for data validation
- SQLAlchemy for ORM
- Async/await for non-blocking I/O

**Responsibilities**:

- HTTP API endpoints
- WebSocket connection management
- Business logic execution
- Data persistence
- User authentication and authorization
- Broadcasting state changes

### Rendering Engine

**Technology Stack**:

- C++ with modern features (C++20)
- OpenGL for graphics
- CMake for build system
- Custom physics simulation

**Responsibilities**:

- 3D rendering
- Physics simulation
- Asset management
- World space calculations
- Collision detection

### Shared Components

**Type Definitions**:

- Python Pydantic models
- TypeScript interfaces
- Synchronized across all services

**Protocols**:

- WebSocket message schemas
- REST API contracts
- Inter-service communication

## Data Flow

### 1. Entity Creation

```
Frontend                Backend              Database
   │                      │                      │
   ├─POST /api/entities──>│                      │
   │                      ├─Create Entity───────>│
   │                      │<─Entity ID─────────  │
   │<─Entity Data─────────┤                      │
   │                      │                      │
   │<─WebSocket Broadcast─┤                      │
   │                      │  (to all clients)    │
```

### 2. Real-time Synchronization

```
Frontend                Backend              Other Clients
   │                      │                      │
   ├─WebSocket Message───>│                      │
   │  (entity:update)     │                      │
   │                      ├─Broadcast to all────>│
   │                      │                      ├─Update State
   │<─WebSocket ACK───────┤                      │
```

### 3. Rendering Pipeline

```
Backend                 Rendering Engine        Frontend
   │                      │                      │
   ├─Update Entity State─>│                      │
   │                      ├─Render Frame────────>│
   │                      │                      ├─Display
   │                      │<─Frame Buffer────────┤
```

## Communication Patterns

### REST API

Used for:

- Persistent data operations (CRUD)
- User authentication
- Configuration updates
- Non-real-time requests

### WebSocket

Used for:

- Real-time entity updates
- Chat/collaboration
- Live synchronization
- State broadcasts

### Inter-Process Communication

Used for:

- Backend to Rendering Engine communication
- High-frequency updates
- Performance-critical operations

## Scalability Considerations

### Horizontal Scaling

- Stateless API servers
- Load balancer distribution
- Shared database
- Redis for session management

### Vertical Scaling

- Async I/O operations
- Connection pooling
- Resource optimization
- Caching strategies

### Database Optimization

- Indexing on frequently queried fields
- Denormalization for read-heavy operations
- Archival of old worlds
- Query optimization

## Security Measures

1. **Authentication**
   - JWT tokens
   - Secure password hashing

2. **Authorization**
   - Role-based access control
   - Entity ownership validation
   - Permission checks

3. **Data Protection**
   - HTTPS for REST API
   - WSS for WebSocket
   - Data encryption at rest
   - Input validation

4. **Rate Limiting**
   - Per-client request limits
   - WebSocket message throttling
   - API endpoint protection

## Performance Optimization

1. **Frontend**
   - Code splitting
   - Lazy loading
   - Image optimization
   - State memoization

2. **Backend**
   - Database query optimization
   - Caching with Redis
   - Connection pooling
   - Async operations

3. **Rendering**
   - Frustum culling
   - Level of detail (LOD)
   - Asset streaming
   - Batching

## Error Handling

- Graceful degradation
- User-friendly error messages
- Detailed backend logging
- Client-side retry logic
- Circuit breaker patterns
