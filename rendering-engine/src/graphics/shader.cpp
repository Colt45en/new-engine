// Shader implementation with SPIRV-Cross reflection

#include <string>
#include <vector>
#include <iostream>
#include <spirv_cross.hpp>
#include <spirv_common.hpp>

namespace WorldEngine {
namespace Graphics {

class Shader {
public:
    Shader();
    ~Shader();
    
    bool compileFromSPIRV(const std::vector<uint32_t>& vertexSpirv, const std::vector<uint32_t>& fragmentSpirv);
    bool compile(const std::string& vertexSrc, const std::string& fragmentSrc);
    void use();
    
    // Reflection methods
    void reflectBindings(const std::vector<uint32_t>& spirvBinary);
    
private:
    unsigned int programId;
    
    // For demonstration, store bindings
    struct BindingInfo {
        std::string name;
        uint32_t set;
        uint32_t binding;
    };
    std::vector<BindingInfo> uniformBuffers;
};

} // namespace Graphics
} // namespace WorldEngine

// Implementation

#include <glad/glad.h> // Assuming GLAD for OpenGL loading

namespace WorldEngine {
namespace Graphics {

Shader::Shader() : programId(0) {}

Shader::~Shader() {
    if (programId) {
        glDeleteProgram(programId);
    }
}

bool Shader::compileFromSPIRV(const std::vector<uint32_t>& vertexSpirv, const std::vector<uint32_t>& fragmentSpirv) {
    // Reflect bindings
    reflectBindings(vertexSpirv);
    reflectBindings(fragmentSpirv);
    
    // For OpenGL, we need to transpile to GLSL
    spirv_cross::CompilerGLSL vertexCompiler(vertexSpirv);
    spirv_cross::CompilerGLSL fragmentCompiler(fragmentSpirv);
    
    // Set options
    spirv_cross::CompilerGLSL::Options options;
    options.version = 330; // OpenGL 3.3
    options.es = false;
    vertexCompiler.set_common_options(options);
    fragmentCompiler.set_common_options(options);
    
    // Compile to GLSL
    std::string vertexGLSL = vertexCompiler.compile();
    std::string fragmentGLSL = fragmentCompiler.compile();
    
    // Now compile as usual
    return compile(vertexGLSL, fragmentGLSL);
}

bool Shader::compile(const std::string& vertexSrc, const std::string& fragmentSrc) {
    unsigned int vertexShader = glCreateShader(GL_VERTEX_SHADER);
    const char* vSrc = vertexSrc.c_str();
    glShaderSource(vertexShader, 1, &vSrc, nullptr);
    glCompileShader(vertexShader);
    
    // Check compilation
    int success;
    glGetShaderiv(vertexShader, GL_COMPILE_STATUS, &success);
    if (!success) {
        char infoLog[512];
        glGetShaderInfoLog(vertexShader, 512, nullptr, infoLog);
        std::cerr << "Vertex shader compilation failed: " << infoLog << std::endl;
        return false;
    }
    
    unsigned int fragmentShader = glCreateShader(GL_FRAGMENT_SHADER);
    const char* fSrc = fragmentSrc.c_str();
    glShaderSource(fragmentShader, 1, &fSrc, nullptr);
    glCompileShader(fragmentShader);
    
    glGetShaderiv(fragmentShader, GL_COMPILE_STATUS, &success);
    if (!success) {
        char infoLog[512];
        glGetShaderInfoLog(fragmentShader, 512, nullptr, infoLog);
        std::cerr << "Fragment shader compilation failed: " << infoLog << std::endl;
        glDeleteShader(vertexShader);
        return false;
    }
    
    programId = glCreateProgram();
    glAttachShader(programId, vertexShader);
    glAttachShader(programId, fragmentShader);
    glLinkProgram(programId);
    
    glGetProgramiv(programId, GL_LINK_STATUS, &success);
    if (!success) {
        char infoLog[512];
        glGetProgramInfoLog(programId, 512, nullptr, infoLog);
        std::cerr << "Program linking failed: " << infoLog << std::endl;
        glDeleteShader(vertexShader);
        glDeleteShader(fragmentShader);
        return false;
    }
    
    glDeleteShader(vertexShader);
    glDeleteShader(fragmentShader);
    return true;
}

void Shader::use() {
    glUseProgram(programId);
}

void Shader::reflectBindings(const std::vector<uint32_t>& spirvBinary) {
    spirv_cross::Compiler compiler(spirvBinary);
    spirv_cross::ShaderResources resources = compiler.get_shader_resources();
    
    // Iterate over Uniform Buffers
    for (auto &resource : resources.uniform_buffers) {
        uint32_t set = compiler.get_decoration(resource.id, spv::DecorationDescriptorSet);
        uint32_t binding = compiler.get_decoration(resource.id, spv::DecorationBinding);
        std::string name = compiler.get_name(resource.id);
        
        // Register binding in engine metadata
        uniformBuffers.push_back({name, set, binding});
        
        // Optional: Remap for OpenGL (flatten sets)
        // Assuming OpenGL target
        uint32_t new_binding = set * 16 + binding;
        compiler.set_decoration(resource.id, spv::DecorationBinding, new_binding);
        compiler.unset_decoration(resource.id, spv::DecorationDescriptorSet);
        
        std::cout << "Registered uniform buffer: " << name << " at set " << set << " binding " << binding << std::endl;
    }
    
    // Similarly for other resources like samplers, etc.
    // For brevity, only uniform buffers are handled here
}

} // namespace Graphics
} // namespace WorldEngine
