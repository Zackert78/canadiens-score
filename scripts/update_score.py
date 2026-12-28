import json
import urllib.request
from datetime import datetime, timezone

API_URL = "https://nhl-score-api.herokuapp.com/api/scores/latest"
OUTPUT_FILE = "public/score.txt"


def get_score():
    request = urllib.request.Request(
        API_URL,
        headers={"User-Agent": "CanadiensScore/1.0"}
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        data = json.loads(response.read().decode("utf-8"))

    games = data.get("games", [])

    # Find games involving Montreal.
    habs_games = [
        game for game in games
        if (
            game.get("teams", {}).get("home", {}).get("abbreviation") == "MTL"
            or
            game.get("teams", {}).get("away", {}).get("abbreviation") == "MTL"
        )
    ]

    if not habs_games:
        return "MTL no game"

    # Prefer a live game; otherwise use the most recent game.
    live_games = [
        game for game in habs_games
        if game.get("status", {}).get("state") == "LIVE"
    ]

    candidates = live_games or habs_games

    game = max(
        candidates,
        key=lambda g: g.get("startTime", "")
    )

    home = game["teams"]["home"]["abbreviation"]
    away = game["teams"]["away"]["abbreviation"]

    scores = game.get("scores", {})

    home_score = scores.get(home, 0)
    away_score = scores.get(away, 0)

    opponent = away if home == "MTL" else home

    habs_score = home_score if home == "MTL" else away_score
    opponent_score = away_score if home == "MTL" else home_score

    return f"MTL {habs_score}-{opponent_score} {opponent}"


def main():
    import os

    os.makedirs("public", exist_ok=True)

    score = get_score()
    output = score + "\n"
    changed = True

    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "r", encoding="utf-8") as file:
            changed = file.read() != output

    if changed:
        with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
            file.write(output)
        print(f"Updated Canadiens score: {score}")
    else:
        print(f"Canadiens score unchanged: {score}")

    github_output = os.environ.get("GITHUB_OUTPUT")
    if github_output:
        with open(github_output, "a", encoding="utf-8") as file:
            file.write(f"changed={'true' if changed else 'false'}\n")


if __name__ == "__main__":
    main()
