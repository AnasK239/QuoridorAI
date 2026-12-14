from quoridor.controller.game_controller import GameController
from quoridor.gui.gui import GUI


def main():
    controller = GameController()
    gui = GUI(controller)

    try:
        gui.run()
    finally:
        controller.shutdown()


if __name__ == "__main__":
    main()