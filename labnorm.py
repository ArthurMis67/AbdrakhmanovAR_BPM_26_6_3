import os
import sys
import random

W, H = 31, 21
R = 5
dirs = [(0, -1), (-1, 0), (0, 1), (1, 0)]
controls = dict(zip("wasd", dirs))
reset = "\033[0m"


def generate():
    maze = [["#" for _ in range(W)] for _ in range(H)]
    maze[1][1] = "."
    stack = [(1, 1)]
    while stack:
        x, y = stack[-1]
        options = []
        for dx, dy in dirs:
            nx, ny = x + 2 * dx, y + 2 * dy
            if 0 < nx < W - 1 and 0 < ny < H - 1:
                if maze[ny][nx] == "#":
                    options.append((dx, dy))
        if not options:
            stack.pop()
            continue
        dx, dy = random.choice(options)
        maze[y + dy][x + dx] = "."
        maze[y + 2 * dy][x + 2 * dx] = "."
        stack.append((x + 2 * dx, y + 2 * dy))
    maze[H - 2][W - 2] = "E"
    return maze


def visible(maze, x, y, a, b):
    dx, dy = a - x, b - y
    if dx * dx + dy * dy > R * R:
        return False
    n = max(abs(dx), abs(dy)) * 4
    for i in range(1, n):
        u = round(x + dx * i / n)
        v = round(y + dy * i / n)
        if (u, v) != (a, b) and maze[v][u] == "#":
            return False
    return True


def draw(maze, x, y, seen, steps):
    colors = {"#": "\033[94m██", ".": "\033[37m··",
              "E": "\033[92mEX"}
    lines = ["=== ЛАБИРИНТ ===", f"Шаги: {steps} | WASD — ход, Q — выход"]
    for b in range(H):
        row = ""
        for a in range(W):
            if (a, b) == (x, y):
                row += "\033[93m@@"
            elif visible(maze, x, y, a, b):
                seen.add((a, b))
                row += colors[maze[b][a]]
            elif (a, b) in seen:
                row += "\033[90m" + colors[maze[b][a]][5:]
            else:
                row += reset + "  "
        lines.append(row + reset)
    print("\033[H\033[J" + "\n".join(lines), flush=True)


def get_key():
    if os.name == "nt":
        import msvcrt
        key = msvcrt.getwch()
        if key in ("\x00", "\xe0"):
            msvcrt.getwch()
            return ""
        return key.lower()
    if not sys.stdin.isatty():
        return input("Ход: ").lower()
    import tty
    import termios
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        return sys.stdin.read(1).lower()
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


def main():
    if os.name == "nt":
        os.system("")
    maze, seen = generate(), set()
    x, y, steps = 1, 1, 0
    while True:
        draw(maze, x, y, seen, steps)
        if maze[y][x] == "E":
            print(f"Победа! Пройдено шагов: {steps}")
            break
        key = get_key()
        if key == "q":
            break
        if key in controls:
            dx, dy = controls[key]
            if maze[y + dy][x + dx] != "#":
                x, y, steps = x + dx, y + dy, steps + 1


if __name__ == "__main__":
    main()