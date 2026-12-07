from typing import Iterable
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
            with open(path, 'r', encoding="UTF-8") as file:
                lines = file.readlines()
        except OSError as error:
            raise ParseError(f"Cannot read '{path}: {error.strerror}")
        except UnicodeDecodeError:
            raise ParseError(f"'{path}' is not a valid text file.")
        return self.parse_lines(lines)

    def parse_lines(self, lines: Iterable[str]) -> Map:
        self._map = None
        for line_number, raw_line in enumerate(lines, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                self._parse_line(line)
            except ValueError as error:
                raise ParseError(str(error), line_number)
            except ParseError as error:
                if error.line_number is None:
                    raise ParseError(error.message, line_number)
                raise
        return self._finish()

    def _parse_line(self, line: str) -> None:
        key, seperator, content = line.partition(":")
        key = key.strip()
        content = content.strip()
        if not seperator:
            raise ParseError(f"expected '<keyword>: ...', got {line}")
        if self._map is None:
            if key != "nb_drones":
                raise ParseError(
                    "the first line must be 'nb_drones: <number>'"
                )
            drone_count = self._parse_positive_int(content, "nb_drones")
            self._map = Map(drone_count)
            return
        if key == "nb_drones":
            raise ParseError("'nb_drones' can only be defined once")
        elif key in ("start_hub", "end_hub", "hub"):
            self._parse_zone(key, content)
        elif key == "connection":
            self._parse_connection(content)
        else:
            raise ParseError(f"Unknown keyword '{key}'")

    def finish(self) -> Map:
        if self._map is None:
            raise ParseError("file is empty: 'nb_drones' is missing")
        if self._map.start_zone is None:
            raise ParseError("missing 'start_hub' zone")
        if self._map.end_zone is None:
            raise ParseError("missing 'end_hub' zone")
        return self._map

    def _parse_zone(self, key: str, content: str) -> None:
        assert self._map is not None
        head, metadata = self._split_metadata(content, ZONE_KEYS)
        parts = head.split()
        if len(parts) != 3:
            raise ParseError(
                f"'{key}' needs exactly '<name>, <x>, <y>', got '{head}'"
            )
        name, x_text, y_text = parts
        if "-" in name:
            raise ParseError(f"zone name '{name}' must not contain dashes")
        x = self._parse_int(x_text, "x_coordinate")
        y = self._parse_int(y_text, "y_coordinate")
        zone_type = ZoneType.NORMAL
        if "zone" in metadata:
            try:
                zone_type = ZoneType(metadata["zone"])
            except ValueError:
                valid = ",".join(t.value for t in ZoneType)
                raise ParseError(
                    f"invalid zone type '{metadata['zone']}' "
                    f"(must be one of: {valid})"
                )
        is_hub = key in ("start_hub", "end_hub")
        if is_hub:
            max_drones = self._map.drone_count
        elif "max_drones" in metadata:
            max_drones = self._parse_positive_int(
                metadata["max_drones"], "max_drones"
            )
        else:
            max_drones = 1
        self._map.add_zone(
            Zone(name, x, y, zone_type, metadata.get("color"), max_drones)
        )
        if key == "start_hub":
            self._map.set_start(name)
        elif key == "end_hub":
            self._map.set_end(name)

    def _parse_connection(self, content: str) -> None:
        assert self._map is not None
        head, metadata = self._split_metadata(content, CONNECTION_KEYS)
        names = head.split("-")
        if len(names) != 2 or not names[0] or not names[1] or " " in head:
            raise ParseError(
                f"connection must look like '<zone1>-<zone2>', got '{head}'"
            )
        zone1, zone2 = names
        if zone1 == zone2:
            raise ParseError(f"zone '{zone1}' cannot connect to itself")
        capacity = 1
        if "max_link_capacity" in metadata:
            capacity = self._parse_positive_int(
                metadata["max_link_capacity"], "max_link_capacity"
            )
        self._map.add_connection(Connection(zone1, zone2, capacity))

    def _split_metadata(
        self, content: str, allowed_keys: set[str]
    ) -> tuple[str, dict[str, str]]:
        if "[" not in content and "]" not in content:
            return content, {}
        start = content.find("[")
        if start == -1 or not content.endswith("]"):
            raise ParseError(
                "metadata must be written as '[key=value ...]' "
                "at the end of the line"
            )
        head = content[:start].strip()
        inner = content[start + 1: -1]
        if "[" in inner or "]" in inner:
            raise ParseError("unexpected '[' or ']' inside metadata")
        metadata: dict[str, str] = {}
        for token in inner.split():
            name, equals, value = token.partition("=")
            if not equals or not name or not value:
                raise ParseError(
                    f"invalid matadata '{token}' (expected key=value)"
                )
            if name not in allowed_keys:
                allowed = ",".join(sorted(allowed_keys))
                raise ParseError(
                    f"uknown metadata key '{name}' (allowed: {allowed})"
                )
            if name in metadata:
                raise ParseError(f"metadata key '{name}' given twice")
            metadata[name] = value
        return head, metadata

    @staticmethod
    def _parse_int(text: str, what: str) -> int:
        try:
            return int(text)
        except ValueError:
            raise ParseError(f"{what} must be an integer, got '{text}'")

    def _parse_positive_int(self, text: str, what: str) -> int:
        value = self._parse_int(text, what)
        if value <= 0:
            raise ParseError(f"{what} must be positive integer, got {value}")
        return value
