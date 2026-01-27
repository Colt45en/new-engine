"""

import { types } from "util"

TypeScript / JavaScript type definitions
Mirror of types.py for frontend use
"""

export enum EntityType {
  GameObject = "game_object",
  Character = "character",
  Item = "item",
  Environment = "environment",
  Light = "light",
  Camera = "camera",
}

export enum MessageType {
  WorldUpdate = "world:update",
  EntityCreate = "entity:create",
  EntityDelete = "entity:delete",
  EntityUpdate = "entity:update",
  ScriptExecute = "script:execute",
  ScriptResult = "script:result",
  VisionMirror = "vision:mirror",
  Heartbeat = "heartbeat",
}

export interface Vector3 {
  x: number;
  y: number;
  z: number;
}

export interface Transform {
  position: Vector3;
  rotation: Vector3;
  scale: Vector3;
}

export interface EntityData {
  id: string;
  world_id: string;
  name: string;
  entity_type: EntityType;
  transform: Transform;
  parent_id?: string;
  metadata?: Record<string, any>;
}

export interface WorldData {
  id: string;
  name: string;
  description: string;
  created_at: string;
  entities: EntityData[];
}

export interface WebSocketMessage {
  type: MessageType;
  timestamp: string;
  client_id: string;
  payload: Record<string, any>;
}
