from typing import Any
from errors import MapParsingError, FlyInError


class Parser:
    """Parses the map file and validates its content. It checks for correct
    formatting, valid values, and consistency of the defined zones and
    connections. It raises detailed errors with line numbers for any issues
    found during parsing."""

    def __init__(self, filename: str):
        self.filename = filename
        self.zone_lines: dict[str, int] = {}
        self.parsed_data: dict[str, Any] = {"zones": [], "connections": []}

    def _parsing_map(self) -> dict[str, list[tuple[int, str]]]:
        """Reads the map file and organizes its content into a structured
        format, while performing initial validation of the syntax and
        structure."""
        with open(self.filename, "r") as file:
            known_keys = ["nb_drones", "start_hub",
                          "hub", "end_hub", "connection"]
            data: dict[str, list[tuple[int, str]]] = {}
            first_line = False
            for i, line in enumerate(file, 1):
                line = line.strip()
                if line.startswith("#") or not line:
                    continue
                if "#" in line:
                    line = line.split("#", 1)[0].strip()
                if ":" not in line or len(line.split(":")) != 2:
                    raise MapParsingError(i, f"Invalid line: {line}")
                key, value = line.split(":", 1)
                if not first_line:
                    if key.strip() != "nb_drones":
                        raise MapParsingError(
                            i, "First line must specify nb_drones")
                    first_line = True
                if key.strip() not in known_keys:
                    raise MapParsingError(
                        i, f"Unknown prefix '{key.strip()}'. Allowed"
                        f" prefixes are: {', '.join(known_keys)}")

                if key.strip() in ["hub", "connection"]:
                    if key.strip() not in data:
                        data[key.strip()] = []
                    data[key.strip()].append((i, value.strip()))
                else:
                    if key.strip() in data:
                        raise MapParsingError(
                            i, f"Duplicate definition for {key.strip()}")
                    data[key.strip()] = [(i, value.strip())]
        return data

    def _parsing_zones(self, data: dict[str, list[tuple[int, str]]]
                       ) -> dict[str, Any]:
        """Parses the zone definitions from the structured data, validating
        each zone's attributes, checking for duplicates, and ensuring
        consistency with the overall map structure."""
        try:
            if int(data['nb_drones'][0][1]) <= 0:
                raise MapParsingError(
                    data['nb_drones'][0][0], "nb_drones must be a positive"
                    " integer")
        except ValueError:
            raise MapParsingError(
                data['nb_drones'][0][0], "Invalid value for nb_drones")
        self.parsed_data['nb_drones'] = int(data['nb_drones'][0][1])

        if "start_hub" not in data:
            raise FlyInError("Parse Error: Missing start_hub definition")
        if "end_hub" not in data:
            raise FlyInError("Parse Error: Missing end_hub definition")

        # parsing zones and validating their data
        for key in ['start_hub', 'hub', 'end_hub']:
            for i, value in data.get(key, []):
                if "[" in value:
                    metadata_ = value[value.index("["):].strip()
                    value = value[:value.index("[")].strip()
                    if not metadata_.endswith("]"):
                        raise MapParsingError(
                            i, f"Invalid metadata format for {key} {value}")
                else:
                    metadata_ = ""
                parts = value.split()
                if len(parts) != 3:
                    raise MapParsingError(
                        i, f"Invalid format for {key} {value}. Expected "
                        f"format: <name> <x> <y>")

                # checking for zone name duplicates
                if (parts[0] in [zone["name"] for zone in
                                 self.parsed_data["zones"]]):
                    raise MapParsingError(
                        i, f"Duplicate zone name \"{parts[0]}\" for {key} "
                        f"{value}")
                if "-" in parts[0]:
                    raise MapParsingError(
                        i, f"Invalid zone name \"{parts[0]}\" for {key} "
                        f"{value}")

                # checking for valid coordinates
                try:
                    if int(parts[1]) > 30 or int(parts[1]) < -30:
                        raise MapParsingError(
                            i, f"Coordinates cannot exceed the range "
                            f"[-30, 30] for "
                            f"{key} {value}")
                    if int(parts[2]) > 30 or int(parts[2]) < -30:
                        raise MapParsingError(
                            i, f"Coordinates cannot exceed the range "
                            f"[-30, 30] for "
                            f"{key} {value}")
                except ValueError:
                    raise MapParsingError(
                        i, f"Invalid coordinates for {key} {value}")
                for zone in self.parsed_data["zones"]:
                    if (zone["x"] == int(parts[1]) and zone["y"] ==
                            int(parts[2])):
                        raise MapParsingError(
                            i, f"Duplicate coordinates for {key} {value}")

                # checking for metadata
                metadata = {}
                if metadata_:
                    metadata = self.__parse_zone_metadata(
                        metadata_, i, key, value)

                if "max_drones" not in metadata and key in {
                        "start_hub", "end_hub"}:
                    metadata["max_drones"] = self.parsed_data['nb_drones']

                self.parsed_data["zones"].append(
                    {"kind": key, "name": parts[0], "x": int(parts[1]),
                     "y": int(parts[2]), **metadata})
                self.zone_lines[parts[0]] = i

        return self.parsed_data

    def _parsing_connections(self, data: dict[str, list[tuple[int, str]]]
                             ) -> dict[str, int | list[dict[str, Any]]]:
        """Parses the connection definitions from the structured data,
        validating each connection's attributes, checking for duplicates,
        and ensuring consistency with the defined zones and overall map
        structure."""
        # parsing connections and validating their data
        zone_names = [zone["name"] for zone in self.parsed_data["zones"]]
        for i, value in data.get('connection', []):
            if "[" in value:
                metadata_ = value[value.index("["):].strip()
                value = value[:value.index("[")].strip()
                if not metadata_.endswith("]"):
                    raise MapParsingError(
                        i, f"Invalid metadata format for connection {value}")
            else:
                metadata_ = ""

            parts = value.split()
            if len(parts) != 1:
                raise MapParsingError(
                    i, f"Invalid format for connection {value}. Expected "
                    f"format: <zone1>-<zone2>")
            if len(parts[0].split("-")) != 2:
                raise MapParsingError(
                    i, f"Invalid format for connection {value}. Expected "
                    f"format: <zone1>-<zone2>")
            zone1, zone2 = parts[0].split("-")

            # checking for valid zone names and if they are defined prior
            if zone1 not in zone_names or zone2 not in zone_names:
                raise MapParsingError(
                    i, f"Invalid zone name for connection {value}")
            else:
                line_zone1 = self.zone_lines[zone1]
                line_zone2 = self.zone_lines[zone2]
                if line_zone1 > i or line_zone2 > i:
                    raise MapParsingError(
                        i, f"Connection {value} references undefined zone(s)")
            for connection in self.parsed_data["connections"]:
                if {zone1, zone2} == {connection["from_"], connection["to"]}:
                    raise MapParsingError(
                        i, f"Duplicate connection between {zone1} and {zone2}")

            # checking for metadata
            metadata = {}
            if metadata_:
                metadata_ = metadata_[1:-1]
                if len(metadata_.split('=')) != 2:
                    raise MapParsingError(
                        i, f"Invalid metadata format for connection {value}")
                c_key, c_value = metadata_.split('=')
                if c_key != "max_link_capacity":
                    raise MapParsingError(
                        i, f"Unknown metadata tag \"{c_key}\" for "
                        f"connection {zone1}-{zone2}")
                if not c_value:
                    raise MapParsingError(
                        i, f"Missing value for metadata tag \"{c_key}\" "
                        f"in connection {zone1}-{zone2}")
                try:
                    if int(c_value) <= 0:
                        raise MapParsingError(
                            i, f"max_link_capacity must be a positive integer "
                            f"for connection {zone1}-{zone2}")
                except ValueError:
                    raise MapParsingError(
                        i, f"Invalid max_link_capacity value \"{c_value}\" "
                        f"for connection {zone1}-{zone2}")
                metadata[c_key] = c_value

            self.parsed_data["connections"].append(
                {"from_": zone1, "to": zone2, **metadata})

        return self.parsed_data

    def __parse_zone_metadata(
            self, metadata_str: str, line_num: int, zone_kind: str,
            zone_details: str) -> dict[str, Any]:
        """Parses the metadata string for a zone, validating its format and
        values, and returns a dictionary of metadata attributes."""
        metadata = {}
        metadata_str = metadata_str[1:-1]

        if len(metadata_str.split()) > 3 or len(metadata_str.split()) < 1:
            raise MapParsingError(
                line_num, f"Invalid metadata format for {zone_kind} "
                f"{zone_details}")

        for part in metadata_str.split():
            if len(part.split('=')) != 2:
                raise MapParsingError(
                    line_num, f"Invalid metadata format for {zone_kind} "
                    f"{zone_details}")
            m_key, m_value = part.split('=')
            if m_key not in ['color', 'max_drones', 'zone']:
                raise MapParsingError(
                    line_num, f"Unknown metadata tag \"{m_key}\" "
                    f"for {zone_kind} {zone_details}")
            if m_key == "zone" and m_value not in ["normal", "blocked",
                                                   "restricted", "priority"]:
                raise MapParsingError(
                    line_num, f"Invalid zone type \"{m_value}\" for "
                    f"{zone_kind} {zone_details}")
            if m_key == "max_drones":
                try:
                    if int(m_value) <= 0:
                        raise MapParsingError(
                            line_num, f"max_drones must be a positive integer "
                            f"for {zone_kind} {zone_details}")
                except ValueError:
                    raise MapParsingError(
                        line_num, f"Invalid max_drones value \"{m_value}\" "
                        f"for {zone_kind} {zone_details}")
                if (zone_kind in {"start_hub", "end_hub"
                                  } and int(m_value) < self.parsed_data[
                                      'nb_drones']):
                    raise MapParsingError(
                        line_num, f"max_drones value \"{m_value}\" for "
                        f"{zone_kind} {zone_details} must be >= nb_drones")
            if m_key == "color" and not all(char.isalpha()
                                            for char in m_value):
                raise MapParsingError(
                    line_num, f"Invalid color value \"{m_value}\" for "
                    f"{zone_kind} {zone_details}")
            if m_key in metadata:
                raise MapParsingError(
                    line_num, f"Duplicate metadata tag \"{m_key}\" for "
                    f"{zone_kind} {zone_details}")
            if not m_value:
                raise MapParsingError(
                    line_num, f"Invalid metadata for {zone_kind} "
                    f"{zone_details}")
            metadata[m_key] = m_value

        return metadata

    def parsing_all(self) -> dict[str, Any]:
        """Performs the full parsing process, including reading the map file,
        parsing zones and connections, and validating all aspects of the map
        definition. It returns the fully parsed and validated data structure
        representing the map."""
        map_parsed = self._parsing_map()
        self._parsing_zones(map_parsed)
        self._parsing_connections(map_parsed)

        return self.parsed_data
