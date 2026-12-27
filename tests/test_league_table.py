import pytest
import src.league_table as lt
from unittest.mock import Mock
import src.client as client

first = {
        "position": 1,
        "team": {
            "id": 65,
            "name": "Manchester City FC",
            "shortName": "Man City",
            "tla": "MCI",
            "crest": "https://crests.football-data.org/65.png",
        },
        "playedGames": 38,
        "form": "D,W,W,W,W",
        "won": 28,
        "draw": 7,
        "lost": 3,
        "points": 91,
        "goalsFor": 96,
        "goalsAgainst": 34,
        "goalDifference": 62,
    }

# python -m pytest tests/test_league_table.py
@pytest.fixture
def mock_client(fake_response):
    fake_client = Mock(spec=client.footballClient)
    fake_client.getStandings.return_value = fake_response
    return fake_client

def test_get_league(mock_client,fake_response):
    code = fake_response["competition"]["code"]
    test_league = lt.get_league(mock_client,code)
    assert test_league.season == "2026"
    assert test_league.currentMatchday == 38
    assert test_league.leagueName == "Bundesliga"
    assert test_league.leagueCode == "BL1"
    assert test_league.leagueTable == [lt.Team.from_api(team) for team in fake_response["standings"][0]["table"]]

@pytest.mark.parametrize("position, team",
[(1, lt.Team.from_api(first)),(0, None),(-1, None),(5, None)])
def test_get_team_position(position,team,mock_client):
    test_league = lt.get_league(mock_client,None)
    test_team = lt.get_team_by_position(test_league,position)
    assert test_team == team