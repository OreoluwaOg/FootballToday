from src.models import Match, Matches

PLAYED = ("FINISHED", "AWARDED")


def get_fixtures(client, code, season=None) -> list[Match]:
    return Matches.from_api(client.getMatches(code, season)).seasonFixtures


def by_matchweek(matches: list[Match], week: int) -> list[Match]:
    return sorted((m for m in matches if m.matchDay == week), key=lambda m: m.matchDate)


def by_team(matches: list[Match], team_id: int) -> list[Match]:
    return sorted(
        (m for m in matches if team_id in (m.homeTeamId, m.awayTeamId)),
        key=lambda m: m.matchDate,
    )


def last_played(matches: list[Match], n: int = 5) -> list[Match]:
    played = [m for m in matches if m.status in PLAYED]
    return sorted(played, key=lambda m: m.matchDate)[-n:]


def last_matchweek(matches: list[Match]) -> int:
    return max((m.matchDay for m in matches if m.matchDay is not None), default=0)
