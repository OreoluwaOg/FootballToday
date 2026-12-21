from dataclasses import dataclass, field

@dataclass
class League_Table:
    leagueName: str
    season: str
    table: list = field(default_factory=[])
    teamName : str
    teams: list = field(default_factory=[])
    teamStats: dict = field(default_factory={})
    id : int
    position: int
    gamesPlayed: int
    goalsFor: int
    goalsAgainst: int
    goalDifference: int
    points: int
    wins: int
    losses: int
    draws: int

    @classmethod
    def from_api(cls,data):
        return cls(
            leagueName = data["competition"]["name"],
            season = data["filters"]["season"],
            teams = {}
        )