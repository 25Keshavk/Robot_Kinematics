
import sys
import numpy as np
import matplotlib.pyplot as plt

LINK_LENGTHS = (10, 10, 10)

def read_moves(file_path):
    moves = []
    with open(file_path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if ',' in line:
                parts = line.split(',')
            else:
                parts = line.split()
            if len(parts) < 3:
                continue
            try:
                angles = [float(x) for x in parts[:3]]
                moves.append(angles)
            except Exception:
                continue
    return moves

def forward_kinematics(angles, link_lengths=LINK_LENGTHS):
    theta_base, theta_shoulder, theta_elbow = np.radians(angles)
    L1, L2, L3 = link_lengths

    p0 = np.array([0, 0, 0])
    p1 = np.array([L1, 0, 0])
    p2 = np.array([L1 + L2 * np.cos(theta_shoulder), 0, L2 * np.sin(theta_shoulder)])
    p3 = np.array([
        L1 + L2 * np.cos(theta_shoulder) + L3 * np.cos(theta_shoulder + theta_elbow),
        0,
        L2 * np.sin(theta_shoulder) + L3 * np.sin(theta_shoulder + theta_elbow)
    ])

    rot = np.array([
        [np.cos(theta_base), -np.sin(theta_base)],
        [np.sin(theta_base),  np.cos(theta_base)]
    ])

    def rotate_point(p):
        xy = np.dot(rot, p[:2])
        return np.array([xy[0], xy[1], p[2]])

    return [p0, rotate_point(p1), rotate_point(p2), rotate_point(p3)]

def plot_arm(positions, ax_top, ax_side):
    xs = [p[0] for p in positions]
    ys = [p[1] for p in positions]
    zs = [p[2] for p in positions]

    ax_top.clear()
    ax_top.plot(xs, ys, marker='o', linestyle='-')
    ax_top.set_title('Top View')
    ax_top.set_xlabel('X')
    ax_top.set_ylabel('Y')
    ax_top.set_aspect('equal')
    ax_top.set_xlim(-35, 35)
    ax_top.set_ylim(-35, 35)

    ax_side.clear()
    ax_side.plot(xs, zs, marker='o', linestyle='-')
    ax_side.set_title('Side View')
    ax_side.set_xlabel('X')
    ax_side.set_ylabel('Z')
    ax_side.set_aspect('equal')
    ax_side.set_xlim(-35, 35)
    ax_side.set_ylim(-35, 35)

def main():
    if len(sys.argv) < 2:
        print('Usage: python simulator.py <moves_file>')
        return

    moves_file = sys.argv[1]
    moves = read_moves(moves_file)
    if not moves:
        print('No valid moves found in file.')
        return

    plt.ion()
    fig, (ax_top, ax_side) = plt.subplots(1, 2, figsize=(12, 6))

    for angles in moves:
        print(f"Executing move: Base={angles[0]:.1f}°, Shoulder={angles[1]:.1f}°, Elbow={angles[2]:.1f}°")
        fig.suptitle(f"Current Move: Base: {angles[0]:.1f}°, Shoulder: {angles[1]:.1f}°, Elbow: {angles[2]:.1f}°")
        positions = forward_kinematics(angles)
        plot_arm(positions, ax_top, ax_side)
        plt.draw()
        plt.pause(1)

    plt.ioff()
    plt.show()

if __name__ == '__main__':
    main()
