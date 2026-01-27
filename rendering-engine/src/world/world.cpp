#include "world.h"
#include "ecs.h"

namespace WorldEngine {
namespace World {

class World {
public:
    World();
    ~World();
    
    void initialize();
    void update(float deltaTime);
    ECS::Entity addEntity(const std::string& name);
    void removeEntity(ECS::Entity entity);
    
private:
    ECS::Registry registry;
};

World::World() {
}

World::~World() {
}

void World::initialize() {
    // Initialize ECS
}

void World::update(float deltaTime) {
    // Update systems
    // Example: update transforms based on velocity
    registry.each<ECS::Transform, ECS::Velocity>([deltaTime](ECS::Entity e, ECS::Transform& t, ECS::Velocity& v) {
        t.position += v.linear * deltaTime;
        // Update rotation with angular velocity
        glm::quat deltaRot = glm::quat(v.angular * deltaTime);
        t.rotation = deltaRot * t.rotation;
    });
}

ECS::Entity World::addEntity(const std::string& name) {
    auto entity = registry.createEntity();
    // Add default transform
    registry.addComponent<ECS::Transform>(entity, glm::vec3(0), glm::quat(1,0,0,0), glm::vec3(1));
    return entity;
}

void World::removeEntity(ECS::Entity entity) {
    registry.destroyEntity(entity);
}

} // namespace World
} // namespace WorldEngine
