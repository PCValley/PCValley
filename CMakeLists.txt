cmake_minimum_required(VERSION 3.16)
project(PCValley LANGUAGES C CXX)

# macOS windows are written in Objective-C++ (engine/src/platform/Cocoa.mm).
if(APPLE)
    enable_language(OBJCXX)
endif()

# The game version. Bump it here for each release. The engine's version is in engine/CMakeLists.txt.
set(PCVALLEY_VERSION "0.1.0-alpha.2")

# Build numbers: the number of commits that touched the game folder. Build date: the day CMake was
# configured. Without git, the number reads 0.
execute_process(COMMAND git rev-list --count HEAD -- game
    WORKING_DIRECTORY ${CMAKE_SOURCE_DIR} OUTPUT_VARIABLE PV_GAME_BUILD
    OUTPUT_STRIP_TRAILING_WHITESPACE ERROR_QUIET)
if(NOT PV_GAME_BUILD)
    set(PV_GAME_BUILD "0")
endif()
string(TIMESTAMP PV_BUILD_DATE "%Y-%m-%d")

# Developer build: adds a debug line on screen and marks the title. Off for releases.
option(PCVALLEY_DEV_BUILD "Build the developer version of PCValley" OFF)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release)
endif()

# The engine first. It is a library, so the game links it.
add_subdirectory(engine)

add_executable(pcvalley engine/src/main.cpp)
target_link_libraries(pcvalley PRIVATE catengine)
if(MSVC)
    target_compile_options(pcvalley PRIVATE /W4)
else()
    target_compile_options(pcvalley PRIVATE -Wall -Wextra)
endif()

# A MinGW build links its runtime in, so the game needs no DLLs beside the program.
if(WIN32 AND MINGW)
    target_link_options(pcvalley PRIVATE -static)
endif()

# Debug builds: the symbol table (-rdynamic) lets the crash trace show function names.
if(CMAKE_BUILD_TYPE STREQUAL "Debug" AND NOT WIN32)
    target_link_options(pcvalley PRIVATE -rdynamic)
endif()

# The game's version, build and date, which the engine shows on its About page.
target_compile_definitions(catengine PUBLIC PV_VERSION="${PCVALLEY_VERSION}"
    PV_GAME_BUILD="${PV_GAME_BUILD}" PV_BUILD_DATE="${PV_BUILD_DATE}")
if(PCVALLEY_DEV_BUILD)
    target_compile_definitions(catengine PUBLIC PV_DEV_BUILD=1)
    message(STATUS "PCValley ${PCVALLEY_VERSION}: developer build")
else()
    message(STATUS "PCValley ${PCVALLEY_VERSION}: release build")
endif()
