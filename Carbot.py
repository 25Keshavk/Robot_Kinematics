import configparser
import os
from simulations.utils import computePltPoints
from simulations import parse


class Carbot:

    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    CONFIG_FILE = os.path.join(BASE_DIR, "sim", "config", "carbotstats.txt")
    CONFIG_KEYS = [
        "LINE_SPACE",
        "DEG_TURN_GAP",
        "DEG_ARC_GAP",
        "SEC_LOOP",
        "WIDTH",
        "LENGTH",
        "PATH_FILE"
    ]

    parser = configparser.ConfigParser()
    
    try:
        parser.read(CONFIG_FILE)
        
        distancePerDot = float(parser.get("FLOAT", CONFIG_KEYS[0]))
        rotateDegPerDot = float(parser.get("FLOAT", CONFIG_KEYS[1]))
        arcDegPerDot = float(parser.get("FLOAT", CONFIG_KEYS[2]))
        timeDelay = float(parser.get("FLOAT", CONFIG_KEYS[3]))
        robotWidth = float(parser.get("FLOAT", CONFIG_KEYS[4]))
        robotLength = float(parser.get("FLOAT", CONFIG_KEYS[5]))
        pathFile = os.path.join(
            BASE_DIR, "sim", "config", parser.get("STRING", CONFIG_KEYS[6])
        )
        drive = "tank"  # Default drive type
        coords, seqList = parse.getPts(pathFile)
        pltPoints = computePltPoints(
            coords, seqList, distancePerDot, arcDegPerDot, drive, rotateDegPerDot
        )
    except configparser.Error as e:
        print(f"Error reading config file '{CONFIG_FILE}': {str(e)}")
        # Set default values as a fallback
        distancePerDot = 1.0
        rotateDegPerDot = 10.0
        arcDegPerDot = 10.0
        timeDelay = 1.0
        robotWidth = 10.0
        robotLength = 20.0
        pathFile = os.path.join(BASE_DIR, "sim", "config", "path.txt")
        drive = "tank"
        coords, seqList = parse.getPts(pathFile)
        pltPoints = computePltPoints(
            coords, seqList, distancePerDot, arcDegPerDot, drive, rotateDegPerDot
        )
  
