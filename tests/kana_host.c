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
        case KC_LEFT: fputs("<Left>", stdout); break;
        default: printf("<0x%04x>", (unsigned)code); break;
    }
}

void send_string(const char *text) {
    fputs(text, stdout);
}

int main(int argc, char **argv) {
    for (int i = 1; i < argc; i++) {
        const char *event = argv[i];
        if (*event != '+' && *event != '-') {
            fprintf(stderr, "Expected + for press or - for release: %s\n", event);
            return EXIT_FAILURE;
        }

        uint16_t code;
        if (strcmp(event + 1, "left") == 0) {
            code = KC_LEFT;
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
        if (process_cotouch(code, &record) && record.event.pressed) {
            tap_code16(code);
        }
    }
    return EXIT_SUCCESS;
}
