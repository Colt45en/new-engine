cmake_minimum_required(VERSION 3.20)
project(world_engine_render)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Fetch SPIRV-Cross
# include(FetchContent)
# FetchContent_Declare(
#     spirv_cross
#     GIT_REPOSITORY https://github.com/KhronosGroup/SPIRV-Cross.git
#     GIT_TAG main
# )
# FetchContent_MakeAvailable(spirv_cross)

# Find SPIRV-Cross (assuming installed)
find_package(spirv_cross REQUIRED)

# Find required packages
find_package(OpenGL REQUIRED)
find_package(glfw3 REQUIRED)
find_package(glm REQUIRED)

# Include directories
include_directories(
    ${CMAKE_SOURCE_DIR}/include
    ${CMAKE_SOURCE_DIR}/src
)

# Source files
set(SOURCES
    src/main.cpp
    src/core/engine.cpp
    src/graphics/renderer.cpp
    src/graphics/shader.cpp
    src/graphics/mesh.cpp
    src/physics/physics_engine.cpp
    src/world/world.cpp
    src/world/entity.cpp
    src/world/ecs.cpp
)

# Create executable
add_executable(world-engine ${SOURCES})

# Link libraries
target_link_libraries(world-engine
    OpenGL::OpenGL
    glfw
    glm::glm
    spirv-cross-core
)

# Compiler flags
if(MSVC)
    target_compile_options(world-engine PRIVATE /W4)
else()
    target_compile_options(world-engine PRIVATE -Wall -Wextra -Wpedantic)
endif()

# Output directory
set_target_properties(world-engine PROPERTIES
    RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin
)
