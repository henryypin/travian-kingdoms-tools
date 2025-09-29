def cell_id_to_xy(cell_id) -> tuple[int, int]:
    # Extract the modified x and y values
    new_x = cell_id % 32768          # This is x + 16384
    new_y = cell_id // 32768         # This is y + 16384

    # Remove the offset to get the original x and y
    x = new_x - 16384
    y = new_y - 16384
    return x, y
