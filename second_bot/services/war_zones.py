
import re
from html import escape

from services.war_od import extract_player_name
from services.war_combos import _read_current_roster


ZONE_EMOJI = {
    "голову": "🗣️",
    "грудь": "🫁",
    "живот": "🫃",
    "пояс": "🪢",
    "ноги": "🦵",
}


def update_zone_history(history: dict, text: str, turn: int) -> None:
    teams = _read_current_roster(text)
    if teams:
        history["_teams"] = teams

    recorded = history.setdefault("_recorded_turns", {})

    in_combat = False
    recorded_this_turn = set()

    for line in text.splitlines():
        if "Ход боя:" in line:
            in_combat = True
            continue

        if in_combat and "Следующий ход:" in line:
            break

        if not in_combat or "бьет" not in line:
            continue

        left, right = line.split("бьет", 1)
        player = extract_player_name(left)

        if not player or player in recorded_this_turn:
            continue

        match = re.search(
            r"\bв\s+(голову|грудь|живот|пояс|ноги)\b",
            right,
        )

        if not match:
            continue

        if recorded.get(player) == turn:
            continue

        zone = ZONE_EMOJI[match.group(1)]
        history.setdefault(player, []).append(zone)
        recorded[player] = turn
        recorded_this_turn.add(player)


def format_zone_history(
    history: dict,
    turn: int,
    player_clans: dict,
) -> str:

    lines = [f"🎯 <b>Зоны ударов — ход {turn}</b>"]

    teams = history.get("_teams", {})

    for team_name in ("🔵 Защитники", "🔴 Нападающие"):
        team = teams.get(team_name)
        if not team:
            continue

        lines.extend([
            "",
            f"<b>{team_name}: {escape(team['clan'])}</b>",
        ])

        for index, player in enumerate(team["players"]):
            zones = history.get(player, [])
            clan = player_clans.get(player, "")
            clan_emoji = clan.split()[0] if clan else ""

            if index == 0:
                lines.append("")

            lines.append(
                f"<b>{escape(clan_emoji + player)}</b>"
            )

            if zones:
                lines.append(
                    "<blockquote expandable>"
                    + "".join(zones)
                    + "</blockquote>"
                )

    return "\n".join(lines)
