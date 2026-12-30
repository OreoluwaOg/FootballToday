from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class Team:
    name: str
    id: int
    position: int
    gamesPlayed: int
    wins: int
    draws: int
    losses: int
    points: int
    goalsScored: int
    goalsConceded: int
    goalDifference: int
    @classmethod
    def from_api(cls,row):
        return cls(
            name=row["team"]["name"],
            id=row["team"]["id"],
            position=row["position"],
            gamesPlayed=row["playedGames"],
            wins=row["won"],
            draws=row["draw"],
            losses=row["lost"],
            points=row["points"],
            goalsScored=row["goalsFor"],
            goalsConceded=row["goalsAgainst"],
            goalDifference=row["goalDifference"]
        )

@dataclass
class League:
    leagueName: str
    leagueCode: str
    season: str
    leagueTable: list[Team]
    currentMatchday: int
    @classmethod
    def from_api(cls,data):
        return cls(
            leagueName = data["competition"]["name"],
            leagueCode = data["competition"]["code"],
            season = data["filters"]["season"],
            currentMatchday = data["season"]["currentMatchday"],
            leagueTable = [Team.from_api(team) 
                           for standing in data["standings"][:1]
                           for team in standing["table"]]
        )

@dataclass
class Match:
    id: int
    homeTeam: str
    awayTeam: str
    homeTeamId : int
    awayTeamId : int
    homeScore: int | None
    awayScore: int | None
    matchDay: int
    matchDate: datetime
    status: str
    winner: str | None
    @classmethod
    def from_api(cls, match):
        return cls(
            id=match["id"],
            status=match["status"],
            matchDay=match["matchday"],
            homeTeam=match["homeTeam"]["name"],
            awayTeam=match["awayTeam"]["name"],
            homeTeamId=match["homeTeam"]["id"],
            awayTeamId=match["awayTeam"]["id"],
            homeScore=match["score"]["fullTime"]["home"],
            awayScore=match["score"]["fullTime"]["away"],
            matchDate=datetime.fromisoformat(match["utcDate"]),
            winner=match["score"]["winner"]
        )

@dataclass
class Matches:
    seasonFixtures : list[Match]
    
    @classmethod
    def from_api(cls,data):
        return cls(
            seasonFixtures = [Match.from_api(mat) for mat in data["matches"]]
        )