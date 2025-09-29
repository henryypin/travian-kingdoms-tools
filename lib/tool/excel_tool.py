import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from pathlib import Path
import sys

# Add the project root to the Python path for imports
if __name__ == "__main__":
    current_file = Path(__file__)
    project_root = current_file.parent.parent.parent
    sys.path.insert(0, str(project_root))

from lib.tool.map_tool import load_combined_region_data


def create_map_excel(output_path: str = None, map_size: int = 60) -> str:
    """
    Create a basic Excel file with coordinate system for Travian Kingdoms map.

    Args:
        output_path: Path where to save the Excel file. If None, saves to 'travian_map.xlsx'
        map_size: Half the map size (default 60 means -60 to +60, so 121x121 grid)

    Returns:
        String path of the created Excel file
    """
    if output_path is None:
        output_path = "travian_map.xlsx"

    # Create a new workbook and select the active sheet
    wb = Workbook()
    ws = wb.active
    ws.title = "Travian Map"

    # Define styles
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="4472C4",
                              end_color="4472C4", fill_type="solid")
    center_alignment = Alignment(horizontal="center", vertical="center")

    # Set up the first row (X coordinates from -60 to 60)
    # Column A is reserved for Y coordinates, so X coordinates start from column B
    for x in range(-map_size, map_size + 1):
        # +2 because we start from column B (index 2)
        col_index = x + map_size + 2
        col_letter = get_column_letter(col_index)

        # Set the X coordinate value
        ws[f"{col_letter}1"] = x

        # Apply styling
        ws[f"{col_letter}1"].font = header_font
        ws[f"{col_letter}1"].fill = header_fill
        ws[f"{col_letter}1"].alignment = center_alignment

    # Set up the first column (Y coordinates from 60 to -60)
    # Row = y + 60 + 2, so y=60 -> row 2, y=0 -> row 62, y=-60 -> row 122
    for y in range(map_size, -map_size - 1, -1):  # 60 down to -60
        row = -y + map_size + 2  # -y+62, so y=60->row 2, y=0->row 62, y=-60->row 122
        ws[f"A{row}"] = y

        # Apply styling
        ws[f"A{row}"].font = header_font
        ws[f"A{row}"].fill = header_fill
        ws[f"A{row}"].alignment = center_alignment

    # Set the top-left corner cell (A1) to be empty or a label
    ws["A1"] = "Y\\X"
    ws["A1"].font = header_font
    ws["A1"].fill = header_fill
    ws["A1"].alignment = center_alignment

    # Freeze the first row and first column
    ws.freeze_panes = "B2"

    # Set column widths
    # Make the first column (Y coordinates) slightly wider
    ws.column_dimensions["A"].width = 6

    # Set width for all X coordinate columns (make them narrower to fit more on screen)
    for x in range(-map_size, map_size + 1):
        col_index = x + map_size + 2
        col_letter = get_column_letter(col_index)
        ws.column_dimensions[col_letter].width = 4

    # Set row heights (make them shorter to fit more on screen)
    for row in range(1, (map_size * 2) + 3):  # +3 for header and 0-indexing
        ws.row_dimensions[row].height = 15

    # Save the workbook
    wb.save(output_path)

    print(f"Excel map template created: {output_path}")
    print(
        f"Map size: {map_size*2+1}x{map_size*2+1} grid (-{map_size} to +{map_size})")
    print(f"Total cells: {(map_size*2+1)**2}")

    return output_path


def create_smaller_test_map(output_path: str = None, map_size: int = 10) -> str:
    """
    Create a smaller test map for validation (default -10 to +10).

    Args:
        output_path: Path where to save the Excel file. If None, saves to 'travian_test_map.xlsx'
        map_size: Half the map size (default 10 means -10 to +10, so 21x21 grid)

    Returns:
        String path of the created Excel file
    """
    if output_path is None:
        output_path = "travian_test_map.xlsx"

    return create_map_excel(output_path, map_size)


