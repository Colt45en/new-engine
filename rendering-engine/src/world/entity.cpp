#include "../include/entity.h"

namespace WorldEngine {
namespace World {

Entity::Entity(const std::string& id, const std::string& name)
    : id(id), name(name), position(0.0f), rotation(0.0f), scale(1.0f) {
}

Entity::~Entity() {
}

const std::string& Entity::getId() const {
    return id;
}

const std::string& Entity::getName() const {
    return name;
}

void Entity::setName(const std::string& n) {
    name = n;
}

glm::vec3 Entity::getPosition() const {
    return position;
}

void Entity::setPosition(const glm::vec3& pos) {
    position = pos;
}

glm::vec3 Entity::getRotation() const {
    return rotation;
}

void Entity::setRotation(const glm::vec3& rot) {
    rotation = rot;
}

glm::vec3 Entity::getScale() const {
    return scale;
}

void Entity::setScale(const glm::vec3& scl) {
    scale = scl;
}

} // namespace World
} // namespace WorldEngine
