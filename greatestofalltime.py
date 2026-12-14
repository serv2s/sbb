#BY SABA MURUUUU


import os
import random
import sys
import time

# Cross-platform non-blocking single-key reader
if os.name == "nt":
    import msvcrt

    def read_key():
        if not msvcrt.kbhit():
            return None
        ch = msvcrt.getch()
        if ch in (b"\x00", b"\xe0"):  # Arrow / special keys on Windows
            ext = msvcrt.getch()
            if ext == b"K":
                return "LEFT"
            if ext == b"M":
                return "RIGHT"
            return None
        try:
            return ch.decode("utf-8").lower()
        except UnicodeDecodeError:
            return None

else:
    import select
    import termios
    import tty

    class RawTerminal:
        def __init__(self):
            self.fd = sys.stdin.fileno()
            self.old_settings = None

        def __enter__(self):
            self.old_settings = termios.tcgetattr(self.fd)
            tty.setcbreak(self.fd)
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            if self.old_settings is not None:
                termios.tcsetattr(self.fd, termios.TCSADRAIN, self.old_settings)

    def read_key():
        if select.select([sys.stdin], [], [], 0)[0]:
            ch = sys.stdin.read(1)
            if ch == "\x1b":
                # Consume arrow sequence like "\x1b[C"
                if select.select([sys.stdin], [], [], 0.005)[0]:
                    seq = sys.stdin.read(2)
                    if seq == "[D":
                        return "LEFT"
                    if seq == "[C":
                        return "RIGHT"
                return None
            return ch.lower()
        return None


# ANSI color helpers
RESET = "\033[0m"
CYAN = "\033[96m"
RED = "\033[91m"
DARK_RED = "\033[31m"
MAGENTA = "\033[95m"
YELLOW = "\033[93m"
WHITE = "\033[97m"
GRAY = "\033[90m"
HIDE_CURSOR = "\033[?25l"
SHOW_CURSOR = "\033[?25h"


def move_cursor(x, y):
    # ANSI cursor positions are 1-based
    sys.stdout.write(f"\033[{y + 1};{x + 1}H")


def draw_border(width, height):
    sys.stdout.write(GRAY)
    for x in range(width):
        move_cursor(x, 0)
        sys.stdout.write("═")
        move_cursor(x, height - 1)
        sys.stdout.write("═")
    for y in range(height):
        move_cursor(0, y)
        sys.stdout.write("║")
        move_cursor(width - 1, y)
        sys.stdout.write("║")

    move_cursor(0, 0)
    sys.stdout.write("╔")
    move_cursor(width - 1, 0)
    sys.stdout.write("╗")
    move_cursor(0, height - 1)
    sys.stdout.write("╚")
    move_cursor(width - 1, height - 1)
    sys.stdout.write("╝")
    sys.stdout.write(RESET)


def run_game(width=40, height=22):
    os.system("cls" if os.name == "nt" else "clear")
    sys.stdout.write(HIDE_CURSOR)
    sys.stdout.flush()

    player_x = width // 2
    player_y = height - 2
    score = 0
    speed_delay = 0.065  # Seconds per tick; smaller = faster
    is_game_over = False

    # Each obstacle is a dict: {"x": int, "y": int, "symbol": str}
    obstacles = []
    draw_border(width, height)

    while not is_game_over:
        # 1. Handle non-blocking input
        while True:
            key = read_key()
            if key is None:
                break
            move_cursor(player_x, player_y)
            sys.stdout.write(" ")

            if key in ("a", "LEFT") and player_x > 1:
                player_x -= 1
            elif key in ("d", "RIGHT") and player_x < width - 2:
                player_x += 1

        # 2. Spawn new obstacles (~35% chance per tick)
        if random.randint(0, 99) < 35:
            symbol = "V" if random.randint(0, 4) == 0 else "#"
            obstacles.append({
                "x": random.randint(1, width - 2),
                "y": 1,
                "symbol": symbol,
            })

        # 3. Update & draw obstacles
        for i in range(len(obstacles) - 1, -1, -1):
            obs = obstacles[i]

            move_cursor(obs["x"], obs["y"])
            sys.stdout.write(" ")

            obs["y"] += 1

            # Check collision with player
            if obs["x"] == player_x and obs["y"] == player_y:
                is_game_over = True
                break

            # Remove if past bottom border, otherwise redraw
            if obs["y"] >= height - 1:
                obstacles.pop(i)
                score += 10
                if score % 100 == 0 and speed_delay > 0.020:
                    speed_delay = round(max(0.020, speed_delay - 0.003), 4)
            else:
                color = MAGENTA if obs["symbol"] == "V" else RED
                move_cursor(obs["x"], obs["y"])
                sys.stdout.write(f"{color}{obs['symbol']}{RESET}")

        # 4. Draw player
        move_cursor(player_x, player_y)
        sys.stdout.write(f"{CYAN}^{RESET}")

        # 5. Update HUD
        move_cursor(2, 0)
        sys.stdout.write(f"{WHITE} SCORE: {score} {RESET}")
        sys.stdout.flush()

        time.sleep(speed_delay)

    # Game Over screen
    move_cursor(player_x, player_y)
    sys.stdout.write(f"{DARK_RED}X{RESET}")

    move_cursor(width // 2 - 5, height // 2)
    sys.stdout.write(f"{RED}GAME OVER!{RESET}")
    sys.stdout.flush()


def main():
    if os.name == "nt":
        os.system("title NEON DODGE")
        # Enable ANSI escape sequences on Windows terminals
        os.system("")

    try:
        if os.name == "nt":
            while True:
                run_game()
                move_cursor(20 - 11, 11 + 2)
                sys.stdout.write(f"{YELLOW}Press [R] to Restart or [Q] to Quit{RESET}")
                sys.stdout.flush()
                while True:
                    key = read_key()
                    if key in ("r", "q"):
                        break
                    time.sleep(0.02)
                if key == "q":
                    break
        else:
            with RawTerminal():
                while True:
                    run_game()
                    move_cursor(20 - 11, 11 + 2)
                    sys.stdout.write(f"{YELLOW}Press [R] to Restart or [Q] to Quit{RESET}")
                    sys.stdout.flush()
                    while True:
                        key = read_key()
                        if key in ("r", "q"):
                            break
                        time.sleep(0.02)
                    if key == "q":
                        break
    finally:
        sys.stdout.write(f"{SHOW_CURSOR}{RESET}\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
