#ifndef WORLD_ENGINE_COMPONENTS_H
#define WORLD_ENGINE_COMPONENTS_H

#include <glm/glm.hpp>
#include <glm/gtc/quaternion.hpp>

namespace WorldEngine {
namespace ECS {

// Component definitions
struct Transform {
    glm::vec3 position;
    glm::quat rotation;
    glm::vec3 scale;
};

struct Velocity {
    glm::vec3 linear;
    glm::vec3 angular;
};

struct RenderMesh {
    std::string meshId;
    std::string materialId;
};

} // namespace ECS
} // namespace WorldEngine

#endif