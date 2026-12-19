cmake_minimum_required(VERSION 3.20)
project(LostPlanet2Recomp C CXX)

# A first configure that fails (no compiler found yet, say) leaves empty Release
# flags in the cache, and every later configure keeps them: the whole runtime
# and the GPU emulator were then built without optimisation, several times
# slower. Put the usual flags back whenever they are missing.
foreach(_lang C CXX)
    if(CMAKE_${_lang}_COMPILER_FRONTEND_VARIANT STREQUAL "MSVC")
        set(_rel "/O2 /Ob2 /DNDEBUG")
        set(_rwd "/Zi /O2 /Ob1 /DNDEBUG")
    else()
        set(_rel "-O3 -DNDEBUG")
        set(_rwd "-O2 -g -DNDEBUG")
    endif()
    if(NOT CMAKE_${_lang}_FLAGS_RELEASE MATCHES "[-/]O")
        set(CMAKE_${_lang}_FLAGS_RELEASE "${_rel}" CACHE STRING "" FORCE)
    endif()
    if(NOT CMAKE_${_lang}_FLAGS_RELWITHDEBINFO MATCHES "[-/]O")
        set(CMAKE_${_lang}_FLAGS_RELWITHDEBINFO "${_rwd}" CACHE STRING "" FORCE)
    endif()
endforeach()

# Release version (VERSION file) plus the git commit, e.g. "0.1.0 (f421997)".
file(READ ${CMAKE_CURRENT_SOURCE_DIR}/VERSION LP2_VERSION)
string(STRIP "${LP2_VERSION}" LP2_VERSION)
find_package(Git QUIET)
set(LP2_COMMIT "")
if(GIT_FOUND)
    execute_process(COMMAND ${GIT_EXECUTABLE} rev-parse --short HEAD
                    WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}
                    OUTPUT_VARIABLE LP2_COMMIT OUTPUT_STRIP_TRAILING_WHITESPACE ERROR_QUIET)
endif()
set(LP2_VERSION_STRING "${LP2_VERSION}")
if(LP2_COMMIT)
    set(LP2_VERSION_STRING "${LP2_VERSION} (${LP2_COMMIT})")
endif()
# A generated header (only the files that show the version include it, so a new
# commit doesn't rebuild everything).
file(WRITE ${CMAKE_BINARY_DIR}/lp2_version.h.tmp "#pragma once\n#define LP2_VERSION \"${LP2_VERSION_STRING}\"\n")
configure_file(${CMAKE_BINARY_DIR}/lp2_version.h.tmp ${CMAKE_BINARY_DIR}/generated_include/lp2_version.h COPYONLY)
set(LP2_VERSION_INCLUDE ${CMAKE_BINARY_DIR}/generated_include)
# The same version as numbers, for the exes' version-info block (launcher/versioninfo.rc).
string(REGEX MATCHALL "[0-9]+" LP2_VERSION_PARTS "${LP2_VERSION}")
list(APPEND LP2_VERSION_PARTS 0 0 0)
list(GET LP2_VERSION_PARTS 0 LP2_VER_MAJOR)
list(GET LP2_VERSION_PARTS 1 LP2_VER_MINOR)
list(GET LP2_VERSION_PARTS 2 LP2_VER_PATCH)
file(WRITE ${CMAKE_BINARY_DIR}/lp2_version_rc.h.tmp
     "#pragma once\n#define LP2_VER_MAJOR ${LP2_VER_MAJOR}\n#define LP2_VER_MINOR ${LP2_VER_MINOR}\n"
     "#define LP2_VER_PATCH ${LP2_VER_PATCH}\n#define LP2_VER_STRING \"${LP2_VERSION}\"\n")
configure_file(${CMAKE_BINARY_DIR}/lp2_version_rc.h.tmp ${CMAKE_BINARY_DIR}/generated_include/lp2_version_rc.h COPYONLY)
# Re-run configure when the version or the checked-out commit changes.
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/VERSION)
if(EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/.git/HEAD)
    set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/.git/HEAD)
    file(READ ${CMAKE_CURRENT_SOURCE_DIR}/.git/HEAD LP2_GIT_HEAD)
    if(LP2_GIT_HEAD MATCHES "^ref: (.*)\n?$")
        string(STRIP "${CMAKE_MATCH_1}" LP2_GIT_REF)
        if(EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/.git/${LP2_GIT_REF})
            set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/.git/${LP2_GIT_REF})
        endif()
    endif()
