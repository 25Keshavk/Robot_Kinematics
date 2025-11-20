import matplotlib.pyplot as plt
import numpy as np


def plot_circle():
    radius = 1
    center = (0, 0)
    angle_step = 10
    delay = 1

    fig, ax = plt.subplots()
    ax.set(xlim=[-radius + center[0], radius + center[0]],
           ylim=[-radius + center[1], radius + center[1]])

    for theta in np.arange(0, 2 * np.pi, np.deg2rad(angle_step)):
        x = center[0] + radius * np.cos(theta)
        y = center[1] + radius * np.sin(theta)
        ax.plot(x, y, 'ro')
        plt.pause(delay)

    plt.show()


if __name__ == "__main__":
    plot_circle()
