# Copyright 2026 Khalil Estell and the libhal contributors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

cmake_minimum_required(VERSION 4.5)

project(libhal-storage LANGUAGES CXX)

# libhal cmake utilities from libhal-cmake-util
# Source: https://github.com/libhal/libhal-cmake-util
find_package(LibhalCMakeUtil REQUIRED)

find_package(libhal REQUIRED)
find_package(libhal-util REQUIRED)

libhal_project_init()
libhal_add_library(storage
    MODULES
        modules/hal.storage.cppm
)

target_link_libraries(storage
    PUBLIC
        libhal::libhal
        libhal::util
)

libhal_apply_compile_options(storage)
libhal_install_library(storage NAMESPACE libhal PACKAGE_NAME libhal-storage)
libhal_add_tests(storage
    TEST_NAMES
        main
    LINK_LIBRARIES
        libhal::libhal
        libhal::util
    PACKAGES
        libhal
        libhal-util
)
