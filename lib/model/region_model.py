from dataclasses import dataclass, field
from typing import Dict, List, Optional, Union, Any
import json
from ..util.common_util import cell_id_to_xy


@dataclass
class ResourceBonus:
    """Represents resource bonus for oases."""
    lumber: int = field(default=0, metadata={"json_key": "1"})
    clay: int = field(default=0, metadata={"json_key": "2"})
    iron: int = field(default=0, metadata={"json_key": "3"})
    crop: int = field(default=0, metadata={"json_key": "4"})

    @classmethod
    def from_dict(cls, data: Dict[str, int]) -> 'ResourceBonus':
        return cls(
            lumber=data.get("1", 0),
            clay=data.get("2", 0),
            iron=data.get("3", 0),
            crop=data.get("4", 0)
        )


@dataclass
class Village:
    """Represents a village object."""
    village_id: str
    name: str
    population: str
    type: str
    has_active_treasury: bool

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Village':
        return cls(
            village_id=data.get("villageId", ""),
            name=data.get("name", "Unknown"),
            population=data.get("population", "0"),
            type=data.get("type", "0"),
            has_active_treasury=data.get("hasActiveTreasury", False)
        )


@dataclass
class Oasis:
    """Represents an oasis object."""
    bonus: ResourceBonus
    units: List[Any]
    type: str
    oasis_status: str
    kingdom_id: str
    king_id: str

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Oasis':
        return cls(
            bonus=ResourceBonus.from_dict(data.get("bonus", {})),
            units=data.get("units", []),
            type=data.get("type", "0"),
            oasis_status=data.get("oasisStatus", "0"),
            kingdom_id=data.get("kingdomId", "0"),
            king_id=data.get("kingId", "0")
        )


@dataclass
class MapObject:
    """Represents a map object (can be either village or oasis)."""
    id: str
    landscape: str
    owner: str
    res_type: Optional[str] = None
    player_id: Optional[str] = None
    village: Optional[Village] = None
    oasis: Optional[Oasis] = None

    @property
    def x(self) -> int:
        """Get the x coordinate from the cell ID."""
        return cell_id_to_xy(int(self.id))[0]

    @property
    def y(self) -> int:
        """Get the y coordinate from the cell ID."""
        return cell_id_to_xy(int(self.id))[1]

    @property
    def coordinates(self) -> tuple[int, int]:
        """Get the (x, y) coordinates as a tuple."""
        return cell_id_to_xy(int(self.id))

    @property
    def is_village(self) -> bool:
        """Check if this map object is a village."""
        return self.village is not None

    @property
    def is_oasis(self) -> bool:
        """Check if this map object is an oasis."""
        return self.oasis is not None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MapObject':
        village = None
        oasis = None

        if "village" in data and data["village"] is not None:
            try:
                village = Village.from_dict(data["village"])
            except Exception as e:
                print(
                    f"Warning: Failed to parse village data for ID {data.get('id', 'unknown')}: {e}")

        if "oasis" in data and data["oasis"] is not None:
            try:
                oasis = Oasis.from_dict(data["oasis"])
            except Exception as e:
                print(
                    f"Warning: Failed to parse oasis data for ID {data.get('id', 'unknown')}: {e}")

        return cls(
            id=data.get("id", ""),
            landscape=data.get("landscape", "0"),
            owner=data.get("owner", "0"),
            res_type=data.get("resType"),
            player_id=data.get("playerId"),
            village=village,
            oasis=oasis
        )


@dataclass
class Region:
    """Represents a region containing multiple map objects."""
    region_id: str
    map_objects: List[MapObject]

    @property
    def villages(self) -> List[MapObject]:
        """Get all villages in this region."""
        return [obj for obj in self.map_objects if obj.is_village]

    @property
    def oases(self) -> List[MapObject]:
        """Get all oases in this region."""
        return [obj for obj in self.map_objects if obj.is_oasis]

    @classmethod
    def from_dict(cls, region_id: str, data: List[Dict[str, Any]]) -> 'Region':
        map_objects = []
        for obj_data in data:
            # Skip empty objects or objects without required fields
            if obj_data and isinstance(obj_data, dict) and obj_data.get("id"):
                try:
                    map_objects.append(MapObject.from_dict(obj_data))
                except Exception as e:
                    print(
                        f"Warning: Failed to parse map object in region {region_id}: {e}")
                    continue

        return cls(
            region_id=region_id,
            map_objects=map_objects
        )


@dataclass
class RegionData:
    """Represents the complete region data structure."""
    regions: Dict[str, Region]

    def get_region(self, region_id: str) -> Optional[Region]:
        """Get a specific region by ID."""
        return self.regions.get(region_id)

    def get_all_villages(self) -> List[MapObject]:
        """Get all villages from all regions."""
        villages = []
        for region in self.regions.values():
            villages.extend(region.villages)
        return villages

    def get_all_oases(self) -> List[MapObject]:
        """Get all oases from all regions."""
        oases = []
        for region in self.regions.values():
            oases.extend(region.oases)
        return oases

    @classmethod
    def from_dict(cls, data: Dict[str, List[Dict[str, Any]]]) -> 'RegionData':
        regions = {}
        for region_id, region_objects in data.items():
            regions[region_id] = Region.from_dict(region_id, region_objects)

        return cls(regions=regions)

    @classmethod
    def from_json_file(cls, file_path: str) -> 'RegionData':
        """Load region data from a JSON file."""
        with open(file_path, 'r', encoding='utf-8') as f:
            json_data = json.load(f)

        # Extract the region data from the response with error handling
        try:
            if "response" not in json_data:
                raise ValueError("Missing 'response' key in JSON")

            response = json_data["response"]
            if response is None:
                raise ValueError("Response is null")

            if "2" not in response:
                raise ValueError("Missing '2' key in response")

            section_2 = response["2"]
            if section_2 is None:
                raise ValueError("Section '2' is null")

            if "region" not in section_2:
                raise ValueError("Missing 'region' key in section 2")

            region_data = section_2["region"]
            if region_data is None:
                raise ValueError("Region data is null")

            return cls.from_dict(region_data)
        except Exception as e:
            raise ValueError(f"Invalid JSON structure in {file_path}: {e}")


# Utility functions for common operations
def load_region_data(json_file_path: str) -> RegionData:
    """Convenience function to load region data from JSON file."""
    return RegionData.from_json_file(json_file_path)


def get_villages_by_player(region_data: RegionData, player_id: str) -> List[MapObject]:
    """Get all villages owned by a specific player."""
    return [village for village in region_data.get_all_villages()
            if village.player_id == player_id]


def get_oases_by_kingdom(region_data: RegionData, kingdom_id: str) -> List[MapObject]:
    """Get all oases controlled by a specific kingdom."""
    return [oasis for oasis in region_data.get_all_oases()
            if oasis.oasis and oasis.oasis.kingdom_id == kingdom_id]
