from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from src import display

# python -m pytest tests/test_display.py

def make_team(**changes):
    data = dict(name="Arsenal FC", position=1, points=40, gamesPlayed=18, wins=12,
                draws=4, losses=2, goalsScored=35, goalsConceded=15, goalDifference=20)
    data.update(changes)
    return SimpleNamespace(**data)


def make_match(**changes):
    data = dict(homeTeam="Arsenal FC", awayTeam="Chelsea FC", status="FINISHED",
                homeScore=2, awayScore=1, matchDay=5,
                matchDate=datetime(2026, 9, 12, 14, 0, tzinfo=timezone.utc))
    data.update(changes)
    return SimpleNamespace(**data)


def test_show_table(capsys):
    league = SimpleNamespace(
        leagueName="Premier League",
        season="2026",
        leagueTable=[make_team(), make_team(name="Liverpool FC", position=2)],
    )

    display.show_table(league)

    output = capsys.readouterr().out
    assert "Premier League (2026)" in output
    assert output.index("Arsenal FC") < output.index("Liverpool FC")


@pytest.mark.parametrize("difference, expected", [(20, "(+20)"), (-3, "(-3)")])
def test_show_team(capsys, difference, expected):
    display.show_team(make_team(goalDifference=difference))

    output = capsys.readouterr().out
    assert "Arsenal FC - position 1, 40 points" in output
    assert "Played 18: 12W 4D 2L" in output
    assert expected in output


def test_show_matches_empty(capsys):
    display.show_matches("Game week 5", [])

    output = capsys.readouterr().out
    assert "Game week 5" in output
    assert "No matches to show." in output


@pytest.mark.parametrize("status, expected", [
    ("FINISHED", "2 - 1"),
    ("AWARDED", "2 - 1"),
    ("IN_PLAY", "LIVE"),
    ("PAUSED", "LIVE"),
    ("SCHEDULED", "vs"),
    ("TIMED", "vs"),
    ("POSTPONED", "POSTPONED"),
])
def test_show_matches_status(capsys, status, expected):
    display.show_matches("Fixtures", [make_match(status=status)])

    output = capsys.readouterr().out
    assert expected in output
    assert "Arsenal FC" in output
    assert "Chelsea FC" in output