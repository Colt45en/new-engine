#include "../include/renderer.h"
#include <iostream>

namespace WorldEngine {
namespace Graphics {

Renderer::Renderer() 
    : screenWidth(1280), screenHeight(720), clearColor(0.0f, 0.0f, 0.0f, 1.0f) {
}

Renderer::~Renderer() {
    shutdown();
}

bool Renderer::initialize(int width, int height) {
    screenWidth = width;
    screenHeight = height;
    
    // Initialize OpenGL context
    std::cout << "Renderer initialized: " << width << "x" << height << std::endl;
    return true;
}

void Renderer::clear() {
    // Clear the screen
}

void Renderer::render() {
    // Render objects
}

void Renderer::present() {
    // Swap buffers
}

void Renderer::shutdown() {
    std::cout << "Renderer shutdown" << std::endl;
}

void Renderer::setViewport(int x, int y, int width, int height) {
    screenWidth = width;
    screenHeight = height;
}

void Renderer::setClearColor(const glm::vec4& color) {
    clearColor = color;
}

} // namespace Graphics
} // namespace WorldEngine
