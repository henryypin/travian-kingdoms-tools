import os
import sys
import json
from pathlib import Path
from typing import Dict, List, Optional, Set

# Add the project root to the Python path for standalone execution
if __name__ == "__main__":
    current_file = Path(__file__)
    project_root = current_file.parent.parent.parent
    sys.path.insert(0, str(project_root))

from lib.model.region_model import RegionData, Region, MapObject, load_region_data


def load_combined_region_data(data_dir: str = None) -> RegionData:
    """
    Load all JSON files from the map data directory and combine them into a single RegionData object.
    Removes duplicates by keeping only one record per unique ID.

    Args:
        data_dir: Path to the data directory. If None, uses the default data/map/ directory.

    Returns:
        Single RegionData object containing all unique map objects from all files.

    Raises:
        FileNotFoundError: If the data directory doesn't exist.
        ValueError: If no valid JSON files are found.
    """
    if data_dir is None:
        # Get the project root directory (assuming this file is in lib/tool/)
        current_file = Path(__file__)
        project_root = current_file.parent.parent.parent
        data_dir = project_root / "data" / "map"
    else:
        data_dir = Path(data_dir)

    if not data_dir.exists():
        raise FileNotFoundError(f"Data directory not found: {data_dir}")

    json_files = list(data_dir.glob("*.json"))

    if not json_files:
        raise ValueError(f"No JSON files found in directory: {data_dir}")

    # Dictionary to store unique map objects by ID
    unique_map_objects: Dict[str, MapObject] = {}
    combined_regions: Dict[str, List[MapObject]] = {}
    seen_ids: Set[str] = set()
    duplicate_count = 0

    for json_file in json_files:
        try:
            region_data = load_region_data(str(json_file))
            print(f"Processing: {json_file.name}")

            for region_id, region in region_data.regions.items():
                for map_obj in region.map_objects:
                    if map_obj.id in seen_ids:
                        duplicate_count += 1
                        continue  # Skip duplicate

                    seen_ids.add(map_obj.id)
                    unique_map_objects[map_obj.id] = map_obj

                    # Group by region for the final structure
                    if region_id not in combined_regions:
                        combined_regions[region_id] = []
                    combined_regions[region_id].append(map_obj)

        except Exception as e:
            print(f"Error loading {json_file.name}: {e}")
            continue

    if not unique_map_objects:
        raise ValueError(
            "Failed to load any valid map objects from region data files")

    # Create new Region objects with deduplicated data
    final_regions = {}
    for region_id, map_objects in combined_regions.items():
        final_regions[region_id] = Region(
            region_id=region_id, map_objects=map_objects)

    print(f"Combined data from {len(json_files)} files")
    print(f"Total unique objects: {len(unique_map_objects)}")
    print(f"Duplicates removed: {duplicate_count}")

    return RegionData(regions=final_regions)


def get_combined_villages(data_dir: str = None) -> List[MapObject]:
    """
    Get all unique villages from all JSON files combined.

    Args:
        data_dir: Path to the data directory. If None, uses the default data/map/ directory.

    Returns:
        List of unique village MapObjects from all files.
    """
    combined_data = load_combined_region_data(data_dir)
    villages = combined_data.get_all_villages()
    print(f"Total unique villages: {len(villages)}")
    return villages


def get_combined_oases(data_dir: str = None) -> List[MapObject]:
    """
    Get all unique oases from all JSON files combined.

    Args:
        data_dir: Path to the data directory. If None, uses the default data/map/ directory.

    Returns:
        List of unique oasis MapObjects from all files.
    """
    combined_data = load_combined_region_data(data_dir)
    oases = combined_data.get_all_oases()
    print(f"Total unique oases: {len(oases)}")
    return oases


def get_combined_summary(data_dir: str = None) -> Dict[str, int]:
    """
    Get a summary of the combined data including counts of villages and oases.

    Args:
        data_dir: Path to the data directory. If None, uses the default data/map/ directory.

    Returns:
        Dictionary with summary statistics.
    """
    combined_data = load_combined_region_data(data_dir)
    villages = combined_data.get_all_villages()
    oases = combined_data.get_all_oases()

    summary = {
        "total_regions": len(combined_data.regions),
        "total_villages": len(villages),
        "total_oases": len(oases),
        "total_objects": len(villages) + len(oases)
    }

    return summary


