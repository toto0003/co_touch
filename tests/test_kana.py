"""Run the kana input engine on the host using the workspace's QMK keycodes."""

from itertools import permutations
import os
from pathlib import Path
import shlex
import subprocess
import tempfile
import unittest


TESTS = Path(__file__).resolve().parent
REPO = TESTS.parent
QMK = REPO.parent / "qmk" / "quantum"

# Expected romaji and JIS symbols for the documented JPN layout, in CT order.
# Each group is one physical row, left half followed by right half.
UNSHIFTED = (
    "<- ", "ko", "ki", "wo", "/", "*", "ma", "na", "ru", "-> ",
    "to", "si", ",", "ka", "ni", "ku", "i", ".", "nn", "-",
    "o", "mo", "xtu", "te", "ha", "tu", "no", "u", "ta", "so",
)
SHIFTED = (
    "", "ri", "e", "ti", "", "", "he", "ya", "sa", "",
    "mi", "ra", "re", "a", "ke", "ro", "su", "re", "yo", "~",
    "se", "hu", "hi", "wa", "me", "mu", "ho", "ne", "yu", "nu",
)

FIXED_PHRASES = {
    12: {7: "masu", 12: "onegai", 17: "masita", 18: "masenn", 19: "masyou"},
    17: {
        1: "wakari", 3: "tyotto", 8: "desu", 10: "kedo,", 11: "osiete",
        12: "arigatougozaimasu", 14: "niha?", 15: "kudasai", 17: "desita",
        19: "desyouka?", 25: "itasimasu.", 29: "sumimasenn",
    },
}


def overlapped_events(press_order, release_order):
    presses = [f"+{key:02}" for key in press_order]
    releases = [f"-{key:02}" for key in release_order]
    return " ".join(presses + releases)


class KanaRunner(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (QMK / "quantum_keycodes.h").is_file():
            raise RuntimeError("QMK が見つかりません。README の初回セットアップを参照してください。")

        build = tempfile.TemporaryDirectory(prefix="co-touch-kana-")
        cls.addClassCleanup(build.cleanup)
        cls.binary = Path(build.name) / "kana_host"
        # Compile the real keymap hooks without pulling in AVR/USB headers.
        headers = Path(build.name) / "include"
        keymap_lib = headers / "lib" / "co_touch"
        keymap_lib.mkdir(parents=True)
        (keymap_lib / "co_touch.h").symlink_to(REPO / "lib" / "co_touch.h")
        for header in ("quantum.h", "keymap_introspection.h", "sendstring_japanese.h"):
            (headers / header).write_text('#include "qmk_host.h"\n')
        subprocess.run(
            [
                *shlex.split(os.environ.get("CC", "cc")),
                "-std=gnu11",
                "-fsanitize=undefined",
                "-fno-sanitize-recover=undefined",
                '-DQMK_KEYBOARD_H="qmk_host.h"',
                "-I", str(TESTS),
                "-I", str(headers),
                "-I", str(REPO / "lib"),
                "-I", str(QMK),
                "-I", str(QMK / "keymap_extras"),
                "-I", str(QMK / "sequencer"),
                str(REPO / "lib" / "co_touch.c"),
                str(REPO / "keyball39" / "keymap.c"),
                str(TESTS / "kana_host.c"),
                str(TESTS / "keymap_host.c"),
                "-o", str(cls.binary),
            ],
            check=True,
        )

    def assert_output(self, events, expected):
        # A new process starts with empty kana state for every case.
        result = subprocess.run(
            [self.binary, *events.split()], capture_output=True, text=True, timeout=5
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, expected)


class ShortcutTests(KanaRunner):
    def assert_shortcut_events(self, events, expected):
        result = subprocess.run(
            [self.binary, "--shortcuts", *events.split()],
            capture_output=True, text=True, timeout=5
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), expected)

    def test_mac_option_tab_holds_command_until_option_is_released(self):
        self.assert_shortcut_events(
            "+option +tab -tab -option",
            "+OPT -OPT +CMD +TAB -TAB -CMD",
        )

    def test_mac_option_tab_can_cycle_multiple_apps(self):
        self.assert_shortcut_events(
            "+option +tab -tab +tab -tab -option",
            "+OPT -OPT +CMD +TAB -TAB +TAB -TAB -CMD",
        )

    def test_mac_option_shift_tab_keeps_shift_for_reverse_switching(self):
        self.assert_shortcut_events(
            "+shift +option +tab -tab -option -shift",
            "+SHIFT +OPT -OPT +CMD +TAB -TAB -CMD -SHIFT",
        )

    def test_mac_option_without_tab_remains_option(self):
        self.assert_shortcut_events("+option -option", "+OPT -OPT")

    def test_cmd_layer_f8_is_mac_screenshot_and_stays_f8_on_windows(self):
        for mode in ("mac", "windows"):
            with self.subTest(mode=mode):
                result = subprocess.run(
                    [self.binary, "--translate-f8", mode],
                    capture_output=True, text=True, timeout=5
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), "ok")


