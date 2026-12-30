import pytest
from src import main
from src.models import League , Matches , Team
from unittest.mock import patch, Mock , call
import requests
from types import SimpleNamespace

# python -m pytest tests/test_main.py

@pytest.fixture
def no_league():
    return SimpleNamespace(leagueTable = None)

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

@patch("builtins.input",side_effect = ["342","sui","-1","3"])
def test_ask_number(mockinput,capsys):
    test_values = main.ask_number("Prompt",1,5)
    output = capsys.readouterr().out
    assert output.count("Enter a number from 1 to 5.") == 3
    assert test_values == 3

@patch("src.main.league_table.get_team_by_position")
@patch("builtins.input",side_effect = ["1","b"])
def test_team_menu_error(mock_input,mock_get_team,fake_response,fake_matches,capsys):
    mock_get_team.return_value = None
    fake_league = League.from_api(fake_response)
    fake_fixtures = Matches.from_api(fake_matches)
    main.team_menu(fake_league,fake_fixtures,False)
    assert "No team at that position" in capsys.readouterr().out

@patch("src.main.league_table.get_team_by_position")
@patch("builtins.input",side_effect = ["1","b"])
@patch("src.main.display")
@patch("src.main.fixtures")
def test_team_menu_old_season(mock_fixtures,mock_display,mock_input,mock_get_team,fake_response,fake_matches):
    mock_get_team.return_value = expected_team
    mock_fixtures.by_team.return_value = Matches.from_api(fake_matches).seasonFixtures
    fake_league = League.from_api(fake_response)
    fake_fixtures = Matches.from_api(fake_matches)
    main.team_menu(fake_league,fake_fixtures,False)
    team_matches = mock_fixtures.by_team.return_value
    assert mock_display.show_team.call_count == 1
    mock_display.show_matches.assert_called_once_with("All fixtures", team_matches)

@patch("src.main.league_table.get_team_by_position")
def test_team_menu_fail_bad_API_data(mock_get_team,no_league):
    main.team_menu(no_league,Mock(),Mock())
    mock_get_team.assert_not_called()

@patch("builtins.input",side_effect = ["1","y"])
@patch("src.main.fixtures")
@patch("src.main.display")
@patch("src.main.league_table.get_team_by_position")
def test_team_menu_current_season(mock_get_team,mock_display,mock_fixtures,mock_input,fake_response,fake_matches):
    mock_get_team.return_value = expected_team
    mock_fixtures.by_team.return_value = Matches.from_api(fake_matches).seasonFixtures
    fake_league = League.from_api(fake_response)
    fake_fixtures = Matches.from_api(fake_matches)
    team_matches = mock_fixtures.by_team.return_value
    mock_fixtures.last_played.return_value = team_matches[-1:]
    most_recent = mock_fixtures.last_played.return_value
    main.team_menu(fake_league,fake_fixtures,True)
    assert mock_display.show_team.call_count == 1
    assert mock_display.show_matches.call_args_list == [
        call("Last 5 matches", most_recent),
        call("All fixtures", team_matches)
    ]
    mock_fixtures.by_team.assert_called_once_with(fake_fixtures,expected_team.id)
    mock_fixtures.last_played.assert_called_once_with(team_matches)

@patch("builtins.input",side_effect = ["1","n"])
@patch("src.main.fixtures")
@patch("src.main.display")
@patch("src.main.league_table.get_team_by_position")
def test_team_menu_current_season_recent(mock_get_league,mock_display,mock_fixtures,mock_input,fake_response,fake_matches):
    mock_get_league.return_value = expected_team
    mock_fixtures.by_team.return_value = Matches.from_api(fake_matches).seasonFixtures
    fake_league = League.from_api(fake_response)
    fake_fixtures = Matches.from_api(fake_matches)
    team_matches = mock_fixtures.by_team.return_value
    mock_fixtures.last_played.return_value = team_matches[-1:]
    most_recent = mock_fixtures.last_played.return_value
    main.team_menu(fake_league,fake_fixtures,True)
    assert mock_display.show_team.call_count == 1
    mock_display.show_matches.assert_called_once_with("Last 5 matches", most_recent)
    mock_fixtures.last_played.assert_called_once_with(team_matches)

@patch("src.main.fixtures.get_fixtures")
@patch("src.main.league_table.get_league")
def test_league_menu_HTTPError_current(mock_get_league,mock_get_fixtures,capsys):
    mock_get_league.side_effect = requests.exceptions.HTTPError(response = Mock(status_code = 403))
    main.league_menu(Mock(),"BL")
    assert "HTTP 403" in capsys.readouterr().out
    assert mock_get_fixtures.call_count == 0

