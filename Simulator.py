import matplotlib.pyplot as plt
import math
import numpy as np
import utils
from Carbot import Carbot


carbot = Carbot()


def valmap(value, istart, istop, ostart, ostop):
    return ostart + (ostop - ostart) * ((value - istart) / (istop - istart))


def plot_wheels(axd, wheelName, wheelSpeed, maxSpeed, radius=1):
    for idx, k in enumerate(axd):
        if idx > 0:
            ang = valmap(wheelSpeed[idx - 1], -maxSpeed, maxSpeed, np.pi, 0)
            dx = radius * math.cos(ang)
            dy = radius * math.sin(ang)
            axd[k].clear()
            axd[k].set(xlim=(-1.5, 1.5), xticks=[], yticks=[],
                       ylim=(-1.5, 1.5))
            axd[k].annotate(
                wheelName[idx - 1], (0.1, 0.5),
                xycoords="axes fraction", va="center"
            )
            axd[k].quiver(
                0,
                0,
                dy,
                dx,
                width=0.04,
                pivot="mid",
                angles="uv",
                scale_units="height",
                scale=2,
            )
            axd[k].annotate(
                wheelSpeed[idx - 1], (0.8, 0.5), xycoords="axes fraction",
                va="center"
            )

            axd[k].annotate(
                utils.getWheelPower(wheelSpeed[idx - 1], idx - 1),
                (0.5, 0.8),
                xycoords="axes fraction",
                va="center",
            )


if __name__ == "__main__":
    plt.ion()

    fig, axd = plt.subplot_mosaic(
        [
            ["left", "left", "upper middle", "upper right"],
            ["left", "left", "lower middle", "lower right"],
        ],
        figsize=(8, 4),
        layout="constrained",
    )
    utils.plotSetup(
        axd["left"],
        min(carbot.pltPoints, key=lambda x: x[0])[0],
        max(carbot.pltPoints, key=lambda x: x[0])[0],
        min(carbot.pltPoints, key=lambda x: x[1])[1],
        max(carbot.pltPoints, key=lambda x: x[1])[1],
    )
    fig.suptitle("Simulator with wheel speed display")
    plt.style.use("_mpl-gallery-nogrid")
    wheelName = ["fl", "fr", "rl", "rr"]

    maxSpeed = carbot.distancePerDot / carbot.timeDelay

    for i in range(len(carbot.pltPoints)):
        print(f"Plotting point {i}: {carbot.pltPoints[i]}")  # Debug print
        color = plt.cm.viridis(carbot.pltPoints[i][2])
        if carbot.drive == "tank":
            axd["left"].quiver(
                carbot.pltPoints[i][0],
                carbot.pltPoints[i][1],
                carbot.pltPoints[i][2],
                carbot.pltPoints[i][3],
                color=color,
            )
            wheelSpeeds = utils.computeTankWheelSpeed(
                carbot.pltPoints[i],
                carbot.pltPoints[utils.nexti(i, len(carbot.pltPoints))],
                carbot.timeDelay,
                carbot.robotWidth,
                carbot.robotLength,
            )
        elif carbot.drive == "mecanum":
            axd["left"].quiver(
                carbot.pltPoints[i][0],
                carbot.pltPoints[i][1],
                0,
                1,
                color=color
            )
            wheelSpeeds = utils.computeWheelSpeed(
                carbot.pltPoints[i],
                carbot.pltPoints[utils.nexti(i, len(carbot.pltPoints))],
                carbot.timeDelay,
                carbot.robotWidth,
                carbot.robotLength,
            )
        plot_wheels(axd, wheelName, wheelSpeeds, maxSpeed)
        plt.pause(carbot.timeDelay)

    plt.show()
    bye = input("press enter key to end: ")
    print("Bye")
