import numpy as np
from scipy.interpolate import CubicSpline
from scipy.integrate import quad


def calculate_distance(p1, p2):
    return np.sqrt((p2[0] - p1[0]) ** 2 + (p2[1] - p1[1]) ** 2)


def next_index(i, array_length):
    return (i + 1) % array_length


def is_point_in_collection(point, point_collection):
    for pt in point_collection:
        if np.isclose(point, pt)[0] and np.isclose(point, pt)[1]:
            return True
    return False


def generate_semicircle(start_point, end_point, angle_step):
    arc_points = []
    arc_points.append([start_point[0], start_point[1]])

    midpoint = [(start_point[0] + end_point[0]) / 2,
                (start_point[1] + end_point[1]) / 2]

    radius = calculate_distance(start_point, midpoint)

    base_angle = np.arctan2(end_point[1] - start_point[1],
                            end_point[0] - start_point[0])

    perp_angle = base_angle + np.pi / 2

    center = [midpoint[0] + radius * np.cos(perp_angle),
              midpoint[1] + radius * np.sin(perp_angle)]

    start_angle = np.arctan2(start_point[1] - center[1],
                             start_point[0] - center[0])

    for alpha in np.arange(0, np.pi, np.deg2rad(angle_step)):
        theta = start_angle + alpha
        x = center[0] + radius * np.cos(theta)
        y = center[1] + radius * np.sin(theta)
        arc_points.append([x, y])

    arc_points.append([end_point[0], end_point[1]])

    return arc_points


def generate_corner_arc(corner_position, entry_dir, exit_dir, angle_step):
    corners = {
        (0, 0): [0, 0, 0, np.pi / 2],
        (0, 20): [0, 20, np.pi / 2, np.pi],
        (20, 20): [20, 20, np.pi, 3 * np.pi / 2],
        (20, 0): [20, 0, 3 * np.pi / 2, 2 * np.pi]
    }

    arc_points = []

    if tuple(corner_position) in corners:
        corner_data = corners[tuple(corner_position)]
        center_x, center_y = corner_position
        start_angle, end_angle = corner_data[2], corner_data[3]

        angle_range = end_angle - start_angle
        steps = int(np.ceil(angle_range / np.deg2rad(angle_step)))

        for i in range(steps + 1):
            angle = start_angle + (i / steps) * angle_range
            radius = 1.0
            x = center_x + radius * np.cos(angle)
            y = center_y + radius * np.sin(angle)
            arc_points.append([x, y])

    return arc_points


def calculate_path_curvature(x, y):
    dx = np.gradient(x)
    dy = np.gradient(y)

    d2x = np.gradient(dx)
    d2y = np.gradient(dy)

    curvature = np.abs(dx * d2y - dy * d2x) / (dx**2 + dy**2)**(3 / 2)

    curvature = np.nan_to_num(curvature)

    return curvature


def generate_parametric_spline(points, density):
    x_coords = [p[0] for p in points]
    y_coords = [p[1] for p in points]

    t = np.zeros(len(points))
    for i in range(1, len(points)):
        t[i] = t[i - 1] + np.sqrt((x_coords[i] - x_coords[i - 1])**2 +
                                  (y_coords[i] - y_coords[i - 1])**2)

    x_spline = CubicSpline(t, x_coords, bc_type="natural")
    y_spline = CubicSpline(t, y_coords, bc_type="natural")

    def arc_length_integrand(t_val):
        dx_dt = x_spline.derivative(1)(t_val)
        dy_dt = y_spline.derivative(1)(t_val)
        return np.sqrt(dx_dt**2 + dy_dt**2)

    total_length, _ = quad(arc_length_integrand, t[0], t[-1])

    num_points = max(int(total_length * density), 50)

    t_new = np.linspace(t[0], t[-1], num_points)

    x_new = x_spline(t_new)
    y_new = y_spline(t_new)

    spline_points = []
    for i in range(len(x_new)):
        spline_points.append([x_new[i], y_new[i]])

    return spline_points


def generate_line_segment(start_point, end_point, step_size):
    line_points = []

    angle = np.arctan2(end_point[1] - start_point[1],
                       end_point[0] - start_point[0])
    distance = calculate_distance(start_point, end_point)

    x, y = start_point[0], start_point[1]
    line_points.append([x, y])

    for d in np.arange(step_size, distance, step_size):
        x = start_point[0] + d * np.cos(angle)
        y = start_point[1] + d * np.sin(angle)
        line_points.append([x, y])

    line_points.append([end_point[0], end_point[1]])

    return line_points


def calculate_path_vectors(path_points):
    vectors = []

    for i in range(len(path_points) - 1):
        curr = path_points[i]
        next_pt = path_points[i + 1]

        angle = np.arctan2(next_pt[1] - curr[1], next_pt[0] - curr[0])

        vectors.append([
            curr[0],
            curr[1],
            np.cos(angle),
            np.sin(angle)
        ])

    if len(path_points) > 1:
        last_pt = path_points[-1]
        vectors.append([last_pt[0], last_pt[1],
                       vectors[-1][2], vectors[-1][3]])

    return vectors


def handle_path_corners(path_points, references, drive_type, turn_step_deg):
    if drive_type != "tank":
        return calculate_path_vectors(path_points)

    angles_at_points = []
    for i in range(len(path_points)):
        next_i = next_index(i, len(path_points))
        p1 = tuple(path_points[i])
        p2 = tuple(path_points[next_i])
        angle = np.arctan2(p2[1] - p1[1], p2[0] - p1[0])
        angles_at_points.append([p1, angle])

    processed_path = []
    for i in range(len(angles_at_points) - 1):
        next_i = next_index(i, len(angles_at_points))

        processed_path.append([
            angles_at_points[i][0][0],
            angles_at_points[i][0][1],
            np.cos(angles_at_points[i][1]),
            np.sin(angles_at_points[i][1])
        ])

        is_exact_corner = False
        for ref_point in references:
            if (np.isclose(angles_at_points[next_i][0][0],
                ref_point[0], atol=1e-4)
                    and np.isclose(angles_at_points[next_i][0][1],
                                ref_point[1], atol=1e-4)):
                is_exact_corner = True
                break

        if is_exact_corner:
            start_angle = angles_at_points[i][1]
            end_angle = angles_at_points[next_i][1]

            angle_diff = (end_angle - start_angle +
                          np.pi) % (2 * np.pi) - np.pi

            if abs(angle_diff) < np.deg2rad(30):
                continue

            turn_steps = 3

            for j in range(1, turn_steps):
                theta = start_angle + j * angle_diff / turn_steps
                processed_path.append([
                    angles_at_points[next_i][0][0],
                    angles_at_points[next_i][0][1],
                    np.cos(theta),
                    np.sin(theta)
                ])

    return processed_path
