import unittest

from screenshot_tool.desktop import is_terminal


class TerminalDetectionTests(unittest.TestCase):
    def test_common_terminals(self):
        for name in ("Alacritty", "org.wezfurlong.wezterm", "com.mitchellh.ghostty", "kitty"):
            with self.subTest(name=name):
                self.assertTrue(is_terminal({"class": name}))

    def test_initial_class_is_accepted(self):
        self.assertTrue(is_terminal({"class": "", "initialClass": "foot"}))

    def test_non_terminal(self):
        self.assertFalse(is_terminal({"class": "firefox"}))


if __name__ == "__main__":
    unittest.main()
