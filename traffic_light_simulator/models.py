import os

PACKAGE_ROOT = os.path.abspath(os.path.dirname(__file__))


class TrafficLight():
    """ Traffic Light object to load artwork and keep track of state """

    VALID_COLORS = ('red', 'green', 'yellow')

    def __init__(self, initial_color='red', red_time=1, yellow_time=1, green_time=1):
        """
        load artwork and set initial color
        :param initial_color: sets initial value for current_color color property
        :param red_time: sets amount of time for a red light to last
        :param yellow_time: sets amount of time for a yello light to last
        :param green_time: sets amount of time for a green light to last
        :raises ValueError: if initial_color is not one of VALID_COLORS
        """
        if initial_color not in self.VALID_COLORS:
            raise ValueError("Unknown color: %r" % (initial_color,))
        red = open(PACKAGE_ROOT + '/light_art/red.txt', 'r').read()
        yellow = open(PACKAGE_ROOT + '/light_art/yellow.txt', 'r').read()
        green = open(PACKAGE_ROOT + '/light_art/green.txt', 'r').read()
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
        self.in_maintenance = False

    def enter_maintenance(self):
        """
        enter maintenance mode, immediately turning the light red
        :return: True if maintenance mode was entered, False if already active
        """
        if self.in_maintenance:
            return False
        self.in_maintenance = True
        self.current_color = 'red'
        return True

    def exit_maintenance(self):
        """
        leave maintenance mode, returning to a normal red light
        :return: True if maintenance mode was left, False if not active
        """
        if not self.in_maintenance:
            return False
        self.in_maintenance = False
        self.current_color = 'red'
        return True

    def red_to_green(self):
        """ advance from red to green when not in maintenance """
        if self.in_maintenance or self.current_color != 'red':
            return False
        self.current_color = 'green'
        return True

    def green_to_yellow(self):
        """ advance from green to yellow when not in maintenance """
        if self.in_maintenance or self.current_color != 'green':
            return False
        self.current_color = 'yellow'
        return True

    def yellow_to_red(self):
        """ advance from yellow to red when not in maintenance """
        if self.in_maintenance or self.current_color != 'yellow':
            return False
        self.current_color = 'red'
        return True

    def switch_light(self):
        """
        sets current_color to next color in the sequence
        switching is disabled while maintenance mode is active
        :return: True if the light advanced, False if switching was disabled
        """
        if self.in_maintenance:
            return False
        if self.current_color == 'red':
            return self.red_to_green()
        elif self.current_color == 'green':
            return self.green_to_yellow()
        elif self.current_color == 'yellow':
            return self.yellow_to_red()
        return False

    def get_current_art(self):
        """ returns art for the current color """
        return self.light_art[self.current_color]

    def get_current_color(self):
        """ returns text representation of the current color """
        return self.current_color

    def get_current_color_time(self):
        """ returns the time for the current color """
        return self.light_time[self.current_color]

    def get_in_maintenance(self):
        """ returns whether maintenance mode is active """
        return self.in_maintenance
