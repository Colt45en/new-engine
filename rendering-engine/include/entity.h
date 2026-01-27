#ifndef WORLD_ENGINE_ENTITY_H
#define WORLD_ENGINE_ENTITY_H

#include <string>
#include <glm/glm.hpp>
#include <memory>

namespace WorldEngine {
namespace World {

class Entity {
public:
    Entity(const std::string& id, const std::string& name);
    ~Entity();

    const std::string& getId() const;
    const std::string& getName() const;
    void setName(const std::string& name);

    glm::vec3 getPosition() const;
    void setPosition(const glm::vec3& pos);

    glm::vec3 getRotation() const;
    void setRotation(const glm::vec3& rot);

    glm::vec3 getScale() const;
    void setScale(const glm::vec3& scl);

private:
    std::string id;
    std::string name;
    glm::vec3 position;
    glm::vec3 rotation;
    glm::vec3 scale;
};

} // namespace World
} // namespace WorldEngine

#endif
