import requests
import logging
from dotenv import load_dotenv
from os import getenv
from time import sleep

load_dotenv()
logger = logging.getLogger(__name__)

class footballClient:
    API_KEY = getenv("API_KEY")
    BASE_URL = "https://api.football-data.org/v4"
    RETRIES = 3

    def __init__(self):
        if not self.API_KEY:
            raise RuntimeError("API_KEY is not set. Add it to your .env file")
        self.session = requests.Session()
        self.session.headers.update({"X-Auth-Token" : self.API_KEY})

    def _getData(self,endpoint,params=None):

        for attempt in range (1,self.RETRIES + 1):
            try:
                if params:
                    params = {k: v for k, v in params.items() if v is not None}
                data = self.session.get(f"{self.BASE_URL}{endpoint}",params=params,timeout=10)
                data.raise_for_status()
                return data.json()
            except requests.exceptions.ConnectionError:
                logger.warning("Connection error on %s (attempt %d)",endpoint,attempt)
            except requests.exceptions.Timeout:
                logger.warning("Timeout on %s (attempt %d)",endpoint,attempt)
            except requests.exceptions.HTTPError as e:
                status = e.response.status_code
                if status != 429 and status <500:
                    raise
                logger.warning("HTTP %d on %s (attempt %d)",status,endpoint,attempt)
            if attempt < (self.RETRIES + 1):
                sleep(2**(attempt-1))
        raise RuntimeError("Something Went Wrong")

    def getStandings(self,league,season=None):
        data = self._getData(f"/competitions/{league}/standings",params={"season":season})
        return data

    def getFixtures(self,league,season=None):
        data = self._getData(f"/competitions/{league}/matches",params={"season":season})
        return data

    def getTeamMatches(self,team_id,league):
        data = self._getData(f"/teams/{team_id}/matches",params={"competition":league})
        return data