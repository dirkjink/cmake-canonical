// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: MIT

#include <phrasec/translate.hpp>

#include <cstddef>
#include <cstdlib>
#include <exception>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <span>
#include <stdexcept>
#include <string>
#include <string_view>

namespace {
std::string read(const std::filesystem::path& path) {
  std::ifstream file(path, std::ios::binary);
  std::string text{std::istreambuf_iterator<char>(file), {}};
  if (!file) {
    throw std::runtime_error("cannot read " + path.string());
  }
  return text;
}

void write(const std::filesystem::path& path, std::string_view text) {
  std::ofstream file(path, std::ios::binary);
  file << text << std::flush;
  if (!file) {
    throw std::runtime_error("cannot write " + path.string());
  }
}
}  // namespace

// phrasec <root> <output root> <input>
//
// Translates <root>/<input> into <output root>/<input>.hpp and
// <output root>/<input>.cpp (phrasec/translate.hpp describes the language).
// Both names follow from the input's name, so a build can declare them
// before the program runs (rule CMK-20). A malformed input writes nothing.
int main(int argc, char** argv) {
  try {
    const std::span<char* const> args(argv, static_cast<std::size_t>(argc));
    if (args.size() != 4) {
      throw std::runtime_error("usage: phrasec <root> <output root> <input>");
    }
    const std::string input = args[3];
    const std::string text = read(std::filesystem::path(args[1]) / input);
    const phrasec_app::Sources sources = phrasec_app::translate(text, input);

    const std::filesystem::path output = std::filesystem::path(args[2]) / input;
    std::filesystem::create_directories(output.parent_path());
    write(output.string() + ".hpp", sources.header);
    write(output.string() + ".cpp", sources.source);
  } catch (const std::exception& error) {
    std::cerr << "phrasec: " << error.what() << '\n';
    return EXIT_FAILURE;
  }
  return EXIT_SUCCESS;
}
