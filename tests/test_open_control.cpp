#include "../onx_open_control.h"
#include <cassert>
#include <string>
#include <vector>

int main() {
  const std::vector<std::string> slots{"light.office", "media_player.office", " Media_Player.Kitchen ",
                                       "media_player.office", ""};
  auto at = [&](int i) { return slots[i]; };
  const int count = static_cast<int>(slots.size());

  assert(onx_open_control::find_slot(count, at, "light.office") == 0);
  // The first slot wins when an entity appears twice.
  assert(onx_open_control::find_slot(count, at, "media_player.office") == 1);
  // Case and surrounding spaces are ignored on both sides.
  assert(onx_open_control::find_slot(count, at, "media_player.kitchen") == 2);
  assert(onx_open_control::find_slot(count, at, "  LIGHT.OFFICE ") == 0);
  // Unknown and empty requests match nothing, including an empty slot.
  assert(onx_open_control::find_slot(count, at, "switch.fan") == -1);
  assert(onx_open_control::find_slot(count, at, "") == -1);
  assert(onx_open_control::find_slot(count, at, "   ") == -1);
  // Slots past the active count are not searched.
  assert(onx_open_control::find_slot(1, at, "media_player.office") == -1);
  assert(onx_open_control::find_slot(0, at, "light.office") == -1);
  return 0;
}
