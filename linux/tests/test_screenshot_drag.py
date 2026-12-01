"""Screenshot drag lifecycle checks without grabbing devices or moving the mouse.

Run with: python3 -m unittest discover -s tests -v
GTK/evdev imports use the same system dependencies as Clickless itself.
"""
import subprocess
import time
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, call, patch

import evdev
from evdev import ecodes

from free_mode import FreeMode
from main import Clickless
from mouse_control import MouseController


class ScreenshotDragTests(unittest.TestCase):
    def setUp(self):
        self.run = self.start_patch(patch('mouse_control.subprocess.run'))
        self.start_patch(patch('free_mode.FreeModeIndicator'))
        self.start_patch(patch.object(FreeMode, '_start_tick'))
        self.start_patch(patch.object(FreeMode, '_stop_tick'))
        self.start_patch(patch('main.GLib.idle_add', side_effect=lambda fn, *args: fn(*args)))
        app = self.app = Clickless.__new__(Clickless)
        app.config = {}  # Covers user configs created before this shortcut existed.
        app.hotkeys = {}
        app._parse_keybindings()
        app.mouse = MouseController()
        app.overlay = SimpleNamespace(is_visible=False, show_overlay=Mock())
        app.free_mode = FreeMode(app.config, app.mouse)
        app.pressed = set()
        app.key_down_times = {}
        app.key_interrupted = set()
        app.consumed_keys = set()
        app.tap_threshold = 0.2
        app.uinput = Mock()
        app._kbds = [Mock()]

    def start_patch(self, patcher):
        result = patcher.start()
        self.addCleanup(patcher.stop)
        return result

    def feed(self, *keys):
        events = [evdev.InputEvent(0, 0, ecodes.EV_KEY, code, value)
                  for code, value in keys]
        keyboard = SimpleNamespace(name='test keyboard', read_loop=lambda: iter(events))
        self.app._listen_loop(keyboard)

    def tap(self, code):
        self.feed((code, 1), (code, 0))

    def start_hold(self):
        self.tap(ecodes.KEY_LEFTCTRL)
        self.assertTrue(self.app.free_mode.active)
        self.tap(ecodes.KEY_T)
        self.assertTrue(self.app.mouse.dragging)

    def mouse_commands(self):
        return [c.args[0] for c in self.run.call_args_list]

    def test_t_stays_held_after_key_up_and_repeats_do_not_toggle(self):
        self.tap(ecodes.KEY_LEFTCTRL)
        self.feed((ecodes.KEY_T, 1), (ecodes.KEY_T, 2),
                  (ecodes.KEY_T, 2), (ecodes.KEY_T, 0))
        self.assertTrue(self.app.mouse.dragging)
        self.assertEqual(self.app.pressed, set())
        self.assertEqual(self.mouse_commands(), [['xdotool', 'mousedown', '1']])
        forwarded = [c.args[0].code for c in self.app.uinput.write_event.call_args_list]
        self.assertNotIn(ecodes.KEY_T, forwarded)

    def test_second_t_releases_without_exiting_free_mode(self):
        self.start_hold()
        self.tap(ecodes.KEY_T)
        self.assertFalse(self.app.mouse.dragging)
        self.assertTrue(self.app.free_mode.active)
        self.assertEqual(self.mouse_commands(), [
            ['xdotool', 'mousedown', '1'], ['xdotool', 'mouseup', '1']])

    def test_movement_works_while_held_then_space_releases_without_extra_click(self):
        self.start_hold()
        self.feed((ecodes.KEY_L, 1))
        for _ in range(5):
            self.app.free_mode._tick()
        self.feed((ecodes.KEY_L, 0))
        self.assertTrue(any(c[1] == 'mousemove_relative' for c in self.mouse_commands()))
        self.assertTrue(self.app.mouse.dragging)
        self.tap(ecodes.KEY_SPACE)
        self.assertFalse(self.app.mouse.dragging)
        self.assertFalse(self.app.free_mode.active)
        self.assertEqual(self.mouse_commands()[-1], ['xdotool', 'mouseup', '1'])
        self.assertFalse(any(c[1] == 'click' for c in self.mouse_commands()))
        self.assertEqual(self.app.free_mode.move_velocity, [0.0, 0.0])
        forwarded = [c.args[0].code for c in self.app.uinput.write_event.call_args_list]
        for code in (ecodes.KEY_T, ecodes.KEY_L, ecodes.KEY_SPACE):
            self.assertNotIn(code, forwarded)

    def test_ctrl_and_escape_release_on_mode_exit(self):
        for code in (ecodes.KEY_LEFTCTRL, ecodes.KEY_ESC):
            with self.subTest(exit_key=code):
                self.start_hold()
                self.tap(code)
                self.assertFalse(self.app.mouse.dragging)
                self.assertFalse(self.app.free_mode.active)
                self.assertEqual(self.mouse_commands()[-1], ['xdotool', 'mouseup', '1'])

    def test_idle_timeout_waits_for_the_user_to_release(self):
        self.start_hold()
        self.app.free_mode.auto_off_sec = 1
        self.app.free_mode.last_action_time = time.time() - 100
        self.assertTrue(self.app.free_mode._tick())
        self.assertTrue(self.app.free_mode.active)
        self.assertTrue(self.app.mouse.dragging)
        self.tap(ecodes.KEY_T)
        self.app.free_mode.last_action_time = time.time() - 100
        self.assertFalse(self.app.free_mode._tick())
        self.assertFalse(self.app.free_mode.active)

    def test_emergency_exit_releases_mouse_and_ungrabs_keyboard(self):
        self.start_hold()
        self.app._emergency_ungrab()
        self.assertFalse(self.app.mouse.dragging)
        self.app._kbds[0].ungrab.assert_called_once()
        self.assertEqual(self.mouse_commands()[-1], ['xdotool', 'mouseup', '1'])

    def test_shift_does_not_open_a_grid_over_an_active_selection(self):
        self.start_hold()
        self.tap(ecodes.KEY_LEFTSHIFT)
        self.app.overlay.show_overlay.assert_not_called()
        self.assertTrue(self.app.mouse.dragging)
        self.tap(ecodes.KEY_T)
        self.tap(ecodes.KEY_LEFTSHIFT)
        self.app.overlay.show_overlay.assert_called_once()

    def test_normal_space_still_clicks_and_exits(self):
        self.tap(ecodes.KEY_LEFTCTRL)
        self.tap(ecodes.KEY_SPACE)
        self.assertFalse(self.app.free_mode.active)
        self.assertIn(['xdotool', 'click', '1'], self.mouse_commands())

    def test_t_still_types_normally_outside_free_mode(self):
        self.tap(ecodes.KEY_T)
        self.assertEqual(self.mouse_commands(), [])
        forwarded = [c.args[0].value for c in self.app.uinput.write_event.call_args_list]
        self.assertEqual(forwarded, [1, 0])

    def test_custom_key_and_tap_binding_are_consumed(self):
        for binding in ('B', 'B tap'):
            with self.subTest(binding=binding):
                self.app.config = {'keybindings': {'free_toggle_drag': binding}}
                self.app._parse_keybindings()
                self.app.uinput.reset_mock()
                self.tap(ecodes.KEY_LEFTCTRL)
                self.tap(ecodes.KEY_B)
                self.assertTrue(self.app.mouse.dragging)
                forwarded = [c.args[0].code for c in self.app.uinput.write_event.call_args_list]
                self.assertNotIn(ecodes.KEY_B, forwarded)
                self.tap(ecodes.KEY_SPACE)


class MouseButtonReleaseTests(unittest.TestCase):
    @patch('mouse_control.subprocess.run')
    def test_release_uses_the_button_actually_held(self, run):
        mouse = MouseController()
        mouse.start_drag('right')
        mouse.start_drag('left')  # Repeated starts must not hold another button.
        mouse.end_drag('left')
        mouse.cancel_drag()
        self.assertEqual(run.call_args_list, [
            call(['xdotool', 'mousedown', '3'], check=True),
            call(['xdotool', 'mouseup', '3'], check=True)])
        self.assertFalse(mouse.dragging)
        self.assertIsNone(mouse.drag_button)

    @patch('mouse_control.subprocess.run')
    def test_failed_release_remains_tracked_for_cleanup_retry(self, run):
        mouse = MouseController()
        mouse.start_drag()
        run.side_effect = subprocess.CalledProcessError(1, 'xdotool')
        with self.assertRaises(subprocess.CalledProcessError):
            mouse.end_drag()
        self.assertTrue(mouse.dragging)
        run.side_effect = None
        mouse.cancel_drag()
        self.assertFalse(mouse.dragging)


if __name__ == '__main__':
    unittest.main()
