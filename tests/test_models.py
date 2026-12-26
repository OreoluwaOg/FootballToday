import pytest
from src.models import League, Team , Match , Matches
from datetime import datetime,timezone

# python -m pytest tests/test_models.py

expected_team = Team(
    name = "Manchester City FC",
    id = 65,
    position = 1,
    gamesPlayed = 38,
    wins = 28,
    draws= 7,
    losses = 3,
    points = 91,
    goalsScored = 96,
    goalsConceded = 34,
    goalDifference = 62
)

expected_first = Match(
    id=1001,
    homeTeam="Arsenal FC",
    awayTeam="Chelsea FC",
    homeScore=2,
    awayScore=1,
    matchDay=1,
    matchDate=datetime(2026, 8, 22, 15, 0, tzinfo=timezone.utc),
    status="FINISHED",
    winner="HOME_TEAM",
    homeTeamId=57,
    awayTeamId=61,
)

expected_scheduled = Match(
    id=1004,
    homeTeam="Chelsea FC",
    awayTeam="Liverpool FC",
    homeScore=None,
    awayScore=None,
    matchDay=3,
    matchDate=datetime(2026, 8, 22, 15, 0, tzinfo=timezone.utc),
    status="SCHEDULED",
    winner=None,
    homeTeamId=61,
    awayTeamId=64,
)

def test_League_Table(fake_response):
    x = League.from_api(fake_response)
    assert x.leagueTable[0] == expected_team
    assert len(x.leagueTable) == 4
    assert x.leagueCode == "BL1"
    assert x.currentMatchday == 38
    assert [t.name for t in x.leagueTable] == [
    "Manchester City FC", "Arsenal FC", "Liverpool FC", "Aston Villa FC"
]

test_matchday = (1,1,2,3)
test_winner = ("HOME_TEAM", "DRAW", "AWAY_TEAM", None)
def test_season_fixtures(fake_matches):
    x = Matches.from_api(fake_matches)
    assert x.seasonFixtures[0] == expected_first
    assert len(x.seasonFixtures) == 4
    assert expected_scheduled in x.seasonFixtures
    assert x.seasonFixtures[1].winner == "DRAW"
    for i in range(len(x.seasonFixtures)):
        assert x.seasonFixtures[i].matchDay == test_matchday[i]
        assert x.seasonFixtures[i].winner == test_winner[i]