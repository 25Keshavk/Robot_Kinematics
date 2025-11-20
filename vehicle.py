import configparser
import math_utils
import config_reader


class Vehicle:
    CONFIG_FILE = "./config/robot_settings.ini"

    def __init__(self):
        self.config = configparser.ConfigParser()
        self.config.read(self.CONFIG_FILE)

        self.unitPerDot = float(
            self.config.get(
                "FLOAT",
                "LINE_SEGMENT_DENSITY"))
        self.degPerDot = float(self.config.get("FLOAT", "ARC_ANGLE_DENSITY"))
        self.turnDegPerDot = float(
            self.config.get(
                "FLOAT", "TURN_ANGLE_DENSITY"))
        self.delay = float(self.config.get("FLOAT", "CONTROL_INTERVAL"))
        self.robotWidth = float(self.config.get("FLOAT", "ROBOT_WIDTH"))
        self.robotLength = float(self.config.get("FLOAT", "ROBOT_LENGTH"))
        self.ptsFile = self.config.get("STRING", "PATH_FILE")
        self.spline = self.config.get("STRING", "USE_SPLINE")
        self.drive = self.config.get("STRING", "DRIVE_TYPE")

        self.points, self.sequences = config_reader.read_path(self.ptsFile)
        self.pltPoints = self._calculate_trajectory()

    def _calculate_trajectory(self):
        if self.spline == "y":
            return math_utils.computeSplinePoints(self.points, self.unitPerDot)
        else:
            return math_utils.computePltPoints(
                self.points,
                self.sequences,
                self.unitPerDot,
                self.degPerDot,
                self.drive,
                self.turnDegPerDot
            )

    def calculate_wheel_speeds(self, current_point, next_point):
        if self.drive == "tank":
            return math_utils.calculate_tank_wheel_speed(
                current_point,
                next_point,
                self.delay,
                self.robotWidth,
                self.robotLength
            )
        else:  # mecanum
            return math_utils.calculate_mecanum_wheel_speed(
                current_point,
                next_point,
                self.delay,
                self.robotWidth,
                self.robotLength
            )
