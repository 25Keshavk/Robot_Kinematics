import RK.math_utils as math_utils
from RK.curve_generator import generate_parametric_spline, generate_semicircle
import matplotlib.pyplot as plt
import numpy as np
import sys
import os

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.dirname(
                os.path.abspath(__file__)))))


def demonstrate_spline():
    """
    Demonstrate the parametric spline functionality with visualization
    """
    # Define control points
    control_points = [
        (0, 0),
        (5, 10),
        (10, 5),
        (15, 15),
        (20, 0)
    ]

    point_density = 0.5  # points per unit distance
    spline_points = generate_parametric_spline(control_points, point_density)

    # Set up the plot
    fig, ax = plt.subplots(figsize=(10, 8))
    math_utils.setup_plot(
        ax,
        min(p[0] for p in spline_points),
        max(p[0] for p in spline_points),
        min(p[1] for p in spline_points),
        max(p[1] for p in spline_points)
    )

    # Plot the control points
    control_x = [p[0] for p in control_points]
    control_y = [p[1] for p in control_points]
    ax.plot(control_x, control_y, 'ro', markersize=8, label='Control Points')

    # Animate the spline drawing
    ax.set_title('Parametric Cubic Spline Demonstration')
    ax.set_xlabel('X Coordinate')
    ax.set_ylabel('Y Coordinate')
    ax.legend()

    # Draw spline points one by one
    for i, point in enumerate(spline_points):
        if i > 0:
            prev_point = spline_points[i - 1]
            ax.plot([prev_point[0], point[0]], [prev_point[1], point[1]], 'b-')
        plt.pause(0.01)

    plt.show()


def demonstrate_semicircle():
    """
    Demonstrate the semicircular arc generation with visualization
    """

    start_point = (0, 0)
    end_point = (10, 0)

    # Generate arc points
    angle_step = 10  # in degrees
    arc_points = generate_semicircle(start_point, end_point, angle_step)

    # Set up the plot
    fig, ax = plt.subplots(figsize=(10, 8))
    math_utils.setup_plot(
        ax,
        min(p[0] for p in arc_points) - 1,
        max(p[0] for p in arc_points) + 1,
        min(p[1] for p in arc_points) - 1,
        max(p[1] for p in arc_points) + 1
    )

    # Plot the start and end points
    ax.plot(
        [start_point[0], end_point[0]],
        [start_point[1], end_point[1]],
        'ro'
    ),
    markersize=8, label='Start/End Points'

    # Plot the midpoint
    midpoint = ((start_point[0] + end_point[0]) / 2,
                (start_point[1] + end_point[1]) / 2)
    ax.plot(midpoint[0], midpoint[1], 'go', markersize=6, label='Midpoint')

    radius = np.sqrt((end_point[0] - start_point[0])
                     ** 2 + (end_point[1] - start_point[1])**2) / 2
    center = (midpoint[0], midpoint[1] + radius)
    ax.plot(center[0], center[1], 'mo', markersize=6, label='Center')

    # Draw the radius lines for visualization
    ax.plot([center[0], start_point[0]], [
            center[1], start_point[1]], 'g--', alpha=0.5)
    ax.plot([center[0], end_point[0]], [
            center[1], end_point[1]], 'g--', alpha=0.5)

    # Set up the plot
    ax.set_title('Semicircular Arc Demonstration')
    ax.set_xlabel('X Coordinate')
    ax.set_ylabel('Y Coordinate')
    ax.legend()

    # Animate the arc drawing
    for i, point in enumerate(arc_points):
        if i > 0:
            prev_point = arc_points[i - 1]
            ax.plot([prev_point[0], point[0]], [prev_point[1], point[1]], 'b-')
        plt.pause(0.05)  # Small pause for animation effect

    plt.show()


def demonstrate_complex_path():
    """
    Demonstrate a more complex path with multiple arcs and straight segments
    """
    points = [
        (0, 0),    # Bottom left
        (0, 20),   # Top left
        (20, 20),  # Top right
        (20, 0),   # Bottom right
        (0, 0)     # Back to start (to close the rectangle)
    ]

    # Define segment types (arc or line)
    segment_types = ["arc", "arc", "arc", "arc"]

    path_points = []
    for i in range(len(segment_types)):
        if segment_types[i] == "line":
            path_points.extend(math_utils.computeQuad(
                points[i], points[i + 1], 0.5))
        else:  # "arc"
            path_points.extend(math_utils.computeArc(
                points[i], points[i + 1], 5))

    fig, ax = plt.subplots(figsize=(10, 8))
    math_utils.setup_plot(
        ax,
        min(p[0] for p in path_points) - 1,
        max(p[0] for p in path_points) + 1,
        min(p[1] for p in path_points) - 1,
        max(p[1] for p in path_points) + 1
    )

    # Plot the key points
    key_x = [p[0] for p in points]
    key_y = [p[1] for p in points]
    ax.plot(key_x, key_y, 'ro', markersize=8, label='Key Points')

    # Set up the plot
    ax.set_title('Complex Path with Arcs Demonstration')
    ax.set_xlabel('X Coordinate')
    ax.set_ylabel('Y Coordinate')
    ax.grid(True)
    ax.legend()

    for i, point in enumerate(path_points):
        if i > 0:
            prev_point = path_points[i - 1]
            ax.plot([prev_point[0], point[0]], [prev_point[1], point[1]], 'b-')
        plt.pause(0.01)

    plt.show()


if __name__ == "__main__":
    print("Select a demonstration:")
    print("1. Parametric Spline")
    print("2. Semicircular Arc")
    print("3. Complex Path with Arcs")

    choice = input("Enter your choice (1-3): ")

    if choice == "1":
        demonstrate_spline()
    elif choice == "2":
        demonstrate_semicircle()
    elif choice == "3":
        demonstrate_complex_path()
    else:
        print("Invalid choice. Running spline demo by default.")
        demonstrate_spline()
