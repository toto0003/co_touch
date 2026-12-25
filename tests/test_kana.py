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
        subprocess.run(
            [
                *shlex.split(os.environ.get("CC", "cc")),
                "-std=gnu11",
                "-fsanitize=undefined",
                "-fno-sanitize-recover=undefined",
                '-DQMK_KEYBOARD_H="qmk_host.h"',
                "-I", str(TESTS),
                "-I", str(REPO / "lib"),
                "-I", str(QMK),
                "-I", str(QMK / "keymap_extras"),
                "-I", str(QMK / "sequencer"),
                str(REPO / "lib" / "co_touch.c"),
                str(TESTS / "kana_host.c"),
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

    def test_combos_in_both_press_and_release_orders(self):
        for keys, expected in (((2, 7), "kixya"), ((15, 13), "kuxa"), ((27, 16), "uxi")):
            for press_order in permutations(keys):
                for release_order in permutations(keys):
                    with self.subTest(press=press_order, release=release_order):
                        self.assert_output(overlapped_events(press_order, release_order), expected)

    def test_unmatched_overlaps_of_two_to_four_keys(self):
        for keys in ((1, 6), (1, 6, 8), (1, 6, 8, 10)):
            for press_order in (keys, keys[::-1]):
                expected = "".join(UNSHIFTED[key] for key in press_order)
                for release_order in permutations(keys):
                    with self.subTest(press=press_order, release=release_order):
                        self.assert_output(overlapped_events(press_order, release_order), expected)

    def test_interleaved_overlap_emits_each_key_once(self):
        self.assert_output("+01 +06 -01 +08 -06 -08", "komaru")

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


class KnownIssues(KanaRunner):
    """Opt-in cases that assert the desired behavior and fail on the current firmware."""

    def test_five_pending_kana_preserve_input(self):
        self.assert_output("+01 +06 +07 +08 +10 -01 -06 -07 -08 -10", "komanaruto")

    def test_kana_shift_during_unmatched_overlap(self):
        self.assert_output("+12 +06 +15 -06 -15 -12", "hero")

    def test_cursor_movement_clears_voicing_prefix(self):
        self.assert_output("+12 -12 +left -left +13 -13", ",<Left>ka")

    def test_specific_semi_voicing_rule_takes_priority(self):
        self.assert_output("+17 -17 +23 -23", ".<Backspace>thi")


def load_tests(loader, _tests, _pattern):
    return loader.loadTestsFromTestCase(KanaTests)


if __name__ == "__main__":
    unittest.main()
