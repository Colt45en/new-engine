#ifndef WORLD_ENGINE_RENDERER_H
#define WORLD_ENGINE_RENDERER_H

#include <glm/glm.hpp>
#include <memory>

namespace WorldEngine {
namespace Graphics {

class Renderer {
public:
    Renderer();
    ~Renderer();

    bool initialize(int width, int height);
    void clear();
    void render();
    void present();
    void shutdown();

    void setViewport(int x, int y, int width, int height);
    void setClearColor(const glm::vec4& color);

private:
    int screenWidth;
    int screenHeight;
    glm::vec4 clearColor;
};

} // namespace Graphics
} // namespace WorldEngine

#endif
