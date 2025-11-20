import numpy as np
from simple_pid import PID
from scipy.integrate import quad

from curve_generator import (
    generate_semicircle,
    generate_parametric_spline,
    calculate_path_vectors,
    handle_path_corners,
    generate_line_segment
)


def setup_plot(ax, minx, maxx, miny, maxy):
    ax.set(xlim=[minx - 1, maxx + 1], ylim=[miny - 1, maxy + 1])


def nexti(i, length):
    return (i + 1) % length


def pointInArray(point, arrayOfPoints):
    for pt in arrayOfPoints:
        if np.isclose(point, pt)[0] and np.isclose(point, pt)[1]:
            return True
    return False


def allZeroArray(arr):
    return np.any(np.absolute(arr) < 1e-1)


def initPIDController(time):
    kP = 2.2
    kI = 2.4
    kD = 0.01
    pid = PID(kP, kI, kD, sample_time=time)
    return pid


def computePltPoints(points, sequences, unitPerDot,
                     degPerDot, drive, turnDegPerDot):
    pltPoints = []
    for i in range(len(sequences)):
        ni = nexti(i, len(points))
        if sequences[i] == "line":
            pltPoints.extend(computeQuad(points[i], points[ni], unitPerDot))
        elif sequences[i] == "arc":
            pltPoints.extend(computeArc(points[i], points[ni], degPerDot))
    angles, _ = computeVectors(pltPoints)
    pltPoints = computeCornerTurns(angles, points, drive, turnDegPerDot)
    return pltPoints


def computeVectors(path_points):
    angles = []
    for i in range(len(path_points)):
        nextIdx = nexti(i, len(path_points))
        point1 = tuple(path_points[i])
        point2 = tuple(path_points[nextIdx])
        angles.append(
            [point1, np.arctan2(point2[1] - point1[1], point2[0] - point1[0])]
        )

    vectors = []
    for i in range(len(angles) - 1):
        vectors.append(
            [
                angles[i][0][0],
                angles[i][0][1],
                np.cos(angles[i][1]),
                np.sin(angles[i][1]),
            ]
        )
    return angles, vectors


def computeCornerTurns(angles, points, drive, degPerTurn):
    return handle_path_corners(
        [a[0] for a in angles], points, drive, degPerTurn)


def computeArc(point1, point2, degPerDot):
    return generate_semicircle(point1, point2, degPerDot)


def computeQuad(point1, point2, unitPerDot):
    return generate_line_segment(point1, point2, unitPerDot)


def computeArcLength(cs, x_values):
    def integrand(t):
        dx_dt = cs.derivative(nu=1)(t)
        dy_dt = cs.derivative(nu=1)(t)
        return np.sqrt(dx_dt**2 + dy_dt**2)

    length, _ = quad(integrand, x_values[0], x_values[-1])
    return length


def computeSplinePoints(points, unitPerDot):
    spline_points = generate_parametric_spline(points, 1.0 / unitPerDot)
    return calculate_path_vectors(spline_points)


def computeWheelSpeed(vec1, vec2, time, robotWidth, robotLength):
    vx = (vec2[0] - vec1[0]) / time
    vy = (vec2[1] - vec1[1]) / time
    a = robotWidth / 2
    b = robotLength / 2
    omega = 0

    fr = round(vy - vx + omega * (a + b), 3)
    fl = round(vy + vx - omega * (a + b), 3)
    rl = round(vy - vx - omega * (a + b), 3)
    rr = round(vy + vx + omega * (a + b), 3)
    return fl, fr, rl, rr


def computeTankWheelSpeed(vec1, vec2, time, robotWidth, robotLength):
    vx = 0
    vy = distance(vec1, vec2) / time
    a = robotWidth / 2
    b = robotLength / 2
    theta1 = np.arctan2(vec1[3], vec1[2])
    theta2 = np.arctan2(vec2[3], vec2[2])
    omega = (theta2 - theta1) / time

    fr = round(vy - vx + omega * (a + b), 3)
    fl = round(vy + vx - omega * (a + b), 3)
    rl = round(vy - vx - omega * (a + b), 3)
    rr = round(vy + vx + omega * (a + b), 3)
    return fl, fr, rl, rr


def distance(point1, point2):
    return np.sqrt((point2[0] - point1[0]) ** 2 + (point2[1] - point1[1]) ** 2)


def rotsToMeters(rotations):
    return rotations * 0.1


def getWheelPower(desired_mps, index):
    if abs(desired_mps) < 0.01:
        return 0.0

    # Apply a much larger scaling factor to get reasonable percentages
    scaling_factor = 100
    speed = desired_mps * scaling_factor

    # Return as a percentage between -100 and 100
    if speed > 0:
        return min(100.0, speed)
    else:
        return max(-100.0, speed)
