#ifndef WORLD_ENGINE_ENGINE_H
#define WORLD_ENGINE_ENGINE_H

#include <memory>
#include <vector>
#include <glm/glm.hpp>

namespace WorldEngine {
namespace Core {

class Engine {
public:
    Engine();
    ~Engine();

    bool initialize();
    void update(float deltaTime);
    void render();
    void shutdown();

    bool isRunning() const;
    void setRunning(bool running);

private:
    bool initialized;
    bool running;
    float deltaTime;
};

} // namespace Core
} // namespace WorldEngine

#endif
