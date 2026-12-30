import requests
import logging
from dotenv import load_dotenv
from os import getenv
from time import sleep
from src import cache
import time

load_dotenv()
logger = logging.getLogger(__name__)

class footballClient:
    API_KEY = getenv("API_KEY")
    BASE_URL = "https://api.football-data.org/v4"
    RETRIES = 3
    TTL = 60*60*1.5

    def __init__(self):
        if not self.API_KEY:
            raise RuntimeError("API_KEY is not set. Add it to your .env file")
        self.session = requests.Session()
        self.session.headers.update({"X-Auth-Token" : self.API_KEY})

    def _get_cache(self,filename,ttl):
        path =  cache.cache_dir() / f"{filename}.json"
        if not path.exists():
            return None
        if ttl is not None and ttl <= time.time() - path.stat().st_mtime:
            return None
        return cache.load_data(filename)

    def _getData(self,endpoint,filename,ttl,params=None):
        cached_data = self._get_cache(filename,ttl)
        if cached_data is not None:
            return cached_data
        for attempt in range (1,self.RETRIES + 1):
            try:
                if params:
                    params = {k: v for k, v in params.items() if v is not None}
                data = self.session.get(f"{self.BASE_URL}{endpoint}",params=params,timeout=10)
                data.raise_for_status()
                cache.save_data(filename,data.json())
                return data.json()
            except requests.exceptions.ConnectionError:
                logger.warning("Connection error on %s (attempt %d)",endpoint,attempt)
                timer = 2
            except requests.exceptions.Timeout:
                logger.warning("Timeout on %s (attempt %d)",endpoint,attempt)
                timer = 2
            except requests.exceptions.HTTPError as e:
                status = e.response.status_code
                if status != 429 and status <500:
                    raise
                logger.warning("HTTP %d on %s (attempt %d)",status,endpoint,attempt)
                timer = 5
            if attempt < self.RETRIES:
                sleep(timer**(attempt-1))
        raise RuntimeError("Something Went Wrong")

    def getStandings(self,league,season=None):
        if season is None:
            filename = f"standings_{league}_current"
        else:
            filename = f"standings_{league}_{season}"
        ttl = self.TTL if season is None else None
        data = self._getData(f"/competitions/{league}/standings",filename,ttl,params={"season":season})
        return data

    def getMatches(self,league,season=None):
        if season is None:
            filename = f"matches_{league}_current"
        else:
            filename = f"matches_{league}_{season}" 
        ttl = self.TTL if season is None else None
        data = self._getData(f"/competitions/{league}/matches",filename,ttl,params={"season":season})
        return data