#pragma once

#include <stdbool.h>
#include <stdint.h>
#include <string.h>

#include "quantum_keycodes.h"

#define PROGMEM
#define memcpy_P memcpy
#define dprintf(...) ((void)0)

typedef struct {
    struct {
        bool pressed;
    } event;
} keyrecord_t;

void tap_code16(uint16_t code);
void send_string(const char *text);
