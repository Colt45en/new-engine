#include "ecs.h"
#include <algorithm>

namespace WorldEngine {
namespace ECS {

Archetype::Archetype(const std::vector<std::type_index>& types) : componentTypes(types) {
    // Sort for consistent ordering
    componentTypes = types;
    std::sort(componentTypes.begin(), componentTypes.end());
}

Archetype::~Archetype() {
}

template<typename T>
std::vector<T>& Archetype::getComponentArray() {
    auto ti = std::type_index(typeid(T));
    if (componentArrays.find(ti) == componentArrays.end()) {
        componentArrays[ti] = std::make_shared<std::vector<T>>();
    }
    return *std::static_pointer_cast<std::vector<T>>(componentArrays[ti]);
}

size_t Archetype::size() const {
    if (componentArrays.empty()) return 0;
    // Assume all arrays have same size
    return std::static_pointer_cast<std::vector<char>>(componentArrays.begin()->second)->size();
}

void Archetype::addEntity() {
    for (auto& pair : componentArrays) {
        // This is simplified; in reality, need to handle different types
        // For now, assume we add default constructed
    }
}

void Archetype::removeEntity(size_t index) {
    for (auto& pair : componentArrays) {
        // Remove at index
    }
}

Registry::Registry() : nextEntityId(0) {
}

Registry::~Registry() {
}

Entity Registry::createEntity() {
    return nextEntityId++;
}

void Registry::destroyEntity(Entity entity) {
    // Simplified
    entityToArchetype.erase(entity);
    entityToIndex.erase(entity);
}

template<typename T, typename... Args>
void Registry::addComponent(Entity entity, Args&&... args) {
    // Find or create archetype
    std::vector<std::type_index> types = {std::type_index(typeid(T))};
    // For simplicity, assume single component per entity for now
    Archetype* arch = nullptr;
    for (auto& a : archetypes) {
        if (a->componentTypes == types) {
            arch = a.get();
            break;
        }
    }
    if (!arch) {
        archetypes.push_back(std::make_unique<Archetype>(types));
        arch = archetypes.back().get();
    }
    entityToArchetype[entity] = arch;
    entityToIndex[entity] = arch->size();
    arch->addEntity();
    // Add component
    arch->getComponentArray<T>().emplace_back(std::forward<Args>(args)...);
}

template<typename T>
void Registry::removeComponent(Entity entity) {
    // Simplified
}

template<typename T>
T* Registry::getComponent(Entity entity) {
    auto it = entityToArchetype.find(entity);
    if (it == entityToArchetype.end()) return nullptr;
    auto arch = it->second;
    auto idx = entityToIndex[entity];
    auto& arr = arch->getComponentArray<T>();
    if (idx >= arr.size()) return nullptr;
    return &arr[idx];
}

template<typename... Ts>
void Registry::each(std::function<void(Entity, Ts&...)> func) {
    // Simplified: iterate over entities with all components
    for (auto& pair : entityToArchetype) {
        Entity e = pair.first;
        bool hasAll = true;
        // Check if has all Ts
        if (hasAll) {
            // Call func with components
        }
    }
}

} // namespace ECS
} // namespace WorldEngine