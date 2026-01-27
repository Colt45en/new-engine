#ifndef WORLD_ENGINE_ECS_H
#define WORLD_ENGINE_ECS_H

#include <vector>
#include <unordered_map>
#include <typeindex>
#include <memory>
#include "components.h"

namespace WorldEngine {
namespace ECS {

using Entity = uint32_t;
const Entity INVALID_ENTITY = ~0u;

class Archetype {
public:
    Archetype(const std::vector<std::type_index>& types);
    ~Archetype();

    template<typename T>
    std::vector<T>& getComponentArray();

    size_t size() const;
    void addEntity();
    void removeEntity(size_t index);

private:
    std::vector<std::type_index> componentTypes;
    std::unordered_map<std::type_index, std::shared_ptr<void>> componentArrays;
};

class Registry {
public:
    Registry();
    ~Registry();

    Entity createEntity();
    void destroyEntity(Entity entity);

    template<typename T, typename... Args>
    void addComponent(Entity entity, Args&&... args);

    template<typename T>
    void removeComponent(Entity entity);

    template<typename T>
    T* getComponent(Entity entity);

    // For systems
    template<typename... Ts>
    void each(std::function<void(Entity, Ts&...)> func);

private:
    std::vector<std::unique_ptr<Archetype>> archetypes;
    std::unordered_map<Entity, Archetype*> entityToArchetype;
    std::unordered_map<Entity, size_t> entityToIndex;
    Entity nextEntityId;
};

} // namespace ECS
} // namespace WorldEngine

#endif