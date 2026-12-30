import pytest
from src import client
from unittest.mock import Mock

@pytest.fixture(autouse=True)
def fake_key(monkeypatch):
    monkeypatch.setattr(client.footballClient,"API_KEY","fake")

@pytest.fixture
def mock_client(fake_response,fake_matches):
    fake_client = Mock(spec=client.footballClient)
    fake_client.getStandings.return_value = fake_response
    fake_client.getMatches.return_value = fake_matches
    return fake_client

@pytest.fixture
def fake_response():
    fake_response = {
        "filters": {
            "season": "2026"
    },
        "competition": {
            "id": 2002,
            "name": "Bundesliga",
            "code": "BL1",
            "type": "LEAGUE",
            "emblem": "https://crests.football-data.org/BL1.png"
        },
        "season": {
            "id": 2403,
            "startDate": "2026-08-15",
            "endDate": "2027-05-23",
            "currentMatchday": 38,
        },
        "standings": [
            {
                "stage": "REGULAR_SEASON",
                "type": "TOTAL",
                "table": [
                    {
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
                    },
                    {
                        "position": 2,
                        "team": {
                            "id": 57,
                            "name": "Arsenal FC",
                            "shortName": "Arsenal",
                            "tla": "ARS",
                            "crest": "https://crests.football-data.org/57.png",
                        },
                        "playedGames": 38,
                        "form": "W,W,L,W,W",
                        "won": 28,
                        "draw": 5,
                        "lost": 5,
                        "points": 89,
                        "goalsFor": 91,
                        "goalsAgainst": 29,
                        "goalDifference": 62,
                    },
                    {
                        "position": 3,
                        "team": {
                            "id": 64,
                            "name": "Liverpool FC",
                            "shortName": "Liverpool",
                            "tla": "LIV",
                            "crest": "https://crests.football-data.org/64.png",
                        },
                        "playedGames": 38,
                        "form": "W,D,W,W,D",
                        "won": 24,
                        "draw": 10,
                        "lost": 4,
                        "points": 82,
                        "goalsFor": 86,
                        "goalsAgainst": 41,
                        "goalDifference": 45,
                    },
                    {
                        "position": 4,
                        "team": {
                            "id": 58,
                            "name": "Aston Villa FC",
                            "shortName": "Aston Villa",
                            "tla": "AVL",
                            "crest": "https://crests.football-data.org/58.png",
                        },
                        "playedGames": 38,
                        "form": "L,W,D,L,W",
                        "won": 20,
                        "draw": 8,
                        "lost": 10,
                        "points": 68,
                        "goalsFor": 76,
                        "goalsAgainst": 61,
                        "goalDifference": 15,
                    },
                ],
            }
        ],
    }
    return fake_response

@pytest.fixture
def fake_matches():
    fake_matches = {
    "filters": {"season": "2026"},
    "competition": {"id": 2021, "name": "Premier League", "code": "PL"},
    "matches": [
        {
            "id": 1001,
            "status": "FINISHED",
            "matchday": 1,
            "homeTeam": {"id": 57, "name": "Arsenal FC"},
            "awayTeam": {"id": 61, "name": "Chelsea FC"},
            "utcDate": "2026-08-22T15:00:00Z",
            "score": {
                "winner": "HOME_TEAM",
                "fullTime": {"home": 2, "away": 1},
            },
        },
        {
            "id": 1002,
            "status": "FINISHED",
            "matchday": 1,
            "homeTeam": {"id": 64, "name": "Liverpool FC"},
            "utcDate": "2026-08-22T15:00:00Z",
            "awayTeam": {"id": 65, "name": "Manchester City FC"},
            "score": {
                "winner": "DRAW",
                "fullTime": {"home": 1, "away": 1},
            },
        },
        {
            "id": 1003,
            "status": "FINISHED",
            "matchday": 2,
            "homeTeam": {"id": 58, "name": "Aston Villa FC"},
            "awayTeam": {"id": 57, "name": "Arsenal FC"},
            "utcDate": "2026-08-22T15:00:00Z",
            "score": {
                "winner": "AWAY_TEAM",
                "fullTime": {"home": 0, "away": 3},
            },
        },
        {
            "id": 1004,
            "status": "SCHEDULED",
            "matchday": 3,
            "homeTeam": {"id": 61, "name": "Chelsea FC"},
            "awayTeam": {"id": 64, "name": "Liverpool FC"},
            "utcDate": "2026-08-22T15:00:00Z",
            "score": {
                "winner": None,
                "fullTime": {"home": None, "away": None},
            },
        },
    ],}
    return fake_matches