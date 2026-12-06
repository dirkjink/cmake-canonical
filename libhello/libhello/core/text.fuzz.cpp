#include <libhello/core/text.hpp>

#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <string>
#include <string_view>

// libFuzzer's entry point; the name is fixed by libFuzzer.
// NOLINTNEXTLINE(readability-identifier-naming)
extern "C" int LLVMFuzzerTestOneInput(const std::uint8_t* data,
                                      std::size_t size) {
  // What is tested: hello::core::enclose() with arbitrary bytes as prefix,
  //   text and suffix, embedded zero bytes included.
  // Success criteria: the result is exactly prefix + text + suffix: its size
  //   is the sum of the three sizes, it starts with the prefix, continues
  //   with the text and ends with the suffix.
  // Why it matters: enclose() builds every greeting from a name the user
  //   supplies; no input may make it drop, reorder or overrun bytes.
  //
  // Given: the input split into three parts of a third each
  // libFuzzer's interface takes unsigned bytes; the text is char.
  // NOLINTNEXTLINE(cppcoreguidelines-pro-type-reinterpret-cast)
  const std::string_view input(reinterpret_cast<const char*>(data), size);
  const std::size_t third = input.size() / 3;
  const std::string_view prefix = input.substr(0, third);
  const std::string_view text = input.substr(third, third);
  const std::string_view suffix = input.substr(2 * third);

  // When
  const std::string result = hello::core::enclose(prefix, text, suffix);

  // Then
  const std::string_view out = result;
  if (out.size() != prefix.size() + text.size() + suffix.size() ||
      !out.starts_with(prefix) ||
      out.substr(prefix.size(), text.size()) != text ||
      !out.ends_with(suffix)) {
    std::abort();
  }
  return 0;
}
