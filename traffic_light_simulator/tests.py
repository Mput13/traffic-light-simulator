import os
import subprocess
import sys
import unittest
from models import TrafficLight


class TrafficLightTestCase(unittest.TestCase):

    def test_if_green_light_art_set(self):
        light = TrafficLight()
        self.assertIsNotNone(light.light_art['green'])

    def test_if_yellow_light_art_set(self):
        light = TrafficLight()
        self.assertIsNotNone(light.light_art['yellow'])

    def test_if_red_light_art_set(self):
        light = TrafficLight()
        self.assertIsNotNone(light.light_art['red'])

    def test_if_green_light_time_set(self):
        light = TrafficLight(green_time=2)
        self.assertEqual(light.light_time['green'], 2)

    def test_if_yellow_light_time_set(self):
        light = TrafficLight(yellow_time=3)
        self.assertEqual(light.light_time['yellow'], 3)

    def test_if_red_light_time_set(self):
        light = TrafficLight(red_time=1)
        self.assertEqual(light.light_time['red'], 1)

    def test_if_red_goes_to_green(self):
        light = TrafficLight(initial_color='red')
        light.switch_light()
        self.assertEqual(light.current_color, 'green')

    def test_if_green_goes_to_yellow(self):
        light = TrafficLight(initial_color='green')
        light.switch_light()
        self.assertEqual(light.current_color, 'yellow')

    def test_if_yellow_goes_to_red(self):
        light = TrafficLight(initial_color='yellow')
        light.switch_light()
        self.assertEqual(light.current_color, 'red')

    def test_if_get_current_art_returns_something(self):
        light = TrafficLight(initial_color='green')
        current_color = light.get_current_art()
        self.assertIsNotNone(current_color)

    def test_if_get_current_color_returns_green_after_initializing_green(self):
        light = TrafficLight(initial_color='green')
        current_color = light.get_current_color()
        self.assertEqual(current_color, 'green')

    def test_if_get_current_color_time_returns_correct_time(self):
        light = TrafficLight(initial_color='green', green_time=3)
        current_color_time = light.get_current_color_time()
        self.assertEqual(current_color_time, 3)

    def test_initial_state_is_normal_red(self):
        light = TrafficLight()
        self.assertEqual(light.current_color, 'red')
        self.assertFalse(light.in_maintenance)
        self.assertFalse(light.get_in_maintenance())

    def test_unknown_initial_color_raises_value_error(self):
        with self.assertRaises(ValueError):
            TrafficLight(initial_color='blue')

    def test_enter_maintenance_from_each_color_turns_red(self):
        for color in ('red', 'green', 'yellow'):
            light = TrafficLight(initial_color=color)
            self.assertTrue(light.enter_maintenance())
            self.assertTrue(light.in_maintenance)
            self.assertEqual(light.current_color, 'red')

    def test_switch_light_disabled_in_maintenance(self):
        light = TrafficLight(initial_color='green')
        light.enter_maintenance()
        self.assertFalse(light.switch_light())
        self.assertEqual(light.current_color, 'red')

    def test_cycle_steps_disabled_in_maintenance(self):
        light = TrafficLight()
        light.enter_maintenance()
        self.assertFalse(light.red_to_green())
        self.assertFalse(light.green_to_yellow())
        self.assertFalse(light.yellow_to_red())
        self.assertEqual(light.current_color, 'red')

    def test_reenter_maintenance_forbidden(self):
        light = TrafficLight()
        self.assertTrue(light.enter_maintenance())
        self.assertFalse(light.enter_maintenance())
        self.assertTrue(light.in_maintenance)
        self.assertEqual(light.current_color, 'red')

    def test_exit_maintenance_only_when_active(self):
        light = TrafficLight()
        self.assertFalse(light.exit_maintenance())
        self.assertFalse(light.in_maintenance)
        self.assertEqual(light.current_color, 'red')

    def test_exit_maintenance_returns_normal_red_and_allows_cycle(self):
        light = TrafficLight(initial_color='green')
        light.enter_maintenance()
        self.assertTrue(light.exit_maintenance())
        self.assertFalse(light.in_maintenance)
        self.assertEqual(light.current_color, 'red')
        self.assertTrue(light.switch_light())
        self.assertEqual(light.current_color, 'green')

    def test_maintenance_always_red_invariant(self):
        for color in ('red', 'green', 'yellow'):
            light = TrafficLight(initial_color=color)
            light.enter_maintenance()
            self.assertEqual(light.current_color, 'red')
            light.switch_light()
            light.red_to_green()
            light.green_to_yellow()
            light.yellow_to_red()
            self.assertEqual(light.current_color, 'red')

    def test_console_run_single_short_cycle_then_exit(self):
        package_dir = os.path.dirname(os.path.abspath(__file__))
        script = os.path.join(package_dir, 'user_interface.py')
        inputs = '1\n0.01\n0.01\n0.01\nexit\n'
        proc = subprocess.Popen(
            [sys.executable, script],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=package_dir,
        )
        out, err = proc.communicate(inputs.encode('utf-8'))
        output = out.decode('utf-8')
        self.assertEqual(proc.returncode, 0, err.decode('utf-8'))
        red_pos = output.find('RRRR')
        green_pos = output.find('GGGG')
        yellow_pos = output.find('YYYY')
        self.assertNotEqual(red_pos, -1, output)
        self.assertNotEqual(green_pos, -1, output)
        self.assertNotEqual(yellow_pos, -1, output)
        self.assertLess(red_pos, green_pos)
        self.assertLess(green_pos, yellow_pos)


if __name__ == '__main__':
    unittest.main()
