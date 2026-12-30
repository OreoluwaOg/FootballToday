import pytest
from unittest.mock import patch,Mock
from src import client
import requests
from os import utime
# python -m pytest tests/test_client.py

class Test_Client:
    @pytest.fixture(autouse=True)
    def setup_client(self,monkeypatch):
        #monkeypatch.setattr(client.footballClient,"API_KEY","fake")
        self.client = client.footballClient()

    @pytest.fixture(autouse=True)
    def isolated_cache(self,tmp_path, monkeypatch):
        monkeypatch.setattr(client.cache, "cache_dir", lambda: tmp_path)

    METHODS = [lambda x: x.getStandings("BL"),
               lambda x: x.getMatches("BL"),]
    ENDPOINTS = ["competitions/BL/standings","competitions/BL/matches"]
    @pytest.mark.parametrize("methods,endpoints",zip(METHODS,ENDPOINTS))
    @patch("src.client.requests.Session.get")
    @patch("src.cache.save_data")
    def test_endpoints(self,mock_save,mock_get,methods,endpoints,fake_response):
        mock_save.return_value = None
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = fake_response
        mock_get.return_value = mock_response
        data = methods(self.client)
        mock_get.assert_called_once_with(f"https://api.football-data.org/v4/{endpoints}"
                                         ,params = {},timeout = 10)
        assert data == fake_response

    @patch("src.client.requests.Session.get")
    def test_get_cache(self,mock_get):
        client.cache.save_data("standings_BL_current",["File Was Loaded"])
        x = self.client.getStandings("BL")
        assert x == ["File Was Loaded"]
        assert mock_get.call_count == 0

    @patch("src.client.cache.load_data")
    @patch("src.client.requests.Session.get")
    def test_refresh_cache(self,mock_get,mock_load,tmp_path):
        atime = 90
        mtime = 60
        fake = tmp_path / "standings_BL1_current.json"
        fake.write_text("Empty",encoding="UTF-8")
        utime(fake,times=(atime,mtime))
        mock_get.return_value.json.return_value = {"name":"fahh"}
        self.client.getStandings("BL")
        mock_load.assert_not_called()
        mock_get.assert_called_once()

    @patch("src.client.requests.Session.get")
    @patch("src.client.cache.load_data")
    def test_not_get_cache(self,mock_load,mock_get,fake_response):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = fake_response
        mock_get.return_value = mock_response
        mock_load.return_value = None
        self.client.getStandings("BL")
        assert mock_get.call_count == 1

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
        assert mock_sleep.call_count == 2

    @pytest.mark.parametrize("errors",[401,404,403])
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