import pytest
from unittest.mock import patch,Mock
from src.client import footballClient
import requests

# python -m pytest tests/test_client.py

@pytest.fixture(autouse=True)
def test_key(monkeypatch):
    monkeypatch.setenv("API_KEY","test_key")

fake_response = {"table": [
                {
                    "position": 1,
                    "team": {
                        "id": 65,
                        "name": "Manchester City FC",
                        "shortName": "Man City",
                        "tla": "MCI",
                        "crest": "https://crests.football-data.org/65.png"
                    },
                    "playedGames": 37,
                    "form": "D,W,W,W,W",
                    "won": 28,
                    "draw": 6,
                    "lost": 3,
                    "points": 90,
                    "goalsFor": 96,
                    "goalsAgainst": 24,
                    "goalDifference": 72
                }]}

class Test_Client:
    def setup_method(self,method):
        self.client = footballClient()

    METHODS = [lambda x: x.getStandings("BL"),
               lambda x: x.getFixtures("BL"),
               lambda x: x.getTeamMatches(86)]
    ENDPOINTS = ["competitions/BL/standings","competitions/BL/matches","teams/86/matches"]

    @pytest.mark.parametrize("methods,endpoints",zip(METHODS,ENDPOINTS))
    @patch("src.client.requests.Session.get")
    def test_endpoints(self,mock_get,methods,endpoints):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = fake_response
        mock_get.return_value = mock_response
        data = methods(self.client)
        mock_get.assert_called_once_with(f"https://api.football-data.org/v4/{endpoints}"
                                         ,params = None,timeout = 10)
        assert data == fake_response

    @patch("src.client.requests.Session.get")
    @patch("src.client.sleep")
    def test_rate_limit_hit(self,mock_sleep,mock_get,caplog):
        mock_response = Mock()
        mock_response.status_code = 429
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(response = mock_response)
        mock_sleep.return_value = None
        mock_get.return_value = mock_response
        with pytest.raises(RuntimeError):
            self.client.getStandings("BL")
        assert mock_get.call_count == 3
        assert f"HTTP {429}" in caplog.text

    @pytest.mark.parametrize("errors",[401.404,403])
    @patch("src.client.requests.Session.get")
    def test_4xx_errors(self,mock_get,errors):
        mock_response = Mock()
        mock_response.status_code = errors
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(response = mock_response)
        mock_get.return_value = mock_response
        with pytest.raises(requests.exceptions.HTTPError):
            self.client.getStandings("BL")

    @pytest.mark.parametrize("errors",[requests.exceptions.ConnectionError,requests.exceptions.Timeout])
    @patch("src.client.requests.Session.get")
    @patch("src.client.sleep")
    def test_connection_and_timeout(self,mock_sleep,mock_get,errors):
        mock_get.side_effect = errors
        mock_sleep.return_value  = None
        with pytest.raises(RuntimeError):
            self.client.getStandings("BL")
        assert mock_get.call_count == 3