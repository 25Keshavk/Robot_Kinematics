def read_path(path_file):
    points = []
    sequences = []
    with open(path_file, "r") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            points.append((float(parts[0]), float(parts[1])))
            if len(parts) > 2:
                sequences.append(parts[2])
    return points, sequences
