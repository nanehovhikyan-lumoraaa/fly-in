from models.connection import Connection
from models.map import Map
from models.zone import Zone, ZoneType


ZONE_KEYS = {"zone", "color", "max_drones"}
CONNECTION_KEYS = {"max_link_capacity"}


class ParseError(Exception):
    def __init__(self, message: str, line_number: int | None = None) -> None:
        self.message = message
        self.line_number = line_number
        if line_number is None:
            super.__init__(message)
        else:
            super.__init__(f"line {line_number}: {message}")


class MapParser:
    def __init__(self) -> None:
        self._map: Map | None = None

    def parse_file(self, path: str) -> Map:
        try:
            with open(path, 'r', encoding = "UTF-8") as file:
                lines = file.readlines()
        except OSError as error:
            raise ParseError(f"Cannot read '{path}: {error.strerror}")
        except UnicodeDecodeError:
            raise ParseError(f"'{path}' is not a valid text file.")
        return self.parse_lines(lines)

    def parse_lines(self, lines) -> Map:
        