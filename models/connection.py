from dataclasses import dataclass

@dataclass
class Connection:
    zone1: str
    zone2: str
    max_link_capacity: int = 1

    def __post_init__(self) -> None:
        if self.max_link_capacity <= 0:
            raise ValueError("Connection capacity must be positive")

    @property
    def name(self) -> str:
        return f"{self.zone1}-{self.zone2}"

    def connects(self, zone_name: str) -> bool:
        return zone_name == self.zone1 or zone_name == self.zone2

    def get_other_zone(self, zone_name: str) -> str:
        if zone_name == self.zone1:
            return self.zone2

        if zone_name == self.zone2:
            return self.zone1

        raise ValueError(f"{zone_name} is not part of this connection")