def populate_map_with_objects(excel_path: str, data_dir: str = None, map_size: int = 60) -> str:
    """
    Populate an existing Excel map with all map objects that have a valid resType from JSON files.

    Args:
        excel_path: Path to the existing Excel file to populate
        data_dir: Path to the data directory containing JSON files
        map_size: Half the map size (should match the Excel file)

    Returns:
        String path of the updated Excel file
    """
    # Load the region data
    print("Loading region data...")
    region_data = load_combined_region_data(data_dir)

    # Get only specific map objects with desired resType values
    target_res_types = ["11115", "3339"]
    filtered_objects = []
    for region in region_data.regions.values():
        for map_obj in region.map_objects:
            if map_obj.res_type in target_res_types:
                filtered_objects.append(map_obj)

    print(
        f"Found {len(filtered_objects)} objects with resType {target_res_types} to plot")

    # Load the existing Excel file
    print(f"Loading Excel file: {excel_path}")
    wb = openpyxl.load_workbook(excel_path)
    ws = wb.active

    # Define styles for different resType values
    res_11115_fill = PatternFill(
        start_color="FF6B6B", end_color="FF6B6B", fill_type="solid")  # Red for 11115
    res_3339_fill = PatternFill(
        start_color="4ECDC4", end_color="4ECDC4", fill_type="solid")   # Teal for 3339
    object_font = Font(size=8, bold=True)
    center_alignment = Alignment(horizontal="center", vertical="center")

    objects_plotted = 0
    objects_out_of_bounds = 0
    count_11115 = 0
    count_3339 = 0

    # Plot each filtered object
    for map_obj in filtered_objects:
        x, y = map_obj.x, map_obj.y

        # Check if coordinates are within map bounds
        if abs(x) > map_size or abs(y) > map_size:
            objects_out_of_bounds += 1
            continue

        # Calculate Excel cell position using simple formula
        # Column: x + 60 + 1 (so x=-60 -> col 1+1=2 which is B, x=0 -> col 61, x=60 -> col 121)
        col_index = x + map_size + 2  # +2 because A is for Y coords
        col_letter = get_column_letter(col_index)

        # Row: y + 60 + 1 (so y=60 -> row 122, y=0 -> row 62, y=-60 -> row 2)
        row_index = -y + map_size + 2  # Negative because Excel rows go top to bottom

        # Set the resType value in the cell
        cell_ref = f"{col_letter}{row_index}"
        ws[cell_ref] = map_obj.res_type

        # Apply styling based on resType
        if map_obj.res_type == "11115":
            ws[cell_ref].fill = res_11115_fill
            count_11115 += 1
        elif map_obj.res_type == "3339":
            ws[cell_ref].fill = res_3339_fill
            count_3339 += 1

        ws[cell_ref].font = object_font
        ws[cell_ref].alignment = center_alignment

        objects_plotted += 1

        # Progress indicator
        if objects_plotted % 50 == 0:
            print(f"Plotted {objects_plotted} objects...")

    # Save the updated Excel file
    wb.save(excel_path)

    print(f"\n=== OBJECT PLOTTING COMPLETE ===")
    print(f"Total objects plotted: {objects_plotted}")
    print(f"  - ResType 11115 (red): {count_11115}")
    print(f"  - ResType 3339 (teal): {count_3339}")
    print(f"Objects out of bounds: {objects_out_of_bounds}")
    print(f"Updated Excel file: {excel_path}")

    return excel_path


def create_and_populate_map(output_path: str = None, data_dir: str = None, map_size: int = 60) -> str:
    """
    Create a new Excel map and populate it with all map objects that have resType in one step.

    Args:
        output_path: Path where to save the Excel file. If None, saves to 'travian_populated_map.xlsx'
        data_dir: Path to the data directory containing JSON files
        map_size: Half the map size (default 60 means -60 to +60)

    Returns:
        String path of the created and populated Excel file
    """
    if output_path is None:
        output_path = "travian_populated_map.xlsx"

    # Create the basic map structure
    print("Creating Excel map template...")
    create_map_excel(output_path, map_size)

    # Populate with map object data
    print("Populating map with object data...")
    return populate_map_with_objects(output_path, data_dir, map_size)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description='Create Travian Kingdoms map Excel template')
    parser.add_argument('--output', '-o', type=str,
                        help='Output Excel file path')
    parser.add_argument('--data-dir', type=str,
                        help='Path to data directory containing JSON files')
    parser.add_argument('--size', '-s', type=int, default=60,
                        help='Map half-size (default: 60 for -60 to +60)')
    parser.add_argument('--test', action='store_true',
                        help='Create a small test map (-10 to +10)')
    parser.add_argument('--populate', action='store_true',
                        help='Populate existing Excel file with object data')
    parser.add_argument('--create-and-populate', action='store_true',
                        help='Create new Excel file and populate with object data')

    args = parser.parse_args()

    if args.populate:
        if not args.output:
            print(
                "Error: --populate requires --output to specify the Excel file to update")
            exit(1)
        populate_map_with_objects(args.output, args.data_dir, args.size)
    elif args.create_and_populate:
        create_and_populate_map(
            args.output or "travian_populated_map.xlsx", args.data_dir, args.size)
    elif args.test:
        create_smaller_test_map(args.output or "travian_test_map.xlsx", 10)
    else:
        create_map_excel(args.output or "travian_map.xlsx", args.size)
