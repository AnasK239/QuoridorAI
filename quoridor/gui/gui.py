"""Pygame front end for Quoridor. Game logic lives in GameController."""

import pygame

from quoridor.controller.game_controller import GameController
from quoridor.factory.game_factory import GameFactory
from quoridor.model.models import MoveAction, Orientation, PlaceWallAction, Position, Wall
from quoridor.player.ai import Easy, Medium, Hard


class GUI:
    WIDTH, HEIGHT = 960, 700
    FPS = 60
    BOARD_X, BOARD_Y, BOARD_SIZE = 35, 105, 560
    GAP = 10

    BG = (240, 243, 247)
    INK = (33, 45, 60)
    MUTED = (83, 99, 116)
    CELL = (255, 255, 255)
    GROOVE = (198, 207, 218)
    BLUE = (44, 100, 200)
    RED = (197, 72, 65)
    GREEN = (39, 145, 88)
    WALL = (111, 73, 45)
    COLORS = (BLUE, RED)

    MODES = (
        (GameFactory.GameType.HUMAN_VS_HUMAN, "Human vs Human", (False, False)),
        (GameFactory.GameType.HUMAN_VS_AI, "Human vs AI", (False, True)),
        (GameFactory.GameType.AI_VS_HUMAN, "AI vs Human", (True, False)),
        (GameFactory.GameType.AI_VS_AI, "AI vs AI", (True, True)),
    )
    DIFFICULTIES = (Easy, Medium, Hard)

    def __init__(self, controller: GameController):
        self.controller = controller
        self.mode_index = 1
        self.difficulty = [0, 0]
        self.in_menu = True
        self.running = False
        self.orientation = Orientation.HORIZONTAL
        self.wall_mode = False
        self.message = ""
        self.error = None
        self._preview_key = None
        self._preview_valid = False
        self.wall_owners = {}
        self.buttons = {}

    def run(self):
        pygame.init()
        try:
            self.screen = pygame.display.set_mode((self.WIDTH, self.HEIGHT))
            pygame.display.set_caption("Quoridor")
            self.clock = pygame.time.Clock()
            self.font = pygame.font.Font(None, 26)
            self.small = pygame.font.Font(None, 22)
            self.large = pygame.font.Font(None, 46)
            self.running = True
            while self.running:
                for event in pygame.event.get():
                    self.handle_event(event)
                    if not self.running:
                        break
                if not self.running:
                    break
                if not self.in_menu and self.error is None:
                    before_player = self.controller.get_current_player()
                    try:
                        self.controller.update()
                    except Exception as exc:
                        # Expose search failures rather than silently freezing a turn.
                        self.error = f"{type(exc).__name__}: {exc}"
                        print(self.error)
                    else:
                        if before_player is not None and self.controller.get_current_player() is not before_player:
                            self._record_new_walls(before_player.player_id)
                self.render()
                pygame.display.flip()
                self.clock.tick(self.FPS)
        finally:
            try:
                self.controller.shutdown()
            finally:
                pygame.quit()

    def start_game(self):
        game_type, _, ai_players = self.MODES[self.mode_index]
        strategies = [self.DIFFICULTIES[self.difficulty[i]]()
                      for i, is_ai in enumerate(ai_players) if is_ai]
        self.controller.start_game(game_type, *strategies)
        self.in_menu = False
        self.wall_mode = False
        self.orientation = Orientation.HORIZONTAL
        self.message = ""
        self.error = None
        self._preview_key = None
        self.wall_owners = {}
        self.buttons = {}

    def back_to_menu(self):
        self.controller.shutdown()
        self.in_menu = True
        self.error = None
        self.wall_owners = {}
        self.buttons = {}

    def _record_new_walls(self, player_id: int) -> None:
        state = self.controller.get_state()
        if state is None:
            return
        for wall in state.board.walls:
            if wall not in self.wall_owners:
                self.wall_owners[wall] = player_id

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.in_menu:
                    self.running = False
                else:
                    self.back_to_menu()
            elif not self.in_menu:
                if event.key == pygame.K_m:
                    self.wall_mode = False
                elif event.key == pygame.K_h:
                    self.select_wall(Orientation.HORIZONTAL)
                elif event.key == pygame.K_v:
                    self.select_wall(Orientation.VERTICAL)
                elif event.key == pygame.K_r:
                    self.start_game()
            elif event.key == pygame.K_RETURN:
                self.start_game()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.handle_click(event.pos)

    def handle_click(self, point):
        # UI buttons belong to the currently rendered screen.
        for name, rect in self.buttons.items():
            if not rect.collidepoint(point):
                continue
            if name.startswith("mode"):
                self.mode_index = int(name[-1])
                self.buttons = {}
            elif name.startswith("difficulty"):
                i = int(name[-1])
                self.difficulty[i] = (self.difficulty[i] + 1) % len(self.DIFFICULTIES)
            elif name in ("start", "restart"):
                self.start_game()
            elif name == "menu":
                self.back_to_menu()
            elif name == "move":
                self.wall_mode = False
            elif name == "horizontal":
                self.select_wall(Orientation.HORIZONTAL)
            elif name == "vertical":
                self.select_wall(Orientation.VERTICAL)
            return

        if self.in_menu or self.error or not self.controller.is_human_turn():
            return
        state = self.controller.get_state()
        if state is None:
            return
        n = state.board.size
        if self.wall_mode:
            anchor = self.wall_anchor_at(point, n)
            if anchor is None:
                self.message = "Click a junction between four squares."
                return
            action = PlaceWallAction(Wall(anchor, self.orientation))
        else:
            pos = self.cell_at(point, n)
            if pos is None:
                return
            action = MoveAction(pos)
        if self.controller.submit_action(action):
            self.message = ""
            self._preview_key = None
        else:
            self.message = "Illegal move or wall placement."

    def select_wall(self, orientation):
        self.wall_mode = True
        self.orientation = orientation
        self.message = ""
        self._preview_key = None

    def cell_size(self, n):
        return (self.BOARD_SIZE - (n - 1) * self.GAP) // n

    def cell_rect(self, row, col, n):
        size = self.cell_size(n)
        pitch = size + self.GAP
        return pygame.Rect(self.BOARD_X + col * pitch,
                           self.BOARD_Y + row * pitch, size, size)

    def cell_at(self, point, n):
        for row in range(n):
            for col in range(n):
                if self.cell_rect(row, col, n).collidepoint(point):
                    return Position(row, col)
        return None

    def junction(self, row, col, n):
        rect = self.cell_rect(row, col, n)
        return rect.right + self.GAP // 2, rect.bottom + self.GAP // 2

    def wall_anchor_at(self, point, n):
        for row in range(n - 1):
            for col in range(n - 1):
                x, y = self.junction(row, col, n)
                if abs(point[0] - x) <= 11 and abs(point[1] - y) <= 11:
                    return Position(row, col)
        return None

    def wall_rect(self, wall, n):
        # An anchor is the top-left of the four cells around a wall junction.
        rect = self.cell_rect(wall.anchor.row, wall.anchor.col, n)
        length = 2 * rect.width + self.GAP
        if wall.orientation == Orientation.HORIZONTAL:
            return pygame.Rect(rect.left, rect.bottom, length, self.GAP)
        return pygame.Rect(rect.right, rect.top, self.GAP, length)

    def text(self, text, x, y, color=None, font=None):
        image = (font or self.font).render(str(text), True, color or self.INK)
        self.screen.blit(image, (x, y))

    def button(self, name, label, x, y, w, h, selected=False):
        rect = pygame.Rect(x, y, w, h)
        self.buttons[name] = rect
        color = self.BLUE if selected else self.CELL
        pygame.draw.rect(self.screen, color, rect, border_radius=7)
        if not selected:
            pygame.draw.rect(self.screen, self.GROOVE, rect, 1, border_radius=7)
        text = self.font.render(label, True, self.CELL if selected else self.INK)
        self.screen.blit(text, text.get_rect(center=rect.center))

    def render(self):
        self.screen.fill(self.BG)
        self.buttons = {}
        if self.in_menu:
            self.render_menu()
        else:
            self.render_game()

    def render_menu(self):
        self.text("QUORIDOR", 45, 45, font=self.large)
        self.text("Choose a game mode and AI difficulty.", 45, 100, self.MUTED)
        for i, (_, label, _) in enumerate(self.MODES):
            self.button(f"mode{i}", label, 45, 160 + i * 65, 350, 51,
                        self.mode_index == i)
        self.text("Player setup", 475, 160)
        for i, is_ai in enumerate(self.MODES[self.mode_index][2]):
            y = 210 + i * 100
            self.text(f"Player {i + 1} ({'Blue' if i == 0 else 'Red'})", 475, y,
                      self.COLORS[i])
            if is_ai:
                label = self.DIFFICULTIES[self.difficulty[i]].__name__
                self.button(f"difficulty{i}", f"{label}  (click to change)",
                            475, y + 28, 300, 42)
            else:
                self.text("Human", 475, y + 32, self.MUTED)
        self.button("start", "Start game", 45, 460, 350, 57, True)
        self.text("Reach the opposite side of the board to win.", 45, 570, self.MUTED)

    def render_game(self):
        state = self.controller.get_state()
        if state is None:
            self.back_to_menu()
            return
        n = state.board.size
        human = self.error is None and self.controller.is_human_turn()
        self.text("QUORIDOR", 35, 25, font=self.large)
        self.text(self.MODES[self.mode_index][1], 35, 68, self.MUTED)
        board = self.cell_rect(0, 0, n).union(self.cell_rect(n - 1, n - 1, n))
        pygame.draw.rect(self.screen, self.GROOVE, board)
        legal = ({action.destination for action in self.controller.get_legal_moves()}
                 if human and not self.wall_mode else set())
        for row in range(n):
            for col in range(n):
                rect = self.cell_rect(row, col, n)
                color = self.CELL
                if row == state.pawns[0].goal_row:
                    color = (222, 234, 252)
                elif row == state.pawns[1].goal_row:
                    color = (252, 228, 225)
                pygame.draw.rect(self.screen, color, rect, border_radius=4)
                if Position(row, col) in legal:
                    pygame.draw.circle(self.screen, self.GREEN, rect.center, 8)
        for wall in state.board.walls:
            owner = self.wall_owners.get(wall)
            color = self.COLORS[owner] if owner is not None else self.WALL
            pygame.draw.rect(self.screen, color, self.wall_rect(wall, n), border_radius=3)
        if human and self.wall_mode:
            self.draw_wall_preview(state)
        for i, pawn in enumerate(state.pawns):
            rect = self.cell_rect(pawn.position.row, pawn.position.col, n)
            radius = max(4, rect.width // 3)
            pygame.draw.circle(self.screen, self.COLORS[i], rect.center, radius)
            if i == state.current_player and not self.controller.is_over():
                pygame.draw.circle(self.screen, self.INK, rect.center, radius + 3, 2)
            number = self.font.render(str(i + 1), True, self.CELL)
            self.screen.blit(number, number.get_rect(center=rect.center))
        self.render_sidebar(state)

    def draw_wall_preview(self, state):
        n = state.board.size
        for row in range(n - 1):
            for col in range(n - 1):
                pygame.draw.circle(self.screen, self.MUTED, self.junction(row, col, n), 3)
        anchor = self.wall_anchor_at(pygame.mouse.get_pos(), n)
        if anchor is None:
            return
        wall = Wall(anchor, self.orientation)
        # Cache by state contents and candidate, not snapshot identity.
        key = (state, wall)
        if key != self._preview_key:
            self._preview_valid = self.controller.is_valid_action(PlaceWallAction(wall))
            self._preview_key = key
        rect = self.wall_rect(wall, n)
        overlay = pygame.Surface(rect.size, pygame.SRCALPHA)
        color = self.GREEN if self._preview_valid else self.RED
        overlay.fill((*color, 170))
        self.screen.blit(overlay, rect.topleft)

    def render_sidebar(self, state):
        x = 630
        for i, pawn in enumerate(state.pawns):
            y = 107 + i * 70
            is_ai = self.MODES[self.mode_index][2][i]
            label = self.DIFFICULTIES[self.difficulty[i]].__name__ if is_ai else "Human"
            self.text(f"Player {i + 1} - {label}", x, y, self.COLORS[i])
            self.text(f"Walls remaining: {pawn.remaining_walls}", x, y + 28, self.MUTED)
        winner = self.controller.get_winner()
        if self.error:
            status = "AI/game error (see terminal)"
        elif winner is not None:
            status = f"Player {winner + 1} wins!"
        elif self.controller.is_ai_thinking():
            status = f"Player {state.current_player + 1}: AI thinking..."
        else:
            status = f"Player {state.current_player + 1}'s turn"
        self.text(status, x, 258, self.INK if self.error else self.COLORS[state.current_player])
        self.button("move", "Move pawn  [M]", x, 305, 295, 42, not self.wall_mode)
        self.button("horizontal", "Horizontal wall  [H]", x, 356, 295, 42,
                    self.wall_mode and self.orientation == Orientation.HORIZONTAL)
        self.button("vertical", "Vertical wall  [V]", x, 407, 295, 42,
                    self.wall_mode and self.orientation == Orientation.VERTICAL)
        if self.wall_mode:
            self.text("Hover over a four-cell junction.", x, 466, self.MUTED, self.small)
            self.text("Green = legal; red = illegal.", x, 490, self.MUTED, self.small)
        else:
            self.text("Click a highlighted square to move.", x, 466, self.MUTED, self.small)
        if self.message and self.controller.is_human_turn():
            self.text(self.message, x, 520, self.RED, self.small)
        self.button("restart", "Restart  [R]", x, 563, 295, 42)
        self.button("menu", "Main menu  [Esc]", x, 615, 295, 42)
