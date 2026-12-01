from models.zone import Zone
from models.connection import Connection

class Map:
    def __init__(self, drone_count: int):
        if drone_count <= 0:
            raise ValueError("Drone count must be positive")

        self.drone_count = drone_count
        self.zones: dict[str, Zone] = {}
        self.connections: dict[frozenset[str], Connection] = {}
        self.adjacency: dict[str, list[Connection]] = {}
        self.start_zone: str | None = None
        self.end_zone : str | None = None


    def add_zone(self, zone: Zone) -> None:
        if zone.name in self.zones:
            raise ValueError(f"Zone '{zone.name}' already exists")
        
        self.zones[zone.name] = zone
        self.adjacency[zone.name] = []


    def add_connection(self, connection: Connection) -> None:
        if connection.zone1 not in self.zones:
            raise ValueError(f"Unknown zone: {connection.zone1}")

        if connection.zone2 not in self.zones:
            raise ValueError(f"Unknown zone: {connection.zone2}")

        key = frozenset({connection.zone1, connection.zone2})
        if key in self.connections:
            raise ValueError("Connection already exists")

        self.connections[key] = connection
        self.adjacency[connection.zone1].append(connection)
        self.adjacency[connection.zone2].append(connection)


    def set_start(self, zone_name: str) -> None:
        if zone_name not in self.zones:
            raise ValueError(f"Unknown start zone: {zone_name}")
        if self.start_zone is not None:
            raise ValueError("Start zone already defined")
        self.start_zone = zone_name


    def set_end(self, zone_name: str) -> None:
        if zone_name not in self.zones:
            raise ValueError(f"Unknown end zone: {zone_name}")
        if self.end_zone is not None:
            raise ValueError("End zone already defined")
        self.end_zone = zone_name


    def get_connections(self, zone_name: str) -> list[Connection]:
        if zone_name not in self.zones:
            raise ValueError(f"Unknown zone: {zone_name}")
        return self.adjacency[zone_name]