from src.models import League, Team


def get_league(client, code, season=None) -> League:
    return League.from_api(client.getStandings(code, season))


def get_team_by_position(league: League, position: int) -> Team | None:
    return next((t for t in league.leagueTable if t.position == position), None)
