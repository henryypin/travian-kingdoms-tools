# Travian Kingdoms Map Excel Generator

This tool generates Excel files that visually display Travian Kingdoms map data with a coordinate system, making it easy to analyze village and oasis positions with optimal crop bonus calculations.

## Features

- **Coordinate Grid**: X coordinates from -60 to 60 (columns), Y coordinates from 60 to -60 (rows)
- **Frozen Headers**: First row and column are frozen for easy navigation
- **Object Visualization**: Villages and oases plotted with different colors based on resource type
- **Crop Bonus Calculation**: Shows optimal crop bonus for each village based on nearby oases (within distance 3)
- **Simple Mapping**: Intuitive coordinate-to-cell conversion
- **Multi-section JSON Support**: Processes data from all 4 game regions

## Installation

### Prerequisites

- Python 3.7 or higher
- openpyxl library

### Setup

1. Clone or download this repository
2. Install required dependencies:

```bash
pip install openpyxl
```

3. Place your Travian Kingdoms JSON data files in the `data/map/` directory

## Overview

The tool creates Excel files with:
- **Coordinate Grid**: X coordinates from -60 to 60 (columns), Y coordinates from 60 to -60 (rows)
- **Frozen Headers**: First row and column are frozen for easy navigation
- **Object Visualization**: Villages and oases plotted with different colors based on resource type
- **Simple Mapping**: Intuitive coordinate-to-cell conversion

## Quick Start

### Generate Complete Map with Objects

```bash
python3 lib/tool/excel_tool.py --create-and-populate -o my_travian_map.xlsx
```

This creates a complete Excel file with:
- Full coordinate grid (-60 to +60)
- All objects with resType 11115 (red) and 3339 (teal) plotted
- Data loaded from `data/map/` directory

## Detailed Usage

### 1. Create Empty Map Template

```bash
python3 lib/tool/excel_tool.py --create -o empty_map.xlsx
```

Creates an empty Excel template with coordinate headers only.

### 2. Create and Populate in One Step

```bash
python3 lib/tool/excel_tool.py --create-and-populate -o populated_map.xlsx --data-dir /path/to/data/map
```

### 3. Populate Existing Map

```bash
python3 lib/tool/excel_tool.py --populate -o existing_map.xlsx --data-dir /path/to/data/map
```

## Command Line Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--output` | `-o` | Output Excel file path | `travian_populated_map.xlsx` |
| `--data-dir` | | Path to JSON data directory | `data/map/` |
| `--create` | | Create empty template only | |
| `--populate` | | Populate existing Excel file | |
| `--create-and-populate` | | Create and populate in one step | ✓ (default) |
| `--size` | `-s` | Half map size (60 = -60 to +60) | `60` |

## Excel File Structure

### Coordinate System

- **Column A**: Y coordinates (60 at top, -60 at bottom)
- **Row 1**: X coordinates (-60 at left, 60 at right)
- **Cell A1**: Label "Y\\X"
- **Frozen Panes**: First row and column for easy navigation

### Coordinate Mapping Formula

The tool uses simple formulas to convert game coordinates to Excel cells:

```
Excel Column = X + 60 + 2
Excel Row = -Y + 60 + 2
```

**Examples:**
- Game coordinate (0, 0) → Excel cell BJ62
- Game coordinate (14, 47) → Excel cell BX15
- Game coordinate (-60, -60) → Excel cell B122
- Game coordinate (60, 60) → Excel cell DR2

### Object Visualization

| Resource Type | Color | Description |
|---------------|-------|-------------|
| 11115 | 🔴 Red | Specific village/oasis type |
| 3339 | 🟢 Teal | Specific village/oasis type |

## Data Requirements

### JSON File Structure

The tool expects JSON files in the `data/map/` directory with this structure:

```json
{
  "regions": {
    "region_id": {
      "mapObjects": [
        {
          "cellId": 12345,
          "resType": "11115",
          "x": 14,
          "y": 47
        }
      ]
    }
  }
}
```

### Coordinate Conversion

The tool automatically converts `cellId` to X,Y coordinates using the utility function `cell_id_to_xy()`.

## Examples

### Basic Usage

```bash
# Create map with default settings
python3 lib/tool/excel_tool.py --create-and-populate

# Create map with custom output path
python3 lib/tool/excel_tool.py --create-and-populate -o analysis_map.xlsx
```

### Advanced Usage

```bash
# Use custom data directory
python3 lib/tool/excel_tool.py --create-and-populate \
  -o custom_map.xlsx \
  --data-dir /path/to/custom/data

# Create different map size
python3 lib/tool/excel_tool.py --create-and-populate \
  -o small_map.xlsx \
  --size 30  # Creates -30 to +30 map
```

## Understanding the Output

### Success Messages

```
Excel map template created: travian_map.xlsx
Map size: 121x121 grid (-60 to +60)
Total cells: 14641
Combined data from 20 files
Total unique objects: 886
Duplicates removed: 2831
Found 58 objects with resType ['11115', '3339'] to plot

=== OBJECT PLOTTING COMPLETE ===
Total objects plotted: 58
  - ResType 11115 (red): 26
  - ResType 3339 (teal): 32
Objects out of bounds: 0
```

### Error Handling

The tool gracefully handles:
- **Malformed JSON files**: Skips invalid files and continues processing
- **Missing coordinates**: Objects without valid X,Y coordinates are skipped
- **Out of bounds objects**: Objects outside the map range are counted but not plotted

## Tips for Excel Usage

### Navigation
- Use Ctrl+Home to return to cell A1
- The frozen panes allow scrolling while keeping coordinates visible
- Use Ctrl+F to find specific coordinates or resource types

### Analysis
- Sort and filter data by resource type
- Use conditional formatting for additional visualization
- Copy coordinate ranges for further analysis

### Performance
- Large maps (121x121) may take time to load in Excel
- Consider using smaller map sizes for testing
- The tool optimizes by only plotting objects with specified resource types

## Troubleshooting

### Common Issues

1. **No objects plotted**: Check that JSON files contain objects with resType 11115 or 3339
2. **File not found errors**: Verify the data directory path exists and contains JSON files
3. **Excel won't open**: Ensure you have sufficient memory for large maps

## File Structure

```
travian-kingdoms-tools/
├── lib/
│   ├── tool/
│   │   ├── excel_tool.py      # Main Excel generation tool
│   │   └── map_tool.py        # Data loading utilities
│   ├── model/
│   │   └── region_model.py    # Data structure models
│   └── util/
│       └── common_util.py     # Coordinate conversion utilities
├── data/
│   └── map/                   # JSON data files
└── README.md                  # This documentation
```

## Dependencies

- Python 3.7+
- openpyxl
- pathlib
- json

Install dependencies:
```bash
pip install openpyxl
```
