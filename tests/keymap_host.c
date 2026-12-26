#include <stdio.h>

#include "qmk_host.h"

layer_state_t layer_state;
bool keymap_host_scrolling;
// Keyball can restore an enabled Auto Mouse setting before the user hook runs.
bool keymap_host_auto_mouse_enabled = true;
bool keymap_host_windows_mode;
uint16_t keymap_host_lookup_code;
static uint8_t host_mods;

uint8_t get_highest_layer(layer_state_t state) {
    uint8_t highest = 0;
    while (state >>= 1) {
        highest++;
    }
    return highest;
}

bool layer_state_cmp(layer_state_t state, uint8_t layer) {
    return state ? (state & (UINT32_C(1) << layer)) != 0 : layer == 0;
}

bool layer_state_is(uint8_t layer) {
    return layer_state_cmp(layer_state, layer);
}

void layer_off(uint8_t layer) {
    layer_state = layer_state_set_user(layer_state & ~(UINT32_C(1) << layer));
}

void layer_on(uint8_t layer) {
    layer_state = layer_state_set_user(layer_state | (UINT32_C(1) << layer));
}

void keyball_set_scroll_mode(bool enabled) { keymap_host_scrolling = enabled; }
void set_auto_mouse_enable(bool enabled) { keymap_host_auto_mouse_enabled = enabled; }

// These board services have no effect in the keyboard-event scenarios.
uint32_t eeconfig_read_user(void) { return keymap_host_windows_mode ? 1 : 0; }
void eeconfig_update_user(uint32_t value) { (void)value; }
void clear_keyboard(void) {}
uint8_t get_mods(void) { return host_mods; }

static void log_key_event(bool pressed, uint8_t code) {
    const char *name = code == KC_LALT ? "OPT" :
                       code == KC_LGUI ? "CMD" :
                       code == KC_LSFT ? "SHIFT" :
                       code == KC_TAB ? "TAB" : "OTHER";
    printf("%s%s ", pressed ? "+" : "-", name);
}

void register_code(uint8_t code) {
    log_key_event(true, code);
    if (IS_MODIFIER_KEYCODE(code)) host_mods |= (uint8_t)(1u << (code & 0x07));
}

void unregister_code(uint8_t code) {
    log_key_event(false, code);
    if (IS_MODIFIER_KEYCODE(code)) host_mods &= (uint8_t)~(1u << (code & 0x07));
}

uint16_t keycode_at_keymap_location(uint8_t layer, uint8_t row, uint8_t col) {
    (void)layer;
    (void)row;
    (void)col;
    return keymap_host_lookup_code;
}
