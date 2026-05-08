cmake_minimum_required(VERSION 3.18)
project(rugby_cpp LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# pybind11 — install with: pip install pybind11
find_package(pybind11 REQUIRED)

# Build the Python extension module
pybind11_add_module(rugby_cpp
    normalizer.cpp
    entity_resolver.cpp
)

# Optional: nlohmann/json for JSON parsing
# Install via: vcpkg install nlohmann-json
# find_package(nlohmann_json REQUIRED)
# target_link_libraries(rugby_cpp PRIVATE nlohmann_json::nlohmann_json)

# Build instructions:
#   cd src/cpp
#   mkdir build && cd build
#   cmake -DCMAKE_PREFIX_PATH=$(python3 -c "import pybind11; print(pybind11.get_cmake_dir())") ..
#   make
#   cp rugby_cpp*.so ../../  # move to project root for Python import
