#pragma once
#include <cctype>
#include <string>

// Home Assistant's open_control action: open the slot that controls an entity.
namespace onx_open_control {

inline std::string normalize(const std::string &value) {
  size_t start = 0, end = value.size();
  while (start < end && std::isspace(static_cast<unsigned char>(value[start]))) ++start;
  while (end > start && std::isspace(static_cast<unsigned char>(value[end - 1]))) --end;
  std::string out = value.substr(start, end - start);
  for (char &c : out) c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
  return out;
}

// First slot below count whose entity matches, or -1. entity_at(i) returns the
// slot's configured entity id.
template<typename EntityAt>
int find_slot(int count, EntityAt entity_at, const std::string &entity) {
  const std::string wanted = normalize(entity);
  if (wanted.empty()) return -1;
  for (int i = 0; i < count; ++i)
    if (normalize(entity_at(i)) == wanted) return i;
  return -1;
}

}  // namespace onx_open_control
