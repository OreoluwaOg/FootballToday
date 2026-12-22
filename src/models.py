from dataclasses import dataclass, field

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
class League_Table:
    leagueName: str
    season: str
    teams: list = field(default_factory=list)
    @classmethod
    def from_api(cls,data):
        return cls(
            leagueName = data["competition"]["name"],
            season = data["filters"]["season"],
            teams = [Team.from_api(team) for team in data["standings"][0]["table"]]
        )