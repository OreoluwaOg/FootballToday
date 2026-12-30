import requests

from src import display, fixtures, league_table
from src.client import footballClient
import logging

logging.basicConfig(level="WARNING")

# python -m src.main  -- Run

LEAGUES = {
    "1": ("Premier League", "PL"),
    "2": ("La Liga", "PD"),
    "3": ("Serie A", "SA"),
    "4": ("Bundesliga", "BL1"),
    "5": ("Ligue 1", "FL1"),
}

def ask_number(prompt, low, high):
    while True:
        value = input(prompt).strip()
        if value.isdecimal() and low <= int(value) <= high:
            return int(value)
        print(f"Enter a number from {low} to {high}.")

def team_menu(league, matches, is_current):
    if not league.leagueTable:
        print("No table available yet.")
        return
    position = ask_number("Team position: ", 1, len(league.leagueTable))
    team = league_table.get_team_by_position(league, position)
    if team is None:
        print("No team at that position.")
        return
    display.show_team(team)
    team_matches = fixtures.by_team(matches, team.id)
    if not is_current:
        display.show_matches("All fixtures", team_matches)
        return
    display.show_matches("Last 5 matches", fixtures.last_played(team_matches))
    if input("See all fixtures? [y/N]: ").strip().lower() == "y":
        display.show_matches("All fixtures", team_matches)


def league_menu(client, code):
    # None means current season, which keeps the cache TTL working
    season = None
    current_year = None
    while True:
        try:
            league = league_table.get_league(client, code, season)
            matches = fixtures.get_fixtures(client, code, season)
        except requests.exceptions.HTTPError as e:
            print(f"Could not get that data (HTTP {e.response.status_code}).")
            if season is None:
                return
            season = None
            continue
        if season is None:
            current_year = int(league.season)

        display.show_table(league)
        if season is None:
            week = league.currentMatchday
            display.show_matches(f"Game week {week}", fixtures.by_matchweek(matches, week))

        while True:
            choice = input("\n[t]eam  [w]eek  [s]eason  [b]ack: ").strip().lower()
            if choice == "t":
                team_menu(league, matches, season is None)
            elif choice == "w":
                maxWeek = fixtures.last_matchweek(matches)
                if maxWeek == 0:
                    print("Couldn't get Match Data")
                    continue
                week = ask_number("Game week: ", 1, maxWeek)
                display.show_matches(f"Game week {week}", fixtures.by_matchweek(matches, week))
            elif choice == "s":
                year = ask_number(f"Season start year ({current_year-3}-{current_year}): ", current_year-3, current_year)
                season = None if year == current_year else year
                break
            elif choice == "b":
                return

def main():
    client = footballClient()
    while True:
        print()
        for key, (name, _) in LEAGUES.items():
            print(f"{key}. {name}")
        choice = input("Choose a league (q to quit): ").strip().lower()
        if choice == "q":
            return
        if choice not in LEAGUES:
            print("Invalid choice.")
            continue
        try:
            league_menu(client, LEAGUES[choice][1])
        except RuntimeError as e:
            print(e)

if __name__ == "__main__":
    main()
