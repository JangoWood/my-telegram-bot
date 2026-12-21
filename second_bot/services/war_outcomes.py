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


def update_outcome_history(history: dict, text: str) -> None:
    teams = _read_current_roster(text)
    if teams:
        history["_teams"] = teams

    in_combat = False

    for line in text.splitlines():
        if "Ход боя:" in line:
            in_combat = True
            continue

        if in_combat and "Следующий ход:" in line:
            break

        if not in_combat or "бьет" not in line:
            continue

        _, right = line.split("бьет", 1)

        zone_match = re.search(
            r"\bв\s+(голову|грудь|живот|пояс|ноги)\b",
            right,
        )
        if not zone_match:
            continue

        # Определяем цель атаки.
        after_zone = right[zone_match.end():]

        if re.search(r"\bпо\b", after_zone):
            target_text = after_zone.split("по", 1)[1]
        else:
            target_text = right[:zone_match.start()]

        target = extract_player_name(target_text)
        if not target:
            continue

        # Определяем результат атаки.
        if "увернулся от удара" in line:
            result = "⚡️"
        elif (
            "попадает в блок" in line
            or "заблокировал удар" in line
        ):
            result = "🛡️"
        else:
            result = "⚔️"

        zone = ZONE_EMOJI[zone_match.group(1)]
        history.setdefault(target, []).append(
            f"[{zone}{result}]"
        )


def format_outcome_history(
    history: dict,
    turn: int,
    player_clans: dict,
) -> str:

    lines = [f"🛡️ <b>Блоки и увороты — ход {turn}</b>"]
    teams = history.get("_teams", {})

    for team_name in ("🔵 Защитники", "🔴 Нападающие"):
        team = teams.get(team_name)
        if not team:
            continue

        lines.extend([
            "",
            f"<b>{team_name}: {escape(team['clan'])}</b>",
        ])

        clan_emoji = team["clan"].split(maxsplit=1)[0]

        for player in team["players"]:
            outcomes = history.get(player, [])

            #lines.append("")
            lines.append(
                f"<b>{escape(clan_emoji + player)}</b>"
            )

            if outcomes:
                lines.append(
                    "<blockquote expandable>"
                    + "".join(outcomes)
                    + "</blockquote>"
                )

    return "\n".join(lines)