class KanaTests(KanaRunner):
    def test_single_kana_is_sent_on_release(self):
        for key, expected in enumerate(UNSHIFTED):
            with self.subTest(key=key, event="press"):
                self.assert_output(f"+{key:02}", "")
            with self.subTest(key=key, event="release"):
                self.assert_output(f"+{key:02} -{key:02}", expected)

    def test_opposite_hand_kana_shift(self):
        for key, expected in enumerate(SHIFTED):
            shift = 17 if key % 10 < 5 else 12
            with self.subTest(key=key, shift=shift):
                self.assert_output(f"+{shift:02} +{key:02} -{key:02} -{shift:02}", expected)

    def test_releasing_shift_first_still_emits_shifted_kana(self):
        for events, expected in (("+12 +06 -12 -06 +06 -06", "hema"),
                                 ("+17 +01 -17 -01 +01 -01", "riko")):
            with self.subTest(events=events):
                self.assert_output(events, expected)

    def test_kana_shift_works_in_both_press_and_release_orders(self):
        for key, shift, expected in ((6, 12, "he"), (1, 17, "ri")):
            for press_order in permutations((key, shift)):
                for release_order in permutations((key, shift)):
                    with self.subTest(press=press_order, release=release_order):
                        self.assert_output(overlapped_events(press_order, release_order), expected)

    def test_late_shift_does_not_change_emitted_kana_or_same_hand(self):
        self.assert_output("+06 -06 +12 -12", "ma,")
        self.assert_output("+01 +12 +06 -01 -06 -12", "kohe")

    def test_kana_shift_released_under_overlay(self):
        for events, expected in (
            ("+12 +06 overlay -06 -12 jpn +06 -06", "hema"),
            ("+17 +01 overlay -17 -01 jpn +01 -01", "riko"),
        ):
            with self.subTest(events=events):
                self.assert_output(events, expected)

    def test_held_shift_survives_temporary_overlay(self):
        self.assert_output("+12 overlay jpn +06 -06 -12 +06 -06", "hema")

    def test_pending_kana_is_sent_when_released_under_overlay(self):
        self.assert_output("+01 +06 overlay -06 -01", "koma")
        self.assert_output("+01 +06 overlay -06 -01 jpn +08 -08", "komaru")

    def test_ignored_overlay_press_does_not_emit_on_release_in_jpn(self):
        self.assert_output("overlay +12 jpn -12 +13 -13", "ka")
        self.assert_output("+01 overlay +17 jpn -17", "")

    def test_leaving_jpn_flushes_pending_kana_and_clears_state(self):
        for events, expected in (
            ("+01 +06 eng -01 -06 jpn +08 -08", "komaru"),
            ("+12 +06 eng jpn -12 -06 +06 -06", "hema"),
            ("+12 -12 eng jpn +13 -13", ",ka"),
            ("+17 -17 eng jpn +24 -24", ".ha"),
        ):
            with self.subTest(events=events):
                self.assert_output(events, expected)

    def test_combos_in_both_press_and_release_orders(self):
        for keys, expected in (((2, 7), "kixya"), ((15, 13), "kuxa"), ((27, 16), "uxi")):
            for press_order in permutations(keys):
                for release_order in permutations(keys):
                    with self.subTest(press=press_order, release=release_order):
                        self.assert_output(overlapped_events(press_order, release_order), expected)

    def test_kana_shift_used_by_combo_does_not_emit_punctuation(self):
        for shift in (12, 17):
            keys = (shift, 2, 7)
            for release_order in permutations(keys):
                with self.subTest(shift=shift, release=release_order):
                    self.assert_output(overlapped_events(keys, release_order), "kixya")

    def test_unmatched_overlaps_of_two_to_four_keys(self):
        for keys in ((1, 6), (1, 6, 8), (1, 6, 8, 10)):
            for press_order in (keys, keys[::-1]):
                expected = "".join(UNSHIFTED[key] for key in press_order)
                for release_order in permutations(keys):
                    with self.subTest(press=press_order, release=release_order):
                        self.assert_output(overlapped_events(press_order, release_order), expected)

    def test_unmatched_overlap_preserves_kana_shift(self):
        for shift, keys, expected in ((12, (6, 15), "hero"), (17, (1, 11), "rira")):
            for release_order in permutations((shift, *keys)):
                with self.subTest(shift=shift, release=release_order):
                    self.assert_output(overlapped_events((shift, *keys), release_order), expected)

    def test_unmatched_overlap_uses_shift_for_pending_opposite_hand_keys(self):
        for events, expected in (
            ("+06 +12 +15 -06 -15 -12", "hero"),
            ("+06 +15 +12 -15 -06 -12", "hero"),
            ("+12 +06 +01 -06 -01 -12", "heko"),
        ):
            with self.subTest(events=events):
                self.assert_output(events, expected)

    def test_shifted_overlap_across_layer_and_buffer_limit(self):
        self.assert_output("+12 +06 +15 overlay -15 -06 -12", "hero")
        self.assert_output("+12 +05 +06 +08 +15 +19 -19 -15 -08 -06 -05 -12", "hesaro~")

    def test_interleaved_overlap_emits_each_key_once(self):
        self.assert_output("+01 +06 -01 +08 -06 -08", "komaru")

    def test_full_buffer_emits_oldest_only_when_another_key_is_pressed(self):
        self.assert_output("+01 +06 +07 +08", "")
        self.assert_output("+01 +06 +07 +08 +10", "ko")

    def test_five_pending_kana_preserve_input(self):
        self.assert_output("+01 +06 +07 +08 +10 -01 -06 -07 -08 -10", "komanaruto")

    def test_full_buffer_preserves_the_leading_combo(self):
        self.assert_output("+02 +07 +01 +06 +08", "kixya")
        self.assert_output("+02 +07 +01 +06 +08 -08 -06 -01 -07 -02", "kixyakomaru")

    def test_repeated_overflow_preserves_press_order(self):
        self.assert_output("+04 +05 +01 +06 +08 +10 +19 -19 -10 -08 -06 -01 -05 -04", "/*komaruto-")

    def test_voicing_applies_once(self):
        for key, voiced in ((13, "ga"), (11, "zi"), (25, "du"), (24, "ba"), (27, "vu")):
            with self.subTest(key=key):
                self.assert_output(
                    f"+12 -12 +{key:02} -{key:02} +{key:02} -{key:02}",
                    f",<Backspace>{voiced}{UNSHIFTED[key]}",
                )

    def test_semi_voicing_applies_once(self):
        for key, modified in ((24, "pa"), (16, "xi"), (20, "xo")):
            with self.subTest(key=key):
                self.assert_output(
                    f"+17 -17 +{key:02} -{key:02} +{key:02} -{key:02}",
                    f".<Backspace>{modified}{UNSHIFTED[key]}",
                )

    def test_unmatched_overlap_applies_prefix_to_first_kana(self):
        for prefix, key, expected in ((12, 24, "bama"), (17, 24, "pama"), (17, 8, "desuma")):
            for release_order in permutations((key, 6)):
                with self.subTest(prefix=prefix, key=key, release=release_order):
                    overlap = overlapped_events((key, 6), release_order)
                    self.assert_output(f"+{prefix:02} -{prefix:02} {overlap}",
                                       f"{UNSHIFTED[prefix]}<Backspace>{expected}")

    def test_fixed_phrases_clear_prefix(self):
        # A leftover comma or period prefix would change "ha" to "ba" or "pa".
        for prefix, phrases in FIXED_PHRASES.items():
            for key, phrase in phrases.items():
                with self.subTest(prefix=prefix, key=key):
                    self.assert_output(
                        f"+{prefix:02} -{prefix:02} +{key:02} -{key:02} +24 -24",
                        f"{UNSHIFTED[prefix]}<Backspace>{phrase}ha",
                    )

    def test_nonmatching_key_clears_prefix(self):
        for prefix, next_key, expected in ((12, 13, "ka"), (17, 24, "ha")):
            with self.subTest(prefix=prefix):
                self.assert_output(
                    f"+{prefix:02} -{prefix:02} +04 -04 +{next_key:02} -{next_key:02}",
                    f"{UNSHIFTED[prefix]}/{expected}",
                )

    def test_cursor_movement_clears_voicing_prefix(self):
        self.assert_output("+12 -12 +left -left +13 -13", ",<Left>ka")

    def test_cursor_movement_under_overlay_clears_both_prefixes(self):
        for key, output in (("left", "Left"), ("shift-left", "Shift+Left"), ("page-down", "PageDown")):
            for prefix in (12, 17):
                with self.subTest(key=key, prefix=prefix):
                    self.assert_output(
                        f"+{prefix:02} -{prefix:02} overlay +{key} -{key} jpn +24 -24",
                        f"{UNSHIFTED[prefix]}<{output}>ha",
                    )

    def test_cursor_release_does_not_clear_new_prefix(self):
        self.assert_output("overlay +left jpn +12 -12 -left +24 -24", "<Left>,<Backspace>ba")

    def test_cursor_movement_under_overlay_keeps_held_kana_shift(self):
        self.assert_output("+12 overlay +shift-left -shift-left jpn +06 -06 -12", "<Shift+Left>he")