def find_villages_by_name_pattern(pattern: str, data_dir: str = None) -> List[MapObject]:
    """
    Find villages whose names match a given pattern across all files (deduplicated).

    Args:
        pattern: String pattern to search for in village names (case-insensitive).
        data_dir: Path to the data directory. If None, uses the default data/map/ directory.

    Returns:
        List of unique village MapObjects whose names contain the pattern.
    """
    all_villages = get_combined_villages(data_dir)
    matching_villages = []

    pattern_lower = pattern.lower()
    for village in all_villages:
        if village.village and pattern_lower in village.village.name.lower():
            matching_villages.append(village)

    return matching_villages


def get_villages_in_coordinate_range(min_x: int, max_x: int, min_y: int, max_y: int,
                                     data_dir: str = None) -> List[MapObject]:
    """
    Get all unique villages within a specified coordinate range across all files.

    Args:
        min_x: Minimum x coordinate
        max_x: Maximum x coordinate
        min_y: Minimum y coordinate
        max_y: Maximum y coordinate
        data_dir: Path to the data directory. If None, uses the default data/map/ directory.

    Returns:
        List of unique village MapObjects within the coordinate range.
    """
    all_villages = get_combined_villages(data_dir)
    villages_in_range = []

    for village in all_villages:
        if min_x <= village.x <= max_x and min_y <= village.y <= max_y:
            villages_in_range.append(village)

    return villages_in_range


def get_villages_by_player_combined(player_id: str, data_dir: str = None) -> List[MapObject]:
    """
    Get all unique villages owned by a specific player across all files.

    Args:
        player_id: The player ID to search for.
        data_dir: Path to the data directory. If None, uses the default data/map/ directory.

    Returns:
        List of unique village MapObjects owned by the player.
    """
    all_villages = get_combined_villages(data_dir)
    player_villages = []

    for village in all_villages:
        if village.player_id == player_id:
            player_villages.append(village)

    return player_villages


def get_oases_by_kingdom_combined(kingdom_id: str, data_dir: str = None) -> List[MapObject]:
    """
    Get all unique oases controlled by a specific kingdom across all files.

    Args:
        kingdom_id: The kingdom ID to search for.
        data_dir: Path to the data directory. If None, uses the default data/map/ directory.

    Returns:
        List of unique oasis MapObjects controlled by the kingdom.
    """
    all_oases = get_combined_oases(data_dir)
    kingdom_oases = []

    for oasis in all_oases:
        if oasis.oasis and oasis.oasis.kingdom_id == kingdom_id:
            kingdom_oases.append(oasis)

    return kingdom_oases


