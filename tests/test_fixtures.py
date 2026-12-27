import pytest
from src import client
from src import fixtures as fx
from unittest.mock import Mock

# python -m pytest tests/test_fixtures.py

@pytest.fixture
def mock_client(fake_matches):
    fake_client = Mock(spec=client.footballClient)
    fake_client.getMatches.return_value = fake_matches
    return fake_client

def match(id, day, date, home=1, away=2, status="FINISHED"):
    played = status in fx.PLAYED
    return fx.Match(
        id=id,
        homeTeam=f"Team {home}",
        awayTeam=f"Team {away}",
        homeTeamId=home,
        awayTeamId=away,
        homeScore=2 if played else None,
        awayScore=1 if played else None,
        matchDay=day,
        matchDate=date,
        status=status,
        winner="HOME_TEAM" if played else None,
    )


late = match(1, 2, "2026-08-30T15:00:00Z", home=3, away=1)
early = match(2, 1, "2026-08-22T15:00:00Z")
awarded = match(3, 2, "2026-08-29T15:00:00Z", home=4, away=5, status="AWARDED")
upcoming = match(4, 3, "2026-09-05T15:00:00Z", status="SCHEDULED")
MATCHES = [late, upcoming, early, awarded]

def test_get_fixtures(mock_client, fake_matches):
    result = fx.get_fixtures(mock_client, "BL1")
    assert result == fx.Matches.from_api(fake_matches).seasonFixtures

def test_by_matchweek():
    assert fx.by_matchweek(MATCHES, 2) == [awarded, late]

def test_by_team():
    assert fx.by_team(MATCHES, 1) == [early, late, upcoming]

def test_last_played():
    assert fx.last_played(MATCHES, 2) == [awarded, late]

@pytest.mark.parametrize("matches, week", [(MATCHES, 3), ([], 0)])
def test_last_matchweek(matches, week):
    assert fx.last_matchweek(matches) == week