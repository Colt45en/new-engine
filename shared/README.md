# Shared Types and Constants

This directory contains shared type definitions and constants used across the entire World Engine project.

## Contents

### Types
- `types.py` - Python/Pydantic type definitions
- `types.ts` - TypeScript type definitions

### Constants
- `constants.py` - Shared constant values

### Protocols
- `websocket_protocol.py` - WebSocket message schemas (Python)
- `websocket_protocol.ts` - WebSocket message schemas (TypeScript)

## Usage

### Python Backend
```python
from shared.types import EntityData, MessageType
from shared.constants import DEFAULT_PORT
```

### TypeScript Frontend
```typescript
import { EntityData, MessageType } from '@/shared/types/types';
import { ENTITY_CREATE_SCHEMA } from '@/shared/protocols/websocket_protocol';
```

## Synchronization

When updating types:
1. Update both Python and TypeScript versions
2. Ensure message schemas match across both implementations
3. Update version numbers if breaking changes are made
