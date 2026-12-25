cmake_minimum_required(VERSION 3.16)

# The oldest macOS the game runs on. Without this, a build only runs on the version of the Mac that made it.
# It must be set before project().
set(CMAKE_OSX_DEPLOYMENT_TARGET "11.0" CACHE STRING "The oldest macOS to support")

project(PCValley LANGUAGES C CXX)

# macOS windows are written in Objective-C++ (engine/src/platform/Cocoa.mm).
if(APPLE)
    enable_language(OBJCXX)
endif()

# The game version. Bump it here for each release. The engine's version is in engine/CMakeLists.txt.
set(PCVALLEY_VERSION "0.1.0-alpha.7")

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

if(ANDROID)
    # An Android app loads the game as a library. tools/package-android.sh packs it into an .apk.
    add_library(pcvalley SHARED engine/src/main_android.cpp)
else()
    add_executable(pcvalley engine/src/main.cpp)
endif()
target_link_libraries(pcvalley PRIVATE catengine)

# The icon. Windows has it inside the .exe. macOS needs a whole .app, which also holds the game folder. Linux uses
# game/assets/sprites/icon.png. All three are made by tools/make-icons.py.
if(WIN32)
    enable_language(RC)
    target_sources(pcvalley PRIVATE packaging/pcvalley.rc)
elseif(APPLE)
    # Apple wants plain numbers here, so "0.1.0-alpha.3" becomes "0.1.0".
    string(REGEX MATCH "^[0-9.]+" PCVALLEY_VERSION_NUMBERS "${PCVALLEY_VERSION}")
    target_sources(pcvalley PRIVATE packaging/pcvalley.icns)
    set_source_files_properties(packaging/pcvalley.icns PROPERTIES MACOSX_PACKAGE_LOCATION Resources)
    set_target_properties(pcvalley PROPERTIES
        MACOSX_BUNDLE ON
        OUTPUT_NAME PCValley
        MACOSX_BUNDLE_INFO_PLIST "${CMAKE_SOURCE_DIR}/packaging/Info.plist.in")
    # Copied on every build, so a changed script is never left out.
    add_custom_target(pcvalley_game_folder ALL
        COMMAND ${CMAKE_COMMAND} -E remove_directory "$<TARGET_BUNDLE_CONTENT_DIR:pcvalley>/Resources/game"
        COMMAND ${CMAKE_COMMAND} -E copy_directory "${CMAKE_SOURCE_DIR}/game"
            "$<TARGET_BUNDLE_CONTENT_DIR:pcvalley>/Resources/game"
        COMMENT "Copying the game folder into PCValley.app")
    add_dependencies(pcvalley_game_folder pcvalley)
endif()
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
