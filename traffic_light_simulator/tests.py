import unittest
from models import TrafficLight, is_valid_state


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


class MaintenanceModeTestCase(unittest.TestCase):
    """ tests for the maintenance mode of the traffic light """

    def test_initial_state_is_red_without_maintenance(self):
        light = TrafficLight()
        self.assertEqual(light.get_current_color(), 'red')
        self.assertFalse(light.get_maintenance())
        self.assertFalse(light.in_maintenance())

    def test_normal_cycle_is_red_green_yellow_red(self):
        light = TrafficLight()
        seen = [light.get_current_color()]
        for _ in range(3):
            self.assertTrue(light.switch_light())
            seen.append(light.get_current_color())
        self.assertEqual(seen, ['red', 'green', 'yellow', 'red'])

    def test_maintenance_can_be_enabled_from_any_color(self):
        for color in ('red', 'green', 'yellow'):
            light = TrafficLight(initial_color=color)
            self.assertTrue(light.enable_maintenance())
            self.assertTrue(light.in_maintenance())
            self.assertEqual(light.get_current_color(), 'red')

    def test_maintenance_is_reachable_in_normal_operation(self):
        light = TrafficLight()
        light.switch_light()
        self.assertTrue(light.enable_maintenance())
        self.assertTrue(light.get_maintenance())

    def test_color_change_is_blocked_during_maintenance(self):
        light = TrafficLight()
        light.enable_maintenance()
        self.assertFalse(light.can_switch_light())
        self.assertFalse(light.switch_light())
        self.assertEqual(light.get_current_color(), 'red')
        self.assertEqual(light.get_current_art(), light.light_art['red'])

    def test_second_entry_into_maintenance_is_blocked(self):
        light = TrafficLight()
        self.assertTrue(light.enable_maintenance())
        self.assertFalse(light.can_enable_maintenance())
        self.assertFalse(light.enable_maintenance())
        self.assertTrue(light.in_maintenance())

    def test_exit_is_blocked_outside_maintenance(self):
        light = TrafficLight(initial_color='green')
        self.assertFalse(light.can_exit_maintenance())
        self.assertFalse(light.exit_maintenance())
        self.assertFalse(light.in_maintenance())
        self.assertEqual(light.get_current_color(), 'green')

    def test_exit_leaves_red_and_resumes_cycle(self):
        light = TrafficLight(initial_color='green')
        light.enable_maintenance()
        self.assertTrue(light.exit_maintenance())
        self.assertFalse(light.in_maintenance())
        self.assertEqual(light.get_current_color(), 'red')
        self.assertTrue(light.switch_light())
        self.assertEqual(light.get_current_color(), 'green')

    def test_invariant_red_whenever_in_maintenance(self):
        light = TrafficLight()
        for _ in range(6):
            if light.in_maintenance():
                self.assertEqual(light.get_current_color(), 'red')
            if light.switch_light() and light.get_current_color() == 'yellow':
                light.enable_maintenance()
            self.assertFalse(light.in_maintenance() and light.get_current_color() != 'red')

    def test_state_validation(self):
        self.assertTrue(is_valid_state('red', False))
        self.assertTrue(is_valid_state('green', False))
        self.assertTrue(is_valid_state('yellow', False))
        self.assertTrue(is_valid_state('red', True))
        self.assertFalse(is_valid_state('blue', False))
        self.assertFalse(is_valid_state('red', 'yes'))

    def test_from_state_restores_state(self):
        light = TrafficLight.from_state('red', True)
        self.assertEqual(light.get_current_color(), 'red')
        self.assertTrue(light.in_maintenance())


if __name__ == '__main__':
    unittest.main()
