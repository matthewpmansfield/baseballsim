# player.py
from dataclasses import dataclass, field


@dataclass
class Player:
    """A baseball player with attributes and game stats."""
    name: str
    position: str
    # Skill attributes (0.0 - 1.0, 0.5 = average)
    contact: float = 0.5
    power: float = 0.5
    speed: float = 0.5
    # Runtime game stats (reset each game)
    ab: int = field(default=0, repr=False)
    h: int = field(default=0, repr=False)
    doubles: int = field(default=0, repr=False)
    triples: int = field(default=0, repr=False)
    hr: int = field(default=0, repr=False)
    r: int = field(default=0, repr=False)
    rbi: int = field(default=0, repr=False)

    def display_label(self, order: int) -> str:
        """Generate display string like '1. CF  Mason Grant'"""
        return f"{order}. {self.position:<3} {self.name}"

    def reset_stats(self):
        """Reset game stats for a new game."""
        self.ab = self.h = self.doubles = self.triples = 0
        self.hr = self.r = self.rbi = 0

