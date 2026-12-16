#pragma once
#include <cstring>
#include "lvgl.h"
#include "onx_emoji.h"

// Avoid reallocating label buffers or invalidating image caches for unchanged UI.
namespace onx_render {
inline void style_number(lv_obj_t *widget, lv_style_prop_t prop, int32_t number,
                         lv_style_selector_t selector) {
  lv_style_value_t old;
  if (lv_obj_get_local_style_prop(widget, prop, &old, selector) == LV_STYLE_RES_FOUND && old.num == number) return;
  lv_style_value_t value{}; value.num = number;
  lv_obj_set_local_style_prop(widget, prop, value, selector);
}
inline void style_text_font(lv_obj_t *widget, const lv_font_t *font, lv_style_selector_t selector) {
  lv_style_value_t old;
  if (lv_obj_get_local_style_prop(widget, LV_STYLE_TEXT_FONT, &old, selector) == LV_STYLE_RES_FOUND) {
    if (old.ptr == font) return;
    // label() installs a colour-emoji wrapper for this same underlying font.
    for (const auto &entry : onx_emoji::fonts)
      if (old.ptr == entry.color && font == entry.original) return;
  }
  lv_obj_set_style_text_font(widget, font, selector);
}

inline void label(lv_obj_t *widget, const char *text) {
  onx_emoji::set_label(widget, text);
}
// Wrap a value onto at most two lines: the large font when it fits, else the
// small one, ending in "…" if still too long. The text is centred vertically in
// the two-line box of the large font that starts at y.
inline void wrap_value(lv_obj_t *widget, const char *text, int32_t y, int32_t width,
                       const lv_font_t *large, const lv_font_t *small) {
  const int32_t box = 2 * lv_font_get_line_height(large);
  lv_point_t size;
  lv_text_get_size(&size, text, large, 0, 0, width, LV_TEXT_FLAG_NONE);
  const lv_font_t *font = large;
  if (size.y > box) {
    font = small;
    lv_text_get_size(&size, text, small, 0, 0, width, LV_TEXT_FLAG_NONE);
  }
  const int32_t lines_height = 2 * lv_font_get_line_height(font);
  const int32_t height = size.y < lines_height ? size.y : lines_height;
  lv_obj_set_style_text_font(widget, font, 0);
  lv_label_set_long_mode(widget, LV_LABEL_LONG_DOT);
  lv_obj_set_width(widget, width);
  lv_obj_set_height(widget, height);
  lv_obj_set_y(widget, y + (box - height) / 2);
}
inline void image(lv_obj_t *widget, const void *source) {
  if (lv_img_get_src(widget) != source) lv_img_set_src(widget, source);
}
// Share the Settings list appearance with other rotary menus.
inline void settings_roller(lv_obj_t *roller,const lv_font_t *normal_font,const lv_font_t *selected_font,
                            bool reserve_arrow=true) {
  lv_obj_set_style_bg_opa(roller,LV_OPA_TRANSP,LV_PART_MAIN);
  lv_obj_set_style_border_width(roller,0,LV_PART_MAIN);
  lv_obj_set_style_text_color(roller,lv_color_hex(0x4D4D4D),LV_PART_MAIN);
  lv_obj_set_style_text_font(roller,normal_font,LV_PART_MAIN);
  lv_obj_set_style_text_line_space(roller,15,LV_PART_MAIN);
  lv_obj_set_style_bg_color(roller,lv_color_hex(0x3D3D3D),LV_PART_SELECTED);
  lv_obj_set_style_bg_opa(roller,LV_OPA_COVER,LV_PART_SELECTED);
  lv_obj_set_style_radius(roller,15,LV_PART_SELECTED);
  lv_obj_set_style_text_color(roller,lv_color_white(),LV_PART_SELECTED);
  lv_obj_set_style_text_font(roller,selected_font,LV_PART_SELECTED);
  lv_obj_set_style_pad_left(roller,20,LV_PART_SELECTED);
  lv_obj_set_style_pad_right(roller,reserve_arrow?40:20,LV_PART_SELECTED);
}

}
