#ifndef WORLD_ENGINE_WORLD_H
#define WORLD_ENGINE_WORLD_H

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

} // namespace World
} // namespace WorldEngine

#endif