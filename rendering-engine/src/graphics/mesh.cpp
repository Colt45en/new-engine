// Placeholder for mesh implementations

namespace WorldEngine {
namespace Graphics {

class Mesh {
public:
    Mesh();
    ~Mesh();
    
    void loadFromFile(const std::string& filename);
    void render();
    
private:
    unsigned int vao;
    unsigned int vbo;
    unsigned int ebo;
};

} // namespace Graphics
} // namespace WorldEngine
