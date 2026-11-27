cmake_minimum_required(VERSION 3.16)
project(PCValley LANGUAGES C CXX)

# The game version. Bump it here for each release.
set(PCVALLEY_VERSION "0.1.0")

# Developer build: adds a debug line on screen and marks the title. Off for releases.
option(PCVALLEY_DEV_BUILD "Build the developer version of PCValley" OFF)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release)
endif()

find_package(X11)
find_package(PNG)

# Sound goes through PulseAudio when its client library is installed. Windows uses its own audio
# API, so it needs nothing extra.
find_package(PkgConfig QUIET)
if(PKG_CONFIG_FOUND)
    pkg_check_modules(PULSE QUIET libpulse-simple)
endif()

# Wayland is optional. Without it the game uses X11 only.
find_package(PkgConfig QUIET)
if(PKG_CONFIG_FOUND)
    pkg_check_modules(WAYLAND_CLIENT QUIET wayland-client)
    pkg_check_modules(XKBCOMMON QUIET xkbcommon)
endif()
find_program(WAYLAND_SCANNER wayland-scanner)

add_executable(pcvalley
    engine/src/main.cpp
    engine/src/core/CrashTrace.cpp
    engine/src/core/Settings.cpp
    engine/src/core/Engine.cpp
    engine/src/render/Canvas.cpp
    engine/src/render/Art.cpp
    engine/src/render/Png.cpp
    engine/src/platform/Headless.cpp
    engine/src/platform/Platform.cpp
    engine/src/platform/Wayland.cpp
    engine/src/platform/Win32.cpp
    engine/src/platform/Gamepad.cpp
    engine/src/audio/Audio.cpp
    engine/src/audio/AudioOutput.cpp
    engine/src/script/VaLang.cpp
    engine/src/script/Host.cpp
)
target_include_directories(pcvalley PRIVATE engine/src)
if(MSVC)
    target_compile_options(pcvalley PRIVATE /W4)
else()
    target_compile_options(pcvalley PRIVATE -Wall -Wextra)
endif()

# Windows builds have one window system, built in (gdi32). A MinGW build links its runtime in, so
# the game needs no DLLs beside the program.
if(WIN32)
    target_link_libraries(pcvalley PRIVATE gdi32 xinput1_4 winmm)
    if(MINGW)
        target_link_options(pcvalley PRIVATE -static)
    endif()
endif()

# Debug builds print a stack trace to the terminal when the game crashes. The symbol table
# (-rdynamic) lets the trace show function names. The trace is POSIX-only, so Windows skips it.
if(CMAKE_BUILD_TYPE STREQUAL "Debug" AND NOT WIN32)
    target_compile_definitions(pcvalley PRIVATE PV_DEBUG_TRACE=1)
    target_link_options(pcvalley PRIVATE -rdynamic)
endif()
target_compile_definitions(pcvalley PRIVATE PV_VERSION="${PCVALLEY_VERSION}")
if(PCVALLEY_DEV_BUILD)
    target_compile_definitions(pcvalley PRIVATE PV_DEV_BUILD=1)
    message(STATUS "PCValley ${PCVALLEY_VERSION}: developer build")
else()
    message(STATUS "PCValley ${PCVALLEY_VERSION}: release build")
endif()

if(PULSE_FOUND)
    target_link_libraries(pcvalley PRIVATE ${PULSE_LIBRARIES})
    target_include_directories(pcvalley PRIVATE ${PULSE_INCLUDE_DIRS})
    target_compile_definitions(pcvalley PRIVATE PV_HAVE_PULSE=1)
endif()

if(PNG_FOUND)
    target_link_libraries(pcvalley PRIVATE PNG::PNG)
    target_compile_definitions(pcvalley PRIVATE PV_HAVE_PNG=1)
else()
    message(WARNING "libpng not found: sprite PNGs in game/assets will not load")
endif()

# The Wayland protocol code is generated from the xdg-shell description in engine/protocols.
if(WAYLAND_CLIENT_FOUND AND XKBCOMMON_FOUND AND WAYLAND_SCANNER)
    set(PCVALLEY_WL_DIR "${CMAKE_BINARY_DIR}/wayland")
    set(PCVALLEY_XDG_XML "${CMAKE_SOURCE_DIR}/engine/protocols/xdg-shell.xml")
    file(MAKE_DIRECTORY "${PCVALLEY_WL_DIR}")
    add_custom_command(
        OUTPUT "${PCVALLEY_WL_DIR}/xdg-shell-client-protocol.h" "${PCVALLEY_WL_DIR}/xdg-shell-protocol.c"
        COMMAND ${WAYLAND_SCANNER} client-header "${PCVALLEY_XDG_XML}" "${PCVALLEY_WL_DIR}/xdg-shell-client-protocol.h"
        COMMAND ${WAYLAND_SCANNER} private-code "${PCVALLEY_XDG_XML}" "${PCVALLEY_WL_DIR}/xdg-shell-protocol.c"
        DEPENDS "${PCVALLEY_XDG_XML}"
        COMMENT "Generating Wayland xdg-shell protocol code")
    target_sources(pcvalley PRIVATE "${PCVALLEY_WL_DIR}/xdg-shell-protocol.c")
    target_include_directories(pcvalley PRIVATE "${PCVALLEY_WL_DIR}" ${WAYLAND_CLIENT_INCLUDE_DIRS} ${XKBCOMMON_INCLUDE_DIRS})
    target_link_libraries(pcvalley PRIVATE ${WAYLAND_CLIENT_LIBRARIES} ${XKBCOMMON_LIBRARIES})
    target_compile_definitions(pcvalley PRIVATE PV_HAVE_WAYLAND=1)
    message(STATUS "PCValley: Wayland support on")
else()
    message(STATUS "PCValley: Wayland support off (needs wayland-client, xkbcommon and wayland-scanner)")
endif()

if(X11_FOUND)
    target_sources(pcvalley PRIVATE engine/src/platform/X11.cpp)
    target_include_directories(pcvalley PRIVATE ${X11_INCLUDE_DIR})
    target_link_libraries(pcvalley PRIVATE ${X11_LIBRARIES})
    target_compile_definitions(pcvalley PRIVATE PV_HAVE_X11=1)
else()
    message(WARNING "X11 not found: only --headless mode will work")
    target_sources(pcvalley PRIVATE engine/src/platform/NoX11.cpp)
endif()
