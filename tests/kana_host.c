#include <stdio.h>
#include <stdlib.h>

#include "qmk_host.h"
#include "co_touch.h"

void tap_code16(uint16_t code) {
    // QMK's register_code does not send HID keys for these internal codes.
    if (code == KC_NO || code == KC_TRNS) {
        return;
    }
    if (code >= KC_A && code <= KC_Z) {
        putchar('a' + code - KC_A);
        return;
    }

    switch (code) {
        case JP_COMM: putchar(','); break;
        case JP_DOT: putchar('.'); break;
        case JP_LABK: putchar('<'); break;
        case JP_RABK: putchar('>'); break;
        case JP_MINS: putchar('-'); break;
        case JP_SLSH: putchar('/'); break;
        case JP_ASTR: putchar('*'); break;
        case JP_TILD: putchar('~'); break;
        case KC_SPC: putchar(' '); break;
        case KC_BSPC: fputs("<Backspace>", stdout); break;
        case KC_DEL: fputs("<Delete>", stdout); break;
        case C(KC_X): fputs("<Ctrl+X>", stdout); break;
        case G(KC_V): fputs("<Cmd+V>", stdout); break;
        case KC_LNG1: fputs("<JPN>", stdout); break;
        case KC_LNG2: fputs("<ENG>", stdout); break;
        case KC_ESC: fputs("<Esc>", stdout); break;
        case KC_LEFT: fputs("<Left>", stdout); break;
        case S(KC_LEFT): fputs("<Shift+Left>", stdout); break;
        case KC_PGDN: fputs("<PageDown>", stdout); break;
        default: printf("<0x%04x>", (unsigned)code); break;
    }
}

void send_string(const char *text) {
    fputs(text, stdout);
}

int main(int argc, char **argv) {
    if (argc == 3 && strcmp(argv[1], "--translate-f8") == 0) {
        keymap_host_windows_mode = strcmp(argv[2], "windows") == 0;
        keymap_host_lookup_code = KC_F8;
        keyboard_post_init_user();
        uint16_t translated = keymap_key_to_keycode(4, (keypos_t){0, 0}); // CMD
        bool correct = keymap_host_windows_mode ? translated == KC_F8 : translated == G(S(KC_4));
        puts(correct ? "ok" : "incorrect");
        return correct ? EXIT_SUCCESS : EXIT_FAILURE;
    }

    // Keymap mode exercises the real hooks with mocked QMK layer transitions.
    bool shortcuts_mode = argc > 1 && strcmp(argv[1], "--shortcuts") == 0;
    bool keymap_mode = shortcuts_mode || (argc > 1 && strcmp(argv[1], "--keymap") == 0);
    bool japanese_active = true;
    if (shortcuts_mode) keyboard_post_init_user();
    for (int i = keymap_mode ? 2 : 1; i < argc; i++) {
        const char *event = argv[i];
        if (shortcuts_mode) {
            uint16_t code;
            if (strcmp(event + 1, "option") == 0) {
                code = KC_LALT;
            } else if (strcmp(event + 1, "shift") == 0) {
                code = KC_LSFT;
            } else if (strcmp(event + 1, "tab") == 0) {
                code = LT(4, KC_TAB);
            } else {
                fprintf(stderr, "Expected option, shift, or tab shortcut event: %s\n", event);
                return EXIT_FAILURE;
            }
            if (*event != '+' && *event != '-') {
                fprintf(stderr, "Expected a +key/-key shortcut event: %s\n", event);
                return EXIT_FAILURE;
            }
            keyrecord_t record = {.event = {.pressed = *event == '+'}};
            bool passed = process_record_user(code, &record);
            if (passed) {
                if (record.event.pressed) register_code((uint8_t)code);
                else unregister_code((uint8_t)code);
            }
            continue;
        }
        if (strcmp(event, "overlay") == 0) {
            if (keymap_mode) layer_on(2);  // SYM
            japanese_active = false;
            continue;
        }
        if (keymap_mode && strcmp(event, "cmd") == 0) {
            layer_on(4);  // CMD
            continue;
        }
        if (strcmp(event, "jpn") == 0) {
            if (keymap_mode) layer_state = layer_state_set_user(UINT32_C(1) << 1);
            japanese_active = true;
            continue;
        }
        if (strcmp(event, "eng") == 0) {
            if (keymap_mode) {
                layer_state = layer_state_set_user(UINT32_C(1));
            } else {
                cotouch_end_input();
            }
            japanese_active = false;
            continue;
        }
        if (keymap_mode && strcmp(event, "scan") == 0) {
            matrix_scan_user();
            continue;
        }
        if (keymap_mode && strcmp(event, "scroll") == 0) {
            fputs(keymap_host_scrolling ? "<Scroll>" : "<Pointer>", stdout);
            continue;
        }
        if (keymap_mode && strcmp(event, "init") == 0) {
            keyboard_post_init_user();
            fputs(keymap_host_auto_mouse_enabled ? "<AutoMouseOn>" : "<AutoMouseOff>", stdout);
            continue;
        }
        if (*event != '+' && *event != '-') {
            fprintf(stderr, "Expected jpn, overlay, eng, or a +key/-key event: %s\n", event);
            return EXIT_FAILURE;
        }

        uint16_t code;
        if (strcmp(event + 1, "left") == 0) {
            code = KC_LEFT;
        } else if (strcmp(event + 1, "shift-left") == 0) {
            code = S(KC_LEFT);
        } else if (strcmp(event + 1, "page-down") == 0) {
            code = KC_PGDN;
        } else if (strcmp(event + 1, "delete") == 0) {
            code = KC_DEL;
        } else if (strcmp(event + 1, "ctrl-x") == 0) {
            code = C(KC_X);
        } else if (strcmp(event + 1, "cmd-v") == 0) {
            code = G(KC_V);
        } else if (strcmp(event + 1, "esc") == 0) {
            code = KC_ESC;
        } else if (strcmp(event + 1, "q") == 0) {
            code = KC_Q;
        } else {
            char *end;
            long index = strtol(event + 1, &end, 10);
            if (end == event + 1 || *end != '\0' || index < 0 || index > CT_29 - CT_00) {
                fprintf(stderr, "Expected a CT key index from 0 to 29: %s\n", event);
                return EXIT_FAILURE;
            }
            code = CT_00 + index;
        }

        keyrecord_t record = {.event = {.pressed = *event == '+'}};
        bool passed = keymap_mode ? process_record_user(code, &record)
                                  : process_cotouch(code, &record, japanese_active);
        if (passed && record.event.pressed) {
            tap_code16(code);
        }
    }
    return EXIT_SUCCESS;
}
