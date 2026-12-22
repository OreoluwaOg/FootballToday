import pytest
from src.models import League_Table, Team

# python -m pytest tests/test_models.py

expected = Team(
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

def test_League_Table(fake_response):
    x = League_Table.from_api(fake_response)
    assert x.teams[0] == expected
    assert len(x.teams) == 4
    assert [t.name for t in x.teams] == [
    "Manchester City FC", "Arsenal FC", "Liverpool FC", "Aston Villa FC"
]