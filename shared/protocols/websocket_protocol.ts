/**
 * WebSocket Protocol Definition
 * 
 * Message Format:
 * {
 *   "type": "message_type",
 *   "timestamp": "ISO8601 timestamp",
 *   "client_id": "unique_client_identifier",
 *   "payload": {
 *     // Message-specific data
 *   }
 * }
 */

export const WORLD_UPDATE_SCHEMA = {
  type: "world:update",
  payload: {
    world_id: "string",
    changes: {
      name: "string", // optional
      description: "string", // optional
      metadata: "object", // optional
    },
  },
};

export const ENTITY_CREATE_SCHEMA = {
  type: "entity:create",
  payload: {
    world_id: "string",
    name: "string",
    entity_type: "string",
    transform: {
      position: { x: "number", y: "number", z: "number" },
      rotation: { x: "number", y: "number", z: "number" },
      scale: { x: "number", y: "number", z: "number" },
    },
    parent_id: "string | null",
  },
};

export const ENTITY_DELETE_SCHEMA = {
  type: "entity:delete",
  payload: {
    entity_id: "string",
  },
};

export const SCRIPT_EXECUTE_SCHEMA = {
  type: "script:execute",
  payload: {
    script_id: "string",
    entity_id: "string",
    parameters: "object",
  },
};

export const VISION_MIRROR_SCHEMA = {
  type: "vision:mirror",
  payload: {
    view_id: "string",
    content: "string | base64",
    metadata: "object",
  },
};
