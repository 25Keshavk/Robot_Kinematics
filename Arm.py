import utils


class Joint:
    def __init__(self, origin, axis):
        self.w = axis
        self.q = origin


class Arm:
    #use 4th dim as offset
    M = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0.35], [0, 0, 0, 1]]

    jointslist = [
        Joint([0, 0, 0.08], [0, 0, 1]),
        Joint([0, 0, 0], [1, 0, 0]),
        Joint([0, 0, 0.105], [0, 1, 0]),
        Joint([0, 0, 0.060], [0, 1, 0]),
        Joint([0, 0, 0.100], [0, 0, 0])
    ]

    #convert to deg
    thetas = [0, 0, 91, 0, 0]
    def getTransform(self):
        return utils.computeTransform(self.M, self.jointslist, self.thetas)

    def zero(self):
        """Reset the arm to its default state."""
        self.thetas = [0, 0, 91, 0, 0]
        print("Arm reset to zero state.")

    def moveToAngles(self, base, shoulder, elbow):
        """Move the arm to the specified base, shoulder, and elbow angles."""
        self.thetas[0] = base
        self.thetas[1] = shoulder
        self.thetas[2] = elbow
        print(f"Moving to angles: Base {base}, Shoulder {shoulder}, Elbow {elbow}")
        print("Current transform:", self.getTransform())


if __name__ == "__main__":
    a = Arm()
    print(a.getTransform())
