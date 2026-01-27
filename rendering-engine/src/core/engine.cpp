#include "../include/engine.h"

namespace WorldEngine {
namespace Core {

Engine::Engine() 
    : initialized(false), running(false), deltaTime(0.0f) {
}

Engine::~Engine() {
    shutdown();
}

bool Engine::initialize() {
    if (initialized) return true;
    
    // Initialize subsystems
    initialized = true;
    return true;
}

void Engine::update(float dt) {
    deltaTime = dt;
    // Update game logic
}

void Engine::render() {
    // Render frame
}

void Engine::shutdown() {
    if (!initialized) return;
    
    // Cleanup
    initialized = false;
}

bool Engine::isRunning() const {
    return running;
}

void Engine::setRunning(bool value) {
    running = value;
}

} // namespace Core
} // namespace WorldEngine