@patch("src.main.display.show_matches")
@patch("src.main.league_table.get_league")
@patch("src.main.fixtures")
@patch("src.main.ask_number")
@patch("builtins.input",side_effect = ["w","b"])
def test_league_menu_get_weeks_fail(mock_input,mock_number,mock_fixture,mock_get_league,mock_display,capsys,fake_matches,fake_response):
    mock_fixture.last_matchweek.return_value = 0
    mock_fixture.get_fixtures.return_value = Matches.from_api(fake_matches)
    mock_get_league.return_value = League.from_api(fake_response)
    main.league_menu(Mock(),"BL")
    assert "Couldn't get Match Data" in capsys.readouterr().out
    assert mock_display.call_count == 1
    assert mock_number.call_count == 0

@patch("src.main.display.show_matches")
@patch("src.main.league_table.get_league")
@patch("src.main.fixtures")
@patch("src.main.ask_number")
@patch("builtins.input",side_effect = ["w","b"])
def test_league_menu_get_weeks(mock_input,mock_number,mock_fixture,mock_get_league,mock_display,capsys,fake_matches,fake_response):
    mock_fixture.last_matchweek.return_value = 4
    mock_number.return_value = 1
    mock_fixture.get_fixtures.return_value = Matches.from_api(fake_matches)
    mock_get_league.return_value = League.from_api(fake_response)
    main.league_menu(Mock(),"BL")
    assert mock_display.call_count == 2

@patch("src.main.league_table.get_league")
@patch("src.main.fixtures")
@patch("src.main.team_menu")
@patch("builtins.input",side_effect = ["t","b"])
def test_league_menu_get_team(mock_input,mock_team_menu,mock_get_league,mock_fixture,fake_matches,fake_response):
    mock_fixture.get_fixtures.return_value = Matches.from_api(fake_matches)
    mock_get_league.return_value = League.from_api(fake_response)
    main.league_menu(Mock(),"BL")
    mock_team_menu.assert_called_once()

@patch("src.main.fixtures.get_fixtures")
@patch("src.main.league_table.get_league")
@patch("builtins.input",side_effect = ["s","2024","b"])
def test_league_menu_HTTPError_past_season(mock_input,mock_get_league,mock_get_fixtures,capsys,fake_response):
    mock_get_league.side_effect = [League.from_api(fake_response),requests.exceptions.HTTPError(response = Mock(status_code = 403)),League.from_api(fake_response)]
    main.league_menu(Mock(),"BL")
    assert "HTTP 403" in capsys.readouterr().out
    assert mock_get_fixtures.call_count == 2
    assert mock_get_league.call_count == 3

@patch("src.main.league_table")
@patch("src.main.fixtures")
@patch("src.main.ask_number")
@patch("builtins.input",side_effect = ["s","b"])
def test_league_menu_get_past_season(mock_input,mock_number,mock_fixture,mock_league,fake_matches,fake_response):
    mock_number.return_value = 2025
    mock_fixture.get_fixtures.return_value = Matches.from_api(fake_matches)
    mock_league.get_league.return_value = League.from_api(fake_response)
    mock_client = Mock()
    main.league_menu(mock_client,"BL")
    mock_league.get_league.assert_called_with(mock_client,"BL",2025)

@patch("src.main.league_table")
@patch("src.main.fixtures")
@patch("src.main.ask_number")
@patch("builtins.input",side_effect = ["s","b"])
def test_league_menu_get_current_season(mock_input,mock_number,mock_fixture,mock_league,fake_matches,fake_response):
    mock_number.return_value = 2026
    mock_fixture.get_fixtures.return_value = Matches.from_api(fake_matches)
    mock_league.get_league.return_value = League.from_api(fake_response)
    mock_client = Mock()
    main.league_menu(mock_client,"BL")
    mock_league.get_league.assert_called_with(mock_client,"BL",None)

@patch("builtins.input",side_effect = ["1","q"])
@patch("src.main.league_menu")
def test_main_menu_runtime_error(mock_get_league,mock_input,capsys):
    error = RuntimeError("Error")
    mock_get_league.side_effect = error
    main.main()
    assert "Error" in capsys.readouterr().out

@patch("builtins.input",side_effect = ["6","q"])
@patch("src.main.league_menu")
def test_main_menu_invalid_input(mock_get_league,mock_input,fake_response,capsys):
    mock_get_league.return_value = League.from_api(fake_response)
    main.main()
    assert "Invalid choice." in capsys.readouterr().out
    assert mock_get_league.call_count == 0

@patch("builtins.input",side_effect = ["3","q"])
@patch("src.main.league_menu")
def test_main_menu_valid_input(mock_get_league,mock_input,fake_response,capsys):
    mock_get_league.return_value = League.from_api(fake_response)
    main.main()
    assert mock_get_league.call_count == 1