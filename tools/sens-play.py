#!/usr/bin/env python3
"""Грати проти SENS у терміналі. Правила й вибір ходу - лише в lib/sens/chess.lisp;
тут тільки запуск sens і назви клітинок.

    sens-play.py                 партія: ви білі, хід пишіть як e2e4 (перетворення - e7e8q)
    sens-play.py e2e4 ...        надрукувати відповідь на ці ходи й вийти
    sens-play.py --test          звірка з опублікованими таблицями ходів
"""
import os
import re
import subprocess
import sys
import tempfile

RULES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib", "sens", "chess.lisp")
PROMOTE = {"": 0, "n": 2, "b": 3, "r": 4, "q": 5}
LETTERS = ".PNBRQKpnbrqk"
PERFT = """
(визначити вузли
  (функція (п г)
    (за-умовою
      ((тотожне? г 1) (довжина (дозволені п) 0))
      (істина (вузли-ходів п (дозволені п) г 0)))))
(визначити вузли-ходів
  (функція (п ходи г сума)
    (за-умовою
      ((атом? ходи) сума)
      (істина (вузли-ходів п (решта ходи) г (додати сума (вузли (зробити п (перше ходи)) (відняти г 1))))))))
"""


def sens(expression, extra=""):
    with open(RULES, encoding="utf-8") as source:
        program = source.read() + extra + f"\n(друкувати {expression})\n"
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "p.lisp")
        with open(path, "w", encoding="utf-8") as out:
            out.write(program)
        done = subprocess.run(["sens", path], capture_output=True, timeout=1800)
    if done.returncode:
        sys.exit(done.stderr.decode("utf-8", "replace")[-600:])
    return done.stdout.decode("utf-8", "replace").splitlines()[0]


def square(name):
    return "abcdefgh".index(name[0]) + 8 * (int(name[1]) - 1)


def name(number):
    return "abcdefgh"[number % 8] + str(number // 8 + 1)


def move(text):
    found = re.fullmatch(r"([a-h][1-8])[ -]?([a-h][1-8])([nbrq]?)", text.strip().lower())
    return (square(found[1]), square(found[2]), PROMOTE[found[3]]) if found else None


def after(moves):
    position = "(початкова)"
    for start, end, piece in moves:
        position = f"(зробити {position} (хід {start} {end} {piece}))"
    return position


def look(moves):
    """(дошка, дозволені ходи, чи шах) після ходів - усе каже SENS."""
    text = sens(f"(нехай ((п {after(moves)})) (список (дошка п) (дозволені п) (шах (дошка п) (чий-хід п))))")
    board = [int(x) for x in re.match(r"\(\(([^()]*)\)", text)[1].split()]
    legal = [tuple(map(int, m)) for m in re.findall(r"\((\d+) (\d+) (\d+)\)", text)]
    return board, legal, text.rstrip(")").endswith("так")


def show(board):
    for rank in range(7, -1, -1):
        print(rank + 1, " ".join(LETTERS[board[rank * 8 + file]] for file in range(8)))
    print("  a b c d e f g h")


def reply(moves):
    text = sens(f"(обрати {after(moves)})")
    found = re.match(r"\((\d+) (\d+) (\d+)\)", text)
    return tuple(map(int, found.groups())) if found else None


def play():
    moves = []
    while True:
        board, legal, check = look(moves)
        show(board)
        if not legal:
            print("Мат." if check else "Пат.")
            return
        chosen = None
        while chosen not in legal:
            text = input("Ваш хід (або стоп): ")
            if text.strip() == "стоп":
                return
            chosen = move(text)
            if chosen not in legal:
                print("Такого ходу нема.")
        moves.append(chosen)
        print("SENS думає...")
        answer = reply(moves)
        if answer is None:
            continue
        print("SENS:", name(answer[0]) + name(answer[1]))
        moves.append(answer)


def position(fen):
    rows, side, castle, passant = fen.split()[:4]
    cells = []
    for row in reversed(rows.split("/")):
        for token in row:
            cells += [0] * int(token) if token.isdigit() else [LETTERS.index(token)]
    flags = " ".join("1" if c in castle else "0" for c in "KQkq")
    return "(позиція (як-є ({})) {} (як-є ({})) {})".format(
        " ".join(map(str, cells)), 1 if side == "w" else 2, flags, -1 if passant == "-" else square(passant))


def test():
    """Числа - з таблиць Perft Results (chessprogramming.org)."""
    cases = [
        ("початкова", "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq -", [20, 400]),
        ("Kiwipete", "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq -", [48, 2039]),
        ("позиція 3", "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - -", [14, 191]),
        ("позиція 4", "r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq -", [6, 264]),
    ]
    failed = 0
    for title, fen, expected in cases:
        for depth, want in enumerate(expected, 1):
            got = sens(f"(вузли {position(fen)} {depth})", PERFT)
            failed += got != str(want)
            print(("так" if got == str(want) else "НІ "), title, "глибина", depth, "-", got, f"(чекали {want})", flush=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--test"]:
        test()
    elif sys.argv[1:]:
        answer = reply([move(a) for a in sys.argv[1:]])
        print(name(answer[0]) + name(answer[1]) if answer else "ходів нема")
    else:
        play()
