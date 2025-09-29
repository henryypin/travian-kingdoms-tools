import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from pathlib import Path


def create_map_excel(output_path: str = None, map_size: int = 100) -> str:
    """
    Create a basic Excel file with coordinate system for Travian Kingdoms map.
    
    Args:
        output_path: Path where to save the Excel file. If None, saves to 'travian_map.xlsx'
        map_size: Half the map size (default 100 means -100 to +100, so 201x201 grid)
        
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
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    center_alignment = Alignment(horizontal="center", vertical="center")
    
    # Set up the first row (X coordinates from -100 to 100)
    # Column A is reserved for Y coordinates, so X coordinates start from column B
    for x in range(-map_size, map_size + 1):
        col_index = x + map_size + 2  # +2 because we start from column B (index 2)
        col_letter = get_column_letter(col_index)
        
        # Set the X coordinate value
        ws[f"{col_letter}1"] = x
        
        # Apply styling
        ws[f"{col_letter}1"].font = header_font
        ws[f"{col_letter}1"].fill = header_fill
        ws[f"{col_letter}1"].alignment = center_alignment
    
    # Set up the first column (Y coordinates from -100 to 100)
    # Row 1 is reserved for X coordinates, so Y coordinates start from row 2
    for y in range(-map_size, map_size + 1):
        row_index = y + map_size + 2  # +2 because we start from row 2
        
        # Set the Y coordinate value (note: we reverse Y to have +100 at top, -100 at bottom)
        actual_y = map_size - y  # This reverses the Y axis
        ws[f"A{row_index}"] = actual_y
        
        # Apply styling
        ws[f"A{row_index}"].font = header_font
        ws[f"A{row_index}"].fill = header_fill
        ws[f"A{row_index}"].alignment = center_alignment
    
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
    print(f"Map size: {map_size*2+1}x{map_size*2+1} grid (-{map_size} to +{map_size})")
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


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Create Travian Kingdoms map Excel template')
    parser.add_argument('--output', '-o', type=str, help='Output Excel file path')
    parser.add_argument('--size', '-s', type=int, default=100, 
                       help='Map half-size (default: 100 for -100 to +100)')
    parser.add_argument('--test', action='store_true', 
                       help='Create a small test map (-10 to +10)')
    
    args = parser.parse_args()
    
    if args.test:
        create_smaller_test_map(args.output or "travian_test_map.xlsx", 10)
    else:
        create_map_excel(args.output or "travian_map.xlsx", args.size)