endif()
message(STATUS "Lost Planet 2 Recomp ${LP2_VERSION_STRING}")

# The generated code relies on GNU extensions (weak/alias attributes, __int128,
# __builtin_*), so the whole project is built with Clang. On Windows that means
# clang-cl from Visual Studio's "C++ Clang tools for Windows" component.
if(NOT CMAKE_CXX_COMPILER_ID MATCHES "Clang")
    message(FATAL_ERROR
        "Lost Planet 2 Recomp must be built with Clang.\n"
        "Windows: install Visual Studio 2022 with 'C++ Clang tools for Windows', then configure with\n"
        "  cmake -B build -G Ninja -DCMAKE_C_COMPILER=clang-cl -DCMAKE_CXX_COMPILER=clang-cl -DCMAKE_BUILD_TYPE=Release")
endif()

# Newer Visual Studio STL versions refuse a slightly older clang-cl
# (STL1000); the STL works with it.
if(MSVC)
    add_compile_definitions(_ALLOW_COMPILER_AND_STL_VERSION_MISMATCH)
endif()

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_MSVC_RUNTIME_LIBRARY "MultiThreaded$<$<CONFIG:Debug>:Debug>")
set(BUILD_SHARED_LIBS OFF)

set(LP2_ROOT ${CMAKE_CURRENT_SOURCE_DIR})
set(XR_DIR ${LP2_ROOT}/thirdparty/XenonRecomp)
set(LP2_GENERATED_DIR ${LP2_ROOT}/generated/ppc)

# CI: build and link the whole runtime against a tiny stand-in for the generated
# code (ci/stub_ppc), so Windows builds can be checked without any game files.
option(LP2_CI_STUB "Build against ci/stub_ppc instead of generated/ppc (no game files needed)" OFF)
if(LP2_CI_STUB)
    set(LP2_GENERATED_DIR ${LP2_ROOT}/ci/stub_ppc)
endif()

# MinGW (llvm-mingw, MSYS2 clang64): link the C++ runtime statically so the
# executables run without extra DLLs next to them.
if(MINGW)
    add_link_options(-static)
    # The fmt bundled with XenonRecomp uses malloc/free without including
    # <cstdlib>; libc++ (llvm-mingw) doesn't provide them transitively.
    add_compile_options("$<$<COMPILE_LANGUAGE:CXX>:SHELL:-include cstdlib>")
endif()

# ---------------------------------------------------------------------------
# XenonRecomp (submodule) + the WET patch set
# ---------------------------------------------------------------------------
if(NOT EXISTS ${XR_DIR}/CMakeLists.txt OR NOT EXISTS ${XR_DIR}/thirdparty/simde/x86/sse.h)
    message(FATAL_ERROR "XenonRecomp submodule missing. Run:\n  git submodule update --init --recursive")
endif()

find_package(Git REQUIRED)
# Applies patches/<patch> to a submodule once (re-applies from a clean checkout
# when the patch set changes).
function(lp2_apply_patch dir patch)
    set(file ${LP2_ROOT}/patches/${patch})
    execute_process(
        COMMAND ${GIT_EXECUTABLE} apply --reverse --check ${file}
        WORKING_DIRECTORY ${dir} RESULT_VARIABLE present OUTPUT_QUIET ERROR_QUIET)
    if(NOT present EQUAL 0)
        execute_process(COMMAND ${GIT_EXECUTABLE} checkout -- . WORKING_DIRECTORY ${dir} OUTPUT_QUIET ERROR_QUIET)
        # checkout doesn't remove files an earlier version of the patch added.
        file(READ ${file} text)
        string(REGEX MATCHALL "\n--- /dev/null\n\\+\\+\\+ b/[^\n]+" added "\n${text}")
        foreach(entry ${added})
            string(REGEX REPLACE ".*\\+\\+\\+ b/" "" path "${entry}")
            string(STRIP "${path}" path)
            file(REMOVE ${dir}/${path})
        endforeach()
        execute_process(
            COMMAND ${GIT_EXECUTABLE} apply --whitespace=nowarn ${file}
            WORKING_DIRECTORY ${dir} RESULT_VARIABLE result)
        if(NOT result EQUAL 0)
            message(FATAL_ERROR "Could not apply patches/${patch} to ${dir}.\n"
                "Reset the submodule (git -C ${dir} checkout .) and configure again.")
        endif()
        message(STATUS "Applied patches/${patch}")
    endif()
