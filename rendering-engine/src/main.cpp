#include "../include/engine.h"
#include <iostream>

using namespace WorldEngine;

int main() {
    std::cout << "World Engine - Rendering System" << std::endl;
    
    Core::Engine engine;
    if (!engine.initialize()) {
        std::cerr << "Failed to initialize engine" << std::endl;
        return 1;
    }

    engine.setRunning(true);
    
    float fps = 60.0f;
    float deltaTime = 1.0f / fps;

    while (engine.isRunning()) {
        engine.update(deltaTime);
        engine.render();
    }

    engine.shutdown();
    std::cout << "Engine shutdown complete" << std::endl;
    
    return 0;
}
