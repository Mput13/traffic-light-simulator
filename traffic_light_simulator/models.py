import os

PACKAGE_ROOT = os.path.abspath(os.path.dirname(__file__))

COLOR_VALUES = ('red', 'green', 'yellow')


def is_valid_state(color, maintenance):
    """ checks that a (color, maintenance) pair belongs to the state domain """
    if color not in COLOR_VALUES:
        return False
    return isinstance(maintenance, bool)


class TrafficLight():
    """ Traffic Light object to load artwork and keep track of state """

    def __init__(self, initial_color='red', red_time=1, yellow_time=1, green_time=1):
        """
        load artwork and set initial color
        :param initial_color: sets initial value for current_color color property
        :param red_time: sets amount of time for a red light to last
        :param yellow_time: sets amount of time for a yello light to last
        :param green_time: sets amount of time for a green light to last
        """
        with open(PACKAGE_ROOT + '/light_art/red.txt', 'r') as art:
            red = art.read()
        with open(PACKAGE_ROOT + '/light_art/yellow.txt', 'r') as art:
            yellow = art.read()
        with open(PACKAGE_ROOT + '/light_art/green.txt', 'r') as art:
            green = art.read()
        self.light_art = {
            'red': red,
            'yellow': yellow,
            'green': green
        }
        self.light_time = {
            'red': red_time,
            'yellow': yellow_time,
            'green': green_time
        }
        self.current_color = initial_color
        self.maintenance = False

    @classmethod
    def from_state(cls, color, maintenance=False):
        """ builds a TrafficLight object for an already known state """
        light = cls(initial_color=color)
        light.maintenance = bool(maintenance)
        return light

    def can_switch_light(self):
        """ a color change is allowed only outside of maintenance mode """
        return not self.maintenance and self.current_color in COLOR_VALUES

    def red_to_green(self):
        """ changes red to green, returns True when the transition happened """
        if not self.can_switch_light() or self.current_color != 'red':
            return False
        self.current_color = 'green'
        return True

    def green_to_yellow(self):
        """ changes green to yellow, returns True when the transition happened """
        if not self.can_switch_light() or self.current_color != 'green':
            return False
        self.current_color = 'yellow'
        return True

    def yellow_to_red(self):
        """ changes yellow to red, returns True when the transition happened """
        if not self.can_switch_light() or self.current_color != 'yellow':
            return False
        self.current_color = 'red'
        return True

    def switch_light(self):
        """ sets current_color to next color in the sequence,
        returns True when the transition happened, False when it is not allowed """
        if not self.can_switch_light():
            return False
        if self.current_color == 'red':
            return self.red_to_green()
        if self.current_color == 'green':
            return self.green_to_yellow()
        if self.current_color == 'yellow':
            return self.yellow_to_red()
        return False

    def can_enable_maintenance(self):
        """ maintenance mode can be entered from any color, but only once """
        return not self.maintenance

    def enable_maintenance(self):
        """ enters maintenance mode: forces the light to red,
        returns True when the transition happened """
        if not self.can_enable_maintenance():
            return False
        self.maintenance = True
        self.current_color = 'red'
        return True

    def can_exit_maintenance(self):
        """ maintenance mode can only be left while it is active """
        return self.maintenance

    def exit_maintenance(self):
        """ leaves maintenance mode and keeps the light red,
        returns True when the transition happened """
        if not self.can_exit_maintenance():
            return False
        self.maintenance = False
        self.current_color = 'red'
        return True

    def apply_transition(self, transition):
        """
        runs the named transition on this light
        :param transition: transition name
        :return: True when the transition happened, False when it is not enabled,
                 None when the transition is unknown
        """
        action = TRANSITIONS.get(transition)
        if action is None:
            return None
        return action(self)

    def in_maintenance(self):
        """ returns True while maintenance mode is active """
        return self.maintenance

    def get_maintenance(self):
        """ returns the maintenance flag """
        return self.maintenance

    def get_current_art(self):
        """ returns art for the current color """
        return self.light_art[self.current_color]

    def get_current_color(self):
        """ returns text representation of the current color """
        return self.current_color

    def get_current_color_time(self):
        """ returns the time for the current color """
        return self.light_time[self.current_color]


TRANSITIONS = {
    'red_to_green': TrafficLight.red_to_green,
    'green_to_yellow': TrafficLight.green_to_yellow,
    'yellow_to_red': TrafficLight.yellow_to_red,
    'enable_maintenance': TrafficLight.enable_maintenance,
    'exit_maintenance': TrafficLight.exit_maintenance,
}