def main():
    """Command-line interface for map_tool."""
    import argparse
    import sys

    parser = argparse.ArgumentParser(description='Travian Kingdoms Map Tool')
    parser.add_argument('--data-dir', type=str,
                        help='Path to the data directory containing JSON files')

    subparsers = parser.add_subparsers(
        dest='command', help='Available commands')

    # Summary command
    summary_parser = subparsers.add_parser(
        'summary', help='Show summary statistics of all map data')

    # Villages command
    villages_parser = subparsers.add_parser(
        'villages', help='Operations on villages')
    villages_subparsers = villages_parser.add_subparsers(
        dest='villages_command')

    villages_list_parser = villages_subparsers.add_parser(
        'list', help='List all villages')
    villages_list_parser.add_argument(
        '--limit', type=int, default=10, help='Limit number of results (default: 10)')

    villages_player_parser = villages_subparsers.add_parser(
        'player', help='Find villages by player ID')
    villages_player_parser.add_argument(
        'player_id', type=str, help='Player ID to search for')

    villages_name_parser = villages_subparsers.add_parser(
        'name', help='Find villages by name pattern')
    villages_name_parser.add_argument(
        'pattern', type=str, help='Name pattern to search for')

    villages_coords_parser = villages_subparsers.add_parser(
        'coords', help='Find villages in coordinate range')
    villages_coords_parser.add_argument(
        'min_x', type=int, help='Minimum X coordinate')
    villages_coords_parser.add_argument(
        'max_x', type=int, help='Maximum X coordinate')
    villages_coords_parser.add_argument(
        'min_y', type=int, help='Minimum Y coordinate')
    villages_coords_parser.add_argument(
        'max_y', type=int, help='Maximum Y coordinate')

    # Oases command
    oases_parser = subparsers.add_parser('oases', help='Operations on oases')
    oases_subparsers = oases_parser.add_subparsers(dest='oases_command')

    oases_list_parser = oases_subparsers.add_parser(
        'list', help='List all oases')
    oases_list_parser.add_argument(
        '--limit', type=int, default=10, help='Limit number of results (default: 10)')

    oases_kingdom_parser = oases_subparsers.add_parser(
        'kingdom', help='Find oases by kingdom ID')
    oases_kingdom_parser.add_argument(
        'kingdom_id', type=str, help='Kingdom ID to search for')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    try:
        if args.command == 'summary':
            summary = get_combined_summary(args.data_dir)
            print("\n=== MAP DATA SUMMARY ===")
            print(f"Total Regions: {summary['total_regions']}")
            print(f"Total Villages: {summary['total_villages']}")
            print(f"Total Oases: {summary['total_oases']}")
            print(f"Total Objects: {summary['total_objects']}")

        elif args.command == 'villages':
            if args.villages_command == 'list':
                villages = get_combined_villages(args.data_dir)
                print(f"\n=== ALL VILLAGES (showing first {args.limit}) ===")
                for i, village in enumerate(villages[:args.limit]):
                    if village.village:
                        print(f"{i+1}. ID: {village.id}, Name: {village.village.name}, "
                              f"Population: {village.village.population}, "
                              f"Coords: ({village.x}, {village.y}), "
                              f"Player: {village.player_id}")
                print(f"\nTotal: {len(villages)} villages")

            elif args.villages_command == 'player':
                villages = get_villages_by_player_combined(
                    args.player_id, args.data_dir)
                print(f"\n=== VILLAGES FOR PLAYER {args.player_id} ===")
                for i, village in enumerate(villages):
                    if village.village:
                        print(f"{i+1}. ID: {village.id}, Name: {village.village.name}, "
                              f"Population: {village.village.population}, "
                              f"Coords: ({village.x}, {village.y})")
                print(f"\nTotal: {len(villages)} villages")

            elif args.villages_command == 'name':
                villages = find_villages_by_name_pattern(
                    args.pattern, args.data_dir)
                print(f"\n=== VILLAGES MATCHING '{args.pattern}' ===")
                for i, village in enumerate(villages):
                    if village.village:
                        print(f"{i+1}. ID: {village.id}, Name: {village.village.name}, "
                              f"Population: {village.village.population}, "
                              f"Coords: ({village.x}, {village.y}), "
                              f"Player: {village.player_id}")
                print(f"\nTotal: {len(villages)} villages")

            elif args.villages_command == 'coords':
                villages = get_villages_in_coordinate_range(
                    args.min_x, args.max_x, args.min_y, args.max_y, args.data_dir)
                print(
                    f"\n=== VILLAGES IN RANGE ({args.min_x},{args.min_y}) to ({args.max_x},{args.max_y}) ===")
                for i, village in enumerate(villages):
                    if village.village:
                        print(f"{i+1}. ID: {village.id}, Name: {village.village.name}, "
                              f"Population: {village.village.population}, "
                              f"Coords: ({village.x}, {village.y}), "
                              f"Player: {village.player_id}")
                print(f"\nTotal: {len(villages)} villages")

        elif args.command == 'oases':
            if args.oases_command == 'list':
                oases = get_combined_oases(args.data_dir)
                print(f"\n=== ALL OASES (showing first {args.limit}) ===")
                for i, oasis in enumerate(oases[:args.limit]):
                    if oasis.oasis:
                        bonus = oasis.oasis.bonus
                        print(f"{i+1}. ID: {oasis.id}, Type: {oasis.oasis.type}, "
                              f"Coords: ({oasis.x}, {oasis.y}), "
                              f"Bonus: L{bonus.lumber}/C{bonus.clay}/I{bonus.iron}/Cr{bonus.crop}, "
                              f"Kingdom: {oasis.oasis.kingdom_id}")
                print(f"\nTotal: {len(oases)} oases")

            elif args.oases_command == 'kingdom':
                oases = get_oases_by_kingdom_combined(
                    args.kingdom_id, args.data_dir)
                print(f"\n=== OASES FOR KINGDOM {args.kingdom_id} ===")
                for i, oasis in enumerate(oases):
                    if oasis.oasis:
                        bonus = oasis.oasis.bonus
                        print(f"{i+1}. ID: {oasis.id}, Type: {oasis.oasis.type}, "
                              f"Coords: ({oasis.x}, {oasis.y}), "
                              f"Bonus: L{bonus.lumber}/C{bonus.clay}/I{bonus.iron}/Cr{bonus.crop}")
                print(f"\nTotal: {len(oases)} oases")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
