cmake_minimum_required(VERSION 3.16)
project(kairo_color LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Normalmente core/build.rs compila este código directamente con el crate `cc`.
# Este CMakeLists sirve para compilar la biblioteca por separado y ejecutar las
# pruebas en C++:  cmake -B build && cmake --build build && ctest --test-dir build
add_library(kairo_color STATIC src/palette.cpp)
target_include_directories(kairo_color PUBLIC include)
target_compile_options(kairo_color PRIVATE -Wall -Wextra -O2)

enable_testing()
add_executable(test_palette tests/test_palette.cpp)
target_link_libraries(test_palette PRIVATE kairo_color)
add_test(NAME palette COMMAND test_palette)
