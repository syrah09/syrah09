"""Check the terminal lifecycle without requiring an interactive session."""

import io
import unittest
from unittest.mock import patch

import fullscreen


class TerminalTests(unittest.TestCase):
    def run_demo(self, sizes, times, *, tty=True, loop=False, interrupt=False):
        output = io.StringIO()
        output.isatty = lambda: tty
        with patch.object(fullscreen.sys, "stdout", output), \
             patch.object(fullscreen.time, "monotonic", side_effect=times), \
             patch.object(fullscreen.shutil, "get_terminal_size", side_effect=sizes), \
             patch.object(fullscreen.time, "sleep", side_effect=KeyboardInterrupt if interrupt else None):
            fullscreen.main(loop=loop)
        return output.getvalue()

    def test_redirected_output_stays_empty(self):
        self.assertEqual(self.run_demo([], [], tty=False), "")

    def test_resize_skips_tiny_frame_then_draws_one_frame(self):
        data = self.run_demo([(8, 4), (12, 6)], [0, 0, 1, fullscreen.DURATION])
        self.assertTrue(data.startswith("\033[?1049h\033[?25l"))
        self.assertEqual(data.count("\033[H"), 1)
        self.assertTrue(data.endswith("\033[0m\033[?25h\033[?1049l"))
        self.assertNotIn("\033[2J", data)

    def test_loop_continues_past_duration_until_ctrl_c(self):
        data = self.run_demo([(12, 6)], [0, fullscreen.DURATION + 1],
                             loop=True, interrupt=True)
        self.assertIn("\033[H", data)
        self.assertTrue(data.endswith("\033[0m\033[?25h\033[?1049l"))
