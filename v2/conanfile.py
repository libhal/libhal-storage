#!/usr/bin/python
#
# Copyright 2026 Khalil Estell and the libhal contributors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from conan import ConanFile
from conan.tools.cmake import CMake, cmake_layout, CMakeToolchain, CMakeDeps
from conan.tools.files import copy
from conan.errors import ConanInvalidConfiguration
from conan.tools.build import check_min_cppstd
from conan.tools.scm import Version
from pathlib import Path


# 2.33.0 is the first release that knows clang 23
required_conan_version = ">=2.33.0"


class libhal_storage_conan(ConanFile):
    name = "libhal-storage"
    license = "Apache-2.0"
    url = "https://github.com/libhal/libhal-storage"
    homepage = "https://github.com/libhal/libhal-storage"
    description = ("Device drivers for persistent storage, such as SD "
                   "cards, flash chips and eMMC, for libhal 5")
    topics = ("storage", "sd-card", "flash", "emmc", "libhal", "driver")
    settings = "compiler", "build_type", "os", "arch"
    exports_sources = "modules/*", "src/*", "tests/*", "CMakeLists.txt"
    package_type = "static-library"
    shared = False

    @property
    def _min_cppstd(self):
        return "23"

    def _validate_compiler_version(self):
        """Only LLVM 23 and newer is supported for now"""
        compiler = str(self.settings.compiler)
        version = str(self.settings.compiler.version)
        if compiler != "clang":
            raise ConanInvalidConfiguration(
                f"Compiler {compiler} is not supported, use LLVM 23 or newer")
        if Version(version) < "23":
            raise ConanInvalidConfiguration(
                "LLVM 23 or newer is required for libhal-storage")

    def validate(self):
        if self.settings.get_safe("compiler.cppstd"):
            check_min_cppstd(self, self._min_cppstd)

        self._validate_compiler_version()

    def build_requirements(self):
        self.tool_requires("cmake/[^4.5.0]")
        self.tool_requires("ninja/[^1.3.0]")
        self.test_requires("boost-ext-ut/2.3.1")
        self.tool_requires("libhal-cmake-util/[^5.0.17]")

    def requirements(self):
        # libhal 5 and libhal-util 6 are only released as pre-releases
        # (alpha.N) so far. Remove include_prerelease once they are published.
        self.requires("libhal/[>=5.0.0-alpha.50 <6, include_prerelease]",
                      transitive_headers=True)
        self.requires("libhal-util/[>=6.0.0-alpha.33 <7, include_prerelease]",
                      transitive_headers=True)

    def layout(self):
        build_path = Path("build") / (
            str(self.settings.arch) + "-" +
            str(self.settings.os) + "-" +
            str(self.settings.compiler) + "-" +
            str(self.settings.compiler.version)
        )
        cmake_layout(self, build_folder=str(build_path))

    def export_sources(self):
        # These files are in the root of the repository.
        root = Path(self.recipe_folder).parent
        copy(self, "LICENSE", src=root, dst=self.export_sources_folder)
        copy(self, "NOTICE", src=root, dst=self.export_sources_folder)

    def set_version(self):
        # Use latest if not specified via command line
        if not self.version:
            self.version = "latest"

    def generate(self):
        tc = CMakeToolchain(self)
        tc.generator = "Ninja"
        tc.generate()

        deps = CMakeDeps(self)
        deps.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()
        if not self.conf.get("tools.build:skip_test", default=False):
            cmake.ctest(["--output-on-failure"])

    def package(self):
        cmake = CMake(self)
        cmake.install()

        copy(self, "LICENSE",
             dst=Path(self.package_folder) / "licenses",
             src=self.source_folder)
        copy(self, "NOTICE",
             dst=Path(self.package_folder) / "licenses",
             src=self.source_folder)

    def package_info(self):
        # DISABLE Conan's config file generation
        self.cpp_info.set_property("cmake_find_mode", "none")
        # Tell CMake to include this directory in its search path
        self.cpp_info.builddirs.append("lib/cmake")
