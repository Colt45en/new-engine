# World Engine Backend - Production Deployment

This directory contains the FastAPI backend for the World Engine, featuring advanced AI-powered world generation with NovaSynapse biome selection and ThermodynamicSymbolicEngine coherence analysis.

## 🚀 Quick Start

### Prerequisites

- Python 3.12+ (recommended)
- PowerShell (Windows)

### One-Command Setup & Launch

```powershell
# Auto-detects Python version, creates venv, installs deps, finds free port
.\run_win.ps1
```

## 🧪 Testing Suite

### Smoke Test (End-to-End Validation)

```powershell
# Test complete pipeline: server health, world creation, retrieval, listing
.\smoke_test.ps1 -Port 8010
```

### Determinism Test (Reproducibility)

```powershell
# Verify seeded generation produces identical worlds
.\determinism_test.ps1 -Port 8010 -TestRuns 5
```

### Event Ordering Test (WebSocket Events)

```powershell
# Validate event emission sequence during world creation
.\event_test.ps1 -Port 8010
```

## 📋 Requirements Files

- `requirements.txt` - Pinned stable versions for Python 3.12 (recommended)

## 🛠️ Advanced Launcher Options

```powershell
# Auto-select available port
.\run_win.ps1 -Port 0

# Skip dependency installation
.\run_win.ps1 -SkipDeps

# Custom configuration
.\run_win.ps1 -Port 9000 -BindHost "0.0.0.0" -Seed 99999
```

## 🔍 What Gets Tested

### Smoke test validates

- ✅ Server health endpoint responds
- ✅ World creation API (9 chunks, NovaSynapse biome, Thermo analysis)
- ✅ World retrieval by ID
- ✅ World listing API
- ✅ Required fields present: `biome`, `chunks`, `metrics.thermodynamic_state`, `bundle`

### Determinism test validates

- ✅ Multiple world generations with same seed produce identical results
- ✅ Bundle data is reproducible
- ✅ No entropy leaks from time, randomness, or external sources

### Event test validates

- ✅ WebSocket events emitted in correct sequence
- ✅ World creation → bundle building → chunk generation → completion

## 🏗️ Architecture

### Core Components

- **NovaSynapseAI**: Deterministic biome selection algorithm
- **ThermodynamicSymbolicEngine**: Physics-inspired coherence analysis
- **AdvancedWorldPipeline**: 3×3 interconnected chunk generation
- **StreamingAwareWorldGenerator**: Real-time world building with events

### API Endpoints

- `GET /health` - Health check
- `POST /api/worlds/` - Create new world
- `GET /api/worlds/` - List all worlds
- `GET /api/worlds/{id}` - Get specific world

### WebSocket Events

- `world.created` - World creation started
- `world.bundle_started` - Bundle generation began
- `chunk.generated` - Individual chunk completed
- `world.bundle_completed` - All chunks generated
- `world.ready` - World fully available

## 🚨 Troubleshooting

### Port Conflicts

```powershell
# Check what's using port 8010
netstat -ano | findstr :8010

# Kill process
taskkill /PID <PID> /F
```

### Python Version Issues

```powershell
# Check Python version
python --version

# Create version-specific venv
py -3.12 -m venv venv312
.\venv312\Scripts\Activate.ps1
```

### Dependency Issues

```powershell
# Upgrade pip and install
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 📊 CI/CD Integration

Add to your pipeline:

```yaml
- name: Test World Engine Backend
  run: |
    .\run_win.ps1 -Port 0
    .\smoke_test.ps1 -Port $SELECTED_PORT
    .\determinism_test.ps1 -Port $SELECTED_PORT
```

## 🎯 Production Readiness Checklist

- [x] Python 3.12+ compatibility
- [x] Pinned dependencies (no floating versions)
- [x] Automated port selection
- [x] Health checks and readiness validation
- [x] Deterministic world generation
- [x] Event ordering guarantees
- [x] Comprehensive test suite
- [x] Error handling and recovery
- [x] Virtual environment management
- [ ] Database persistence (SQLite/PostgreSQL)
- [ ] Authentication/Authorization
- [ ] Rate limiting
- [ ] Monitoring/Metrics
- [ ] Docker containerization

## 📚 API Documentation

Once running, visit: `http://localhost:8010/docs`

## 🤝 Contributing

1. Run full test suite before committing
2. Update requirements files when adding dependencies
3. Test on Python 3.12
4. Ensure determinism tests pass
