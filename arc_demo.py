import math_utils
import matplotlib.pyplot as plt
import sys
import os

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.dirname(
                os.path.abspath(__file__)))))


def demonstrate_arc():
    points = [(5, 5), (3, 0)]
    angle_density = 10
    delay = 0.1
    arc_points = []

    for i in range(len(points) - 1):
        arc_points.extend(math_utils.generate_arc_points(
            points[i], points[i + 1], angle_density))

    fig, ax = plt.subplots()
    math_utils.setup_plot(
        ax,
        min(arc_points, key=lambda x: x[0])[0],
        max(arc_points, key=lambda x: x[0])[0],
        min(arc_points, key=lambda x: x[1])[1],
        max(arc_points, key=lambda x: x[1])[1],
    )

    for point in arc_points:
        ax.plot(point[0], point[1], "ro")
        plt.pause(delay)
    plt.show()


if __name__ == "__main__":
    demonstrate_arc()
