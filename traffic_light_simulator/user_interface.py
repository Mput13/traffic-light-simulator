try:
    from .models import TrafficLight
    from .helpers import handle_input, run_cycles, run_maintenance
except ImportError:  # running the module directly from the package directory
    from models import TrafficLight
    from helpers import handle_input, run_cycles, run_maintenance


def main():

    print(" ")
    print(" ")
    print("################")
    print(" ")
    print("Welcome to the Traffic Light Simulator!")
    print("If at any time you'd like to exit just type 'exit'")
    print(" ")
    print("################")
    print(" ")
    print(" ")

    while True:

        try:
            print("Remember, if you want to quit just type 'exit'\n"
                  "To run infinite cycles you can enter 'forever'\n"
                  "If you want to stop the cycles please use ctrl+c\n"
                  "--------------------------------")
            cycles = handle_input("How many cycles of lights would you like to run? ",
                                  outputtype='int')
            green = handle_input("How many seconds should a green light last? ")
            yellow = handle_input("How many seconds should a yellow light last? ")
            red = handle_input("How many seconds should a red light last? ")
            maintenance = handle_input("How many seconds should maintenance mode last? "
                                       "(0 to skip) ", allow_zero=True)

            light = TrafficLight(initial_color='red',
                                 green_time=green,
                                 yellow_time=yellow,
                                 red_time=red)
            if maintenance > 0:
                light.enable_maintenance()
                run_maintenance(light, maintenance)
                light.exit_maintenance()
            run_cycles(light, cycles)
        except KeyboardInterrupt:
            print(" ")
        except EOFError:
            break

    print(" ")
    print(" ")
    print("################")
    print(" ")
    print("Exiting Traffic Light Simulator. Goodbye!")
    print(" ")
    print("################")
    print(" ")
    print(" ")


if __name__ == "__main__":
    main()
