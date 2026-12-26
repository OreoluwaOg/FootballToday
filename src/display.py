from src.fixtures import PLAYED
from src.models import League, Match, Team


def show_table(league: League):
    print(f"\n{league.leagueName} ({league.season})")
    print(f"{'#':>2}  {'Team':<32}{'P':>3}{'W':>3}{'D':>3}{'L':>3}{'GF':>4}{'GA':>4}{'GD':>4}{'Pts':>4}")
    for t in league.leagueTable:
        print(f"{t.position:>2}  {t.name:<32}{t.gamesPlayed:>3}{t.wins:>3}{t.draws:>3}{t.losses:>3}"
              f"{t.goalsScored:>4}{t.goalsConceded:>4}{t.goalDifference:>4}{t.points:>4}")


def show_team(team: Team):
    print(f"\n{team.name} - position {team.position}, {team.points} points")
    print(f"Played {team.gamesPlayed}: {team.wins}W {team.draws}D {team.losses}L")
    print(f"Goals: {team.goalsScored} for, {team.goalsConceded} against ({team.goalDifference:+})")


def show_matches(title: str, matches: list[Match]):
    print(f"\n{title}")
    if not matches:
        print("No matches to show.")
        return
    for m in matches:
        date = m.matchDate.astimezone().strftime("%d %b %Y %H:%M")
        if m.status in PLAYED:
            middle = f"{m.homeScore} - {m.awayScore}"
        elif m.status in ("IN_PLAY", "PAUSED"):
            middle = "LIVE"
        elif m.status in ("SCHEDULED", "TIMED"):
            middle = "vs"
        else:
            middle = m.status
        print(f"GW{m.matchDay:<3}{date}  {m.homeTeam:>32}  {middle:^9}  {m.awayTeam}")
