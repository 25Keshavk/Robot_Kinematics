import math
import numpy as np


def compute_distance(point1, point2):
    x1, y1 = point1
    x2, y2 = point2
    return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)


def compute_angle(point1, point2):
    x1, y1 = point1
    x2, y2 = point2
    return math.atan2(y2 - y1, x2 - x1)


def vector_add(vec1, vec2):
    return (vec1[0] + vec2[0], vec1[1] + vec2[1])


def vector_sub(vec1, vec2):
    return (vec1[0] - vec2[0], vec1[1] - vec2[1])


def scale_vector(vec, scalar):
    return (vec[0] * scalar, vec[1] * scalar)


def normalize_vector(vec):
    magnitude = math.sqrt(vec[0]**2 + vec[1]**2)
    if magnitude == 0:
        raise ValueError("Cannot normalize a zero-length vector")
    return (vec[0] / magnitude, vec[1] / magnitude)


def skew(w):
    return np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])


def expm(w_hat, theta):
    return np.eye(3) + np.sin(theta) * w_hat + (1 - np.cos(theta)) * np.dot(w_hat, w_hat)


def poe(w, q, theta):
    w_hat = skew(w)
    exp_w_theta = expm(w_hat, theta)
    v = np.cross(-np.array(w), q)
    p = np.dot(
        np.eye(3) * theta
        + (1 - np.cos(theta)) * skew(w)
        + (theta - np.sin(theta)) * np.dot(skew(w), skew(w)),
        v
    )
    return np.vstack(
        (np.hstack((exp_w_theta, p.reshape(3, 1))), np.array([0, 0, 0, 1]))
    )


def computeTransform(M, joints, thetas):
    for i in range(len(thetas)):
        thetas[i] = np.deg2rad(thetas[i])

    transforms = []
    for i in range(len(joints)):
        j = joints[i]
        T = poe(j.w, j.q, thetas[i])
        transforms.append(T)

    T_s_endEffector = transforms[0]
    for i in range(len(transforms) - 1):
        T_s_endEffector = np.dot(T_s_endEffector, transforms[i + 1])

    return np.dot(T_s_endEffector, M)


def ske():
    print("Executing utility function 'ske' from utils module.")


if __name__ == "__main__":
    pt1 = (0, 0)
    pt2 = (3, 4)
    print("Distance between", pt1, "and", pt2, "=", compute_distance(pt1, pt2))
    print("Angle from", pt1, "to", pt2, "=", compute_angle(pt1, pt2))
    ske()