endfunction()
lp2_apply_patch(${XR_DIR} xenonrecomp-lp2.patch)

add_subdirectory(${XR_DIR} thirdparty/XenonRecomp EXCLUDE_FROM_ALL)

# `cmake --build build --target recompile` : default.xex -> generated/ppc/*.cpp
# Cross-compiling (Windows build made on Linux), XenonRecomp has to run on the
# build machine: LP2_HOST_XENONRECOMP names a native build of it.
set(LP2_HOST_XENONRECOMP "" CACHE FILEPATH "XenonRecomp built for the build machine (cross-compiling)")
if(CMAKE_CROSSCOMPILING AND NOT LP2_HOST_XENONRECOMP)
    add_custom_target(recompile
        COMMAND ${CMAKE_COMMAND} -E echo "Cross-compiling: set LP2_HOST_XENONRECOMP to a XenonRecomp built for this machine"
        COMMAND ${CMAKE_COMMAND} -E false
        VERBATIM)
else()
    if(CMAKE_CROSSCOMPILING)
        set(LP2_RECOMPILER ${LP2_HOST_XENONRECOMP})
        set(LP2_RECOMPILER_DEPENDS "")
    else()
        set(LP2_RECOMPILER $<TARGET_FILE:XenonRecomp>)
        set(LP2_RECOMPILER_DEPENDS XenonRecomp)
    endif()
    add_custom_target(recompile
        COMMAND ${CMAKE_COMMAND} -E make_directory ${LP2_GENERATED_DIR}
        COMMAND ${LP2_RECOMPILER} ${LP2_ROOT}/config/LP2_config.toml ${XR_DIR}/XenonUtils/ppc_context.h
        WORKING_DIRECTORY ${LP2_ROOT}/config
        DEPENDS ${LP2_RECOMPILER_DEPENDS}
        COMMENT "Recompiling game/extracted/default.xex into generated/ppc (re-run CMake configure afterwards)"
        VERBATIM)
endif()

# Only the recompiler tools (the native half of a cross build).
option(LP2_HOST_TOOLS_ONLY "Configure only XenonRecomp / XenonAnalyse" OFF)
if(LP2_HOST_TOOLS_ONLY)
    return()
endif()

# ---------------------------------------------------------------------------
# Renderer: Xenia's GPU emulation (Vulkan)
# ---------------------------------------------------------------------------
option(LP2_RENDERER "Build the Vulkan renderer (Xenia's GPU emulation)" ON)
if(LP2_RENDERER)
    include(cmake/xenia.cmake)
endif()

include(cmake/sdl.cmake)

