#pragma once

#include <stdbool.h>
#include <stdint.h>
#include <string.h>

#include "quantum_keycodes.h"
#include "modifiers.h"

#define PROGMEM
#define memcpy_P memcpy
#define dprintf(...) ((void)0)

typedef struct {
    struct {
        bool pressed;
    } event;
    struct {
        uint8_t count;
    } tap;
} keyrecord_t;

#define MATRIX_ROWS 1
#define MATRIX_COLS 1
// Host scenarios feed resolved keycodes directly. The AVR build checks the real layout.
#define LAYOUT_universal(...) {{KC_NO}}

typedef uint32_t layer_state_t;
typedef struct {
    uint8_t row;
    uint8_t col;
} keypos_t;

extern layer_state_t layer_state;
extern bool keymap_host_scrolling;
extern bool keymap_host_auto_mouse_enabled;
extern bool keymap_host_windows_mode;
extern uint16_t keymap_host_lookup_code;
layer_state_t layer_state_set_user(layer_state_t state);
uint8_t get_highest_layer(layer_state_t state);
bool layer_state_is(uint8_t layer);
bool layer_state_cmp(layer_state_t state, uint8_t layer);
void layer_off(uint8_t layer);
void layer_on(uint8_t layer);
void keyball_set_scroll_mode(bool enabled);
void set_auto_mouse_enable(bool enabled);
void keyboard_post_init_user(void);
uint16_t keycode_at_keymap_location(uint8_t layer, uint8_t row, uint8_t col);
uint16_t keymap_key_to_keycode(uint8_t layer, keypos_t key);
uint32_t eeconfig_read_user(void);
void eeconfig_update_user(uint32_t value);
void clear_keyboard(void);
uint8_t get_mods(void);
void register_code(uint8_t code);
void unregister_code(uint8_t code);
bool process_record_user(uint16_t keycode, keyrecord_t *record);
void matrix_scan_user(void);
void tap_code16(uint16_t code);
void send_string(const char *text);