class KnownIssues(KanaRunner):
    """Opt-in cases that assert the desired behavior and fail on the current firmware."""

    def test_specific_semi_voicing_rule_takes_priority(self):
        self.assert_output("+17 -17 +23 -23", ".<Backspace>thi")


class KeymapTests(KanaRunner):
    def test_cmd_edit_clears_both_prefixes(self):
        for action, output in (("delete", "Delete"), ("ctrl-x", "Ctrl+X"), ("cmd-v", "Cmd+V")):
            for prefix in (12, 17):
                with self.subTest(action=action, prefix=prefix):
                    self.assert_output(
                        f"--keymap jpn scan +{prefix:02} -{prefix:02} cmd +{action} -{action} jpn +24 -24",
                        f"<JPN>{UNSHIFTED[prefix]}<{output}>ha",
                    )

    def test_pending_kana_is_sent_before_cursor_movement_or_edit(self):
        for layer, action, output in (
            ("cmd", "left", "Left"),
            ("overlay", "shift-left", "Shift+Left"),
            ("cmd", "page-down", "PageDown"),
            ("cmd", "delete", "Delete"),
        ):
            with self.subTest(action=action):
                self.assert_output(f"--keymap jpn scan +01 {layer} +{action} -{action} -01 jpn",
                                   f"<JPN>ko<{output}>")
        self.assert_output("--keymap jpn scan +12 -12 +24 cmd +delete -delete jpn -24 +24 -24",
                           "<JPN>,<Backspace>ba<Delete>ha")

    def test_edit_release_does_not_clear_new_prefix(self):
        self.assert_output("--keymap jpn scan cmd +delete jpn +12 -12 -delete +24 -24",
                           "<JPN><Delete>,<Backspace>ba")

    def test_jpn_notification_precedes_same_scan_kana_input(self):
        self.assert_output("--keymap jpn +01 -01 scan", "<JPN>ko")

    def test_eng_notification_precedes_same_scan_english_input(self):
        self.assert_output("--keymap jpn scan eng +q -q scan", "<JPN><ENG>q")

    def test_queued_kana_precedes_english_switch(self):
        self.assert_output("--keymap jpn +01 eng +q -q -01 scan", "<JPN>ko<ENG>q")

    def test_idle_scan_sends_pending_notifications_once(self):
        self.assert_output("--keymap scan jpn scan scan eng scan scan", "<JPN><ENG>")

    def test_returning_from_temporary_layer_does_not_resend(self):
        self.assert_output("--keymap jpn scan overlay jpn +01 -01 scan eng scan overlay eng scan", "<JPN>ko<ENG>")

    def test_sym_enables_scroll_without_switching_ime(self):
        self.assert_output(
            "--keymap scroll jpn scan overlay scroll jpn scan scroll +01 -01",
            "<Pointer><JPN><Scroll><Pointer>ko",
        )

    def test_startup_overrides_saved_automatic_mouse_layer(self):
        self.assert_output("--keymap init scroll jpn scan overlay scroll", "<AutoMouseOff><Pointer><JPN><Scroll>")

    def test_escape_announces_english_before_sending_escape(self):
        self.assert_output("--keymap jpn scan overlay +esc -esc eng scan +q -q", "<JPN><ENG><Esc>q")

    def test_escape_replaces_pending_ime_notification(self):
        for events, expected in (
            ("--keymap jpn scan eng +esc -esc scan", "<JPN><ENG><Esc>"),
            ("--keymap jpn overlay +esc -esc scan", "<ENG><Esc>"),
        ):
            with self.subTest(events=events):
                self.assert_output(events, expected)


def load_tests(loader, _tests, _pattern):
    return unittest.TestSuite(
        loader.loadTestsFromTestCase(case)
        for case in (KanaTests, KeymapTests, ShortcutTests)
    )


if __name__ == "__main__":
    unittest.main()