# ---------------------------------------------------------------------------
# Lost Planet 2 Launcher: settings window that edits lostplanet2.ini and starts the game (Windows)
# ---------------------------------------------------------------------------
if(WIN32)
    enable_language(RC)
    add_executable(LostPlanet2Launcher WIN32 launcher/launcher.cpp launcher/launcher.rc)
    set_target_properties(LostPlanet2Launcher PROPERTIES RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/runtime)
    target_compile_definitions(LostPlanet2Launcher PRIVATE UNICODE _UNICODE WIN32_LEAN_AND_MEAN)
    target_include_directories(LostPlanet2Launcher PRIVATE ${LP2_VERSION_INCLUDE} ${CMAKE_SOURCE_DIR}/runtime/src)
    # The launcher's banner (the project's own art, not the game's) goes next to it, if there is one.
    if(EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/launcher/launcher_banner.jpg)
    add_custom_command(TARGET LostPlanet2Launcher POST_BUILD
        COMMAND ${CMAKE_COMMAND} -E copy_if_different ${CMAKE_CURRENT_SOURCE_DIR}/launcher/launcher_banner.jpg
                $<TARGET_FILE_DIR:LostPlanet2Launcher>/launcher_banner.jpg)
    endif()
    target_link_libraries(LostPlanet2Launcher PRIVATE comctl32 comdlg32 shell32 winhttp advapi32 winmm ole32 windowscodecs uuid dxgi gdiplus)
    if(LP2_HAVE_SDL)   # controllers in the launcher, as in the game
        target_link_libraries(LostPlanet2Launcher PRIVATE SDL2::SDL2-static)
        target_compile_definitions(LostPlanet2Launcher PRIVATE LAUNCHER_HAVE_SDL=1)
    endif()
    # Icon: launcher/game.ico, or your own launcher/launcher.ico (not in git) instead.
    if(EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/launcher/launcher.ico)
        set_source_files_properties(launcher/launcher.rc PROPERTIES COMPILE_DEFINITIONS LP2_LAUNCHER_ICON
                                    OBJECT_DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/launcher/launcher.ico;${CMAKE_CURRENT_SOURCE_DIR}/launcher/versioninfo.rc")
    else()
        set_source_files_properties(launcher/launcher.rc PROPERTIES
                                    OBJECT_DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/launcher/game.ico;${CMAKE_CURRENT_SOURCE_DIR}/launcher/versioninfo.rc")
    endif()
    set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/launcher)
    target_compile_definitions(LostPlanet2Launcher PRIVATE LP2_VI_LAUNCHER)
    if(MINGW)
        # Release builds drop the symbol/debug sections (smaller, fewer antivirus false positives).
        target_link_options(LostPlanet2Launcher PRIVATE -municode $<$<CONFIG:Release>:-s>)
    elseif(MSVC)
        target_link_options(LostPlanet2Launcher PRIVATE /MANIFEST:NO)
    endif()
endif()

# ---------------------------------------------------------------------------
# Lost Planet 2 Setup: downloads the tools and the source, builds from the player's ISO
# (Windows). Contains nothing from the game; published with each release.
# ---------------------------------------------------------------------------
if(WIN32)
    add_executable(LostPlanet2Setup WIN32 launcher/setup.cpp launcher/launcher.rc)
    set_target_properties(LostPlanet2Setup PROPERTIES RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/runtime)
    target_compile_definitions(LostPlanet2Setup PRIVATE UNICODE _UNICODE WIN32_LEAN_AND_MEAN)
    target_include_directories(LostPlanet2Setup PRIVATE ${LP2_VERSION_INCLUDE})
    target_compile_definitions(LostPlanet2Setup PRIVATE LP2_VI_SETUP)
    target_link_libraries(LostPlanet2Setup PRIVATE comctl32 comdlg32 shell32 ole32 uuid winhttp windowscodecs)
    if(MINGW)
        # One file that runs anywhere (no libc++ / unwind DLLs next to it).
        target_link_options(LostPlanet2Setup PRIVATE -municode -static $<$<CONFIG:Release>:-s>)
    elseif(MSVC)
        # launcher.rc carries the manifest; don't let the linker add a second one.
        target_link_options(LostPlanet2Setup PRIVATE /MANIFEST:NO)
    endif()
endif()

# ---------------------------------------------------------------------------
# Runtime (only once the generated code exists)
# ---------------------------------------------------------------------------
if(EXISTS ${LP2_GENERATED_DIR}/ppc_func_mapping.cpp)
    add_subdirectory(runtime)
else()
    message(WARNING
        "generated/ppc/ does not exist yet, so the game itself is not part of this build.\n"
        "  1. python tools/prepare_game.py <your Lost Planet 2 .iso>\n"
        "  2. cmake --build build --target recompile\n"
        "  3. cmake build   (re-configure; the LostPlanet2Recomp target appears)\n"
        "  4. cmake --build build")
endif()
