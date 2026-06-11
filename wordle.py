import json
import os
import random
import sys

WORDS = [
    "apple", "brave", "crane", "drake", "eagle", "fable", "grace", "haste",
    "ivory", "joust", "knave", "lapse", "maple", "noble", "ocean", "piano",
    "quill", "raven", "slate", "tiger", "ultra", "vivid", "waltz", "xerox",
    "yacht", "zonal", "amber", "blaze", "chess", "diner", "ember", "flint",
    "grove", "hedge", "icing", "jewel", "karma", "lance", "metal", "nerve",
    "olive", "pixel", "queen", "ridge", "storm", "thorn", "urban", "vapor",
    "witch", "xylem", "yearn", "zebra", "audit", "banjo", "crisp", "depot",
    "epoch", "frond", "glyph", "harsh", "inbox", "jazzy", "knoll", "lunar",
    "marsh", "nymph", "optic", "plumb", "quirk", "risky", "scald", "tryst",
    "unify", "vouch", "wrath", "expel", "young", "zesty", "abide", "boxer",
    "cleft", "delve", "exert", "fetid", "gloom", "homer", "icier", "jumpy",
    "kinky", "larva", "mirth", "notch", "ovoid", "plank", "quota", "rivet",
    "shrub", "toxin", "umbra", "verge", "windy", "exude", "yodel", "zippy",
]

STATS_FILE = os.path.join(os.path.dirname(__file__), "stats.json")

GREEN  = "\033[42m\033[30m"
YELLOW = "\033[43m\033[30m"
GRAY   = "\033[100m\033[37m"
RESET  = "\033[0m"
BOLD   = "\033[1m"
DIM    = "\033[2m"

def load_stats():
    if os.path.exists(STATS_FILE):
        with open(STATS_FILE) as f:
            return json.load(f)
    return {"played": 0, "won": 0, "streak": 0, "best_streak": 0, "guess_dist": {str(i): 0 for i in range(1, 7)}}

def save_stats(stats):
    with open(STATS_FILE, "w") as f:
        json.dump(stats, f, indent=2)

def score_guess(guess, answer):
    result = ["gray"] * 5
    answer_counts = {}
    for i, ch in enumerate(answer):
        answer_counts[ch] = answer_counts.get(ch, 0) + 1

    # green pass
    for i in range(5):
        if guess[i] == answer[i]:
            result[i] = "green"
            answer_counts[guess[i]] -= 1

    # yellow pass
    for i in range(5):
        if result[i] == "green":
            continue
        if guess[i] in answer_counts and answer_counts[guess[i]] > 0:
            result[i] = "yellow"
            answer_counts[guess[i]] -= 1

    return result

def render_row(guess, colors):
    cells = []
    for ch, color in zip(guess, colors):
        if color == "green":
            cells.append(f"{GREEN} {ch.upper()} {RESET}")
        elif color == "yellow":
            cells.append(f"{YELLOW} {ch.upper()} {RESET}")
        else:
            cells.append(f"{GRAY} {ch.upper()} {RESET}")
    return "  " + " ".join(cells)

def render_keyboard(used):
    rows = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
    lines = []
    for row in rows:
        parts = []
        for ch in row:
            color = used.get(ch)
            if color == "green":
                parts.append(f"{GREEN}{ch}{RESET}")
            elif color == "yellow":
                parts.append(f"{YELLOW}{ch}{RESET}")
            elif color == "gray":
                parts.append(f"{GRAY}{ch}{RESET}")
            else:
                parts.append(ch)
        lines.append("  " + " ".join(parts))
    return "\n".join(lines)

def print_stats(stats):
    played = stats["played"]
    won = stats["won"]
    pct = int(won / played * 100) if played else 0
    print(f"\n{BOLD}  Statistics{RESET}")
    print(f"  Played: {played}  Won: {won} ({pct}%)  "
          f"Streak: {stats['streak']}  Best: {stats['best_streak']}")
    print(f"\n{BOLD}  Guess distribution{RESET}")
    dist = stats["guess_dist"]
    max_val = max(int(v) for v in dist.values()) or 1
    for k in sorted(dist):
        bar_len = int(int(dist[k]) / max_val * 20)
        bar = "█" * bar_len if bar_len else "▏"
        print(f"  {k}  {bar} {dist[k]}")

def play():
    answer = random.choice(WORDS)
    guesses = []
    used = {}

    print(f"\n{BOLD}  W O R D L E{RESET}  — 6 guesses, 5-letter words\n")

    for attempt in range(1, 7):
        # redraw board
        os.system("cls" if os.name == "nt" else "clear")
        print(f"\n{BOLD}  W O R D L E{RESET}  — 6 guesses, 5-letter words\n")
        for g, cols in guesses:
            print(render_row(g, cols))
        # empty rows
        for _ in range(6 - len(guesses)):
            print("  " + " ".join(f"{DIM}[ ]{RESET}" for _ in range(5)))
        print()
        print(render_keyboard(used))
        print()

        while True:
            try:
                raw = input(f"  Guess {attempt}/6: ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                print("\n  Bye!")
                sys.exit(0)
            if len(raw) != 5 or not raw.isalpha():
                print("  Enter a 5-letter word.")
                continue
            break

        colors = score_guess(raw, answer)
        guesses.append((raw, colors))

        # update keyboard
        priority = {"green": 3, "yellow": 2, "gray": 1}
        for ch, color in zip(raw, colors):
            if priority[color] > priority.get(used.get(ch, "gray"), 0):
                used[ch] = color

        if raw == answer:
            os.system("cls" if os.name == "nt" else "clear")
            print(f"\n{BOLD}  W O R D L E{RESET}\n")
            for g, cols in guesses:
                print(render_row(g, cols))
            print(f"\n  {BOLD}Nice! You got it in {attempt}!{RESET}\n")
            return True, attempt

    os.system("cls" if os.name == "nt" else "clear")
    print(f"\n{BOLD}  W O R D L E{RESET}\n")
    for g, cols in guesses:
        print(render_row(g, cols))
    print(f"\n  The word was {BOLD}{answer.upper()}{RESET}\n")
    return False, None

def main():
    stats = load_stats()

    while True:
        won, guesses = play()
        stats["played"] += 1
        if won:
            stats["won"] += 1
            stats["streak"] += 1
            stats["best_streak"] = max(stats["streak"], stats["best_streak"])
            stats["guess_dist"][str(guesses)] += 1
        else:
            stats["streak"] = 0
        save_stats(stats)
        print_stats(stats)

        print()
        try:
            again = input("  Play again? [y/N] ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            again = "n"
        if again != "y":
            print("  Thanks for playing!\n")
            break

if __name__ == "__main__":
    main()
