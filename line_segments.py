import math_utils
import matplotlib.pyplot as plt
import sys
import os

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.dirname(
                os.path.abspath(__file__)))))


def demonstrate_line_segments():
    points = [(2, 5), (5, 2), (3, 0), (1, 4)]
    segment_density = 1
    delay = 0.1
    line_points = []

    for i in range(len(points)):
        next_idx = math_utils.next_index(i, len(points))
        line_points.extend(
            math_utils.generate_line_points(
                points[i],
                points[next_idx],
                segment_density))

    fig, ax = plt.subplots()
    math_utils.setup_plot(
        ax,
        min(line_points, key=lambda x: x[0])[0],
        max(line_points, key=lambda x: x[0])[0],
        min(line_points, key=lambda x: x[1])[1],
        max(line_points, key=lambda x: x[1])[1],
    )

    for point in line_points:
        ax.plot(point[0], point[1], "ro")
        plt.pause(delay)
    plt.show()


if __name__ == "__main__":
    demonstrate_line_segments()
