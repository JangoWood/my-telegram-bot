
import re
from html import escape

from services.war_od import extract_player_name


def parse_combo_details(text: str) -> dict:
    """Извлекает использованные комбинации и их счётчики из лога."""
    result = {}
    pending = None

    for line in text.splitlines():
        if "использует комбинацию" in line:
            prefix = line.split("использует комбинацию", 1)[0]
            player = extract_player_name(prefix)

            if not player:
                pending = None
                continue

            raw_name = line.split("использует комбинацию", 1)[1].strip()
            raw_name = raw_name.strip("*").strip()

            # Отбрасываем цель приёма: всё после " на "
            raw_name = re.split(r"\s+на\s+", raw_name, maxsplit=1)[0].strip()

            cost = ""
            cost_match = re.search(r"\s*(\([^()]*\))\s*$", raw_name)

            if cost_match:
                cost = cost_match.group(1)
                combo_name = raw_name[:cost_match.start()].strip()
            else:
                combo_name = raw_name

            pending = {
                "player": player,
                "combo": combo_name,
                "cost": cost,
            }
            continue

        count_match = re.search(
            r"Кол-во использований:\s*(\d+)\s*/\s*(\d+)",
            line,
        )

        if count_match and pending:
            used = int(count_match.group(1))
            maximum = int(count_match.group(2))

            result.setdefault(pending["player"], {})[
                pending["combo"]
            ] = {
                "used": used,
                "maximum": maximum,
                "cost": pending["cost"],
            }

            pending = None

    return result


def _read_current_roster(text: str) -> dict:
    """Читает кланы и игроков из верхней части лога."""
    teams = {}
    current_team = None

    for line in text.splitlines():
        if line.startswith("Ход боя:") or line.startswith("Следующий ход:"):
            break

        if line.startswith("🔵 Защитники:"):
            current_team = "🔵 Защитники"
            clan = line.split(":", 1)[1].split("💔", 1)[0].strip()
            teams[current_team] = {"clan": clan, "players": []}
            continue

        if line.startswith("🔴 Нападающие:"):
            current_team = "🔴 Нападающие"
            clan = line.split(":", 1)[1].split("💔", 1)[0].strip()
            teams[current_team] = {"clan": clan, "players": []}
            continue

        if current_team and re.match(r"^\s*\d+\.\s+", line):
            player = extract_player_name(line)

            if player and player not in teams[current_team]["players"]:
                teams[current_team]["players"].append(player)

    return teams


def update_combo_history(history: dict, text: str) -> None:
    """Обновляет накопительную историю комбинаций."""
    teams = _read_current_roster(text)

    if teams:
        history["_teams"] = teams

    combo_details = parse_combo_details(text)

    for player, combos in combo_details.items():
        for combo_name, details in combos.items():
            player_history = history.setdefault(player, {})

            player_history[combo_name] = {
                "cost": details["cost"],
                "used": details["used"],
                "maximum": details["maximum"],
            }


def format_combo_history(
    history: dict,
    turn: int,
    player_clans: dict,
) -> str:
    """Формирует накопительную историю комбинаций."""
    lines = [f"⚔️ <b>Использованные приёмы — ход {turn}</b>"]
    teams = history.get("_teams", {})

    for team_name in ("🔵 Защитники", "🔴 Нападающие"):
        team = teams.get(team_name)
        if not team:
            continue

        lines.append("")
        lines.append(f"<b>{team_name}: {escape(team['clan'])}</b>")

        for index, player in enumerate(team["players"]):
            if index == 0:
                lines.append("")

            clan_emoji = team["clan"].split(maxsplit=1)[0]
            lines.append(
                f"<b>{clan_emoji} {escape(player)}</b>"
            )

            combos = history.get(player, {})
            if not combos:
                quote = "Пока нет использованных приёмов"
            else:
                quote = "\n".join(
                    (
                        f"{escape(name)} "
                        f"{escape(details['cost'])} "
                        f"({details['used']}/{details['maximum']})"
                    ).strip()
                    for name, details in combos.items()
                )

            lines.append(
                f"<blockquote expandable>{quote}</blockquote>"
            )

    return "\n".join(lines)


