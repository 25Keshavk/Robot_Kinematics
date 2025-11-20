import time
import numpy as np
import os
import math
import sys
from simulations.Carbot import Carbot
from simulations.utils import computeWheelSpeed, nexti
from simulations import parse
import matplotlib.pyplot as plt

ON_PI = False
try:
    import RPi.GPIO as GPIO
    
    from mecanum_pi_by_wheel_encodeSpeed import (
        fl, fr, rl, rr,  
        stop_car, go_ahead, go_back, shift_left, shift_right, 
        turn_left, turn_right, destroy
    )
    ON_PI = True
except ImportError:
    print("RPi.GPIO not found. Running in simulation mode only.")
    class DummyWheel:
        def __init__(self, name):
            self.name = name
        def move(self, power):
            pass
        def brake(self):
            pass
    
    fl = DummyWheel("fl")
    fr = DummyWheel("fr")
    rl = DummyWheel("rl")
    rr = DummyWheel("rr")
    
    def stop_car():
        print("[SIM] Stopping car")
    
    def go_ahead(power, forSecs):
        print(f"[SIM] Going ahead at {power}% power for {forSecs} seconds")
    
    def go_back(power, forSecs):
        print(f"[SIM] Going back at {power}% power for {forSecs} seconds")
    
    def shift_left(power, forSecs):
        print(f"[SIM] Shifting left at {power}% power for {forSecs} seconds")
    
    def shift_right(power, forSecs):
        print(f"[SIM] Shifting right at {power}% power for {forSecs} seconds")
    
    def turn_left(power, forSecs):
        print(f"[SIM] Turning left at {power}% power for {forSecs} seconds")
    
    def turn_right(power, forSecs):
        print(f"[SIM] Turning right at {power}% power for {forSecs} seconds")
    
    def destroy():
        print("[SIM] Cleaning up GPIO")

MAX_POWER = 80
DEFAULT_DELAY = 0.1

class PathFollower:
    def __init__(self, path_file=None, simulate_only=False):
        self.carbot = Carbot()
        
        if path_file:
            self.carbot.pathFile = path_file
            self.carbot.coords, self.carbot.seqList = parse.getPts(path_file)
            self.carbot.pltPoints = self.compute_path_points()
        
        self.simulate_only = simulate_only
        
        self.setup_visualization()
    
    def compute_path_points(self):
        return self.carbot.pltPoints
    
    def setup_visualization(self):
        plt.ion()
        self.fig, self.axd = plt.subplot_mosaic(
            [
                ["left", "left", "upper middle", "upper right"],
                ["left", "left", "lower middle", "lower right"],
            ],
            figsize=(8, 4),
            layout="constrained",
        )
        min_x = min(self.carbot.pltPoints, key=lambda x: x[0])[0]
        max_x = max(self.carbot.pltPoints, key=lambda x: x[0])[0]
        min_y = min(self.carbot.pltPoints, key=lambda x: x[1])[1]
        max_y = max(self.carbot.pltPoints, key=lambda x: x[1])[1]
        
        self.axd["left"].set(
            xlim=[min_x - 1, max_x + 1], 
            ylim=[min_y - 1, max_y + 1]
        )
        self.fig.suptitle("Robot Path Follower")
        plt.style.use("_mpl-gallery-nogrid")
        self.wheelName = ["fl", "fr", "rl", "rr"]
        
        self.maxSpeed = self.carbot.distancePerDot / self.carbot.timeDelay
    
    def map_wheel_speeds_to_power(self, wheel_speeds):
        powers = []
        for speed in wheel_speeds:
            power = int((speed / self.maxSpeed) * MAX_POWER)
            power = max(-MAX_POWER, min(MAX_POWER, power))
            powers.append(power)
        
        return tuple(powers)
    
    def control_wheels_directly(self, powers):
        fl_power, fr_power, rl_power, rr_power = powers
        
        fl.move(fl_power)
        fr.move(fr_power)
        rl.move(rl_power)
        rr.move(rr_power)
    
    def visualize_step(self, idx, wheel_speeds):
        color = plt.cm.viridis(self.carbot.pltPoints[idx][2])
        
        self.axd["left"].quiver(
            self.carbot.pltPoints[idx][0],
            self.carbot.pltPoints[idx][1],
            self.carbot.pltPoints[idx][2],
            self.carbot.pltPoints[idx][3],
            color=color,
        )
        
        self.plot_wheels(self.axd, self.wheelName, wheel_speeds, self.maxSpeed)
        plt.pause(0.01)
    
    def plot_wheels(self, axd, wheelName, wheelSpeed, maxSpeed, radius=1):
        for idx, k in enumerate(axd):
            if idx > 0:
                ang = self.valmap(wheelSpeed[idx - 1], -maxSpeed, maxSpeed, np.pi, 0)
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
                    f"{wheelSpeed[idx - 1]:.2f}", (0.8, 0.5), 
                    xycoords="axes fraction",
                    va="center"
                )
                
                power = int((wheelSpeed[idx - 1] / maxSpeed) * MAX_POWER)
                axd[k].annotate(
                    f"PWR: {power}", (0.5, 0.8),
                    xycoords="axes fraction",
                    va="center",
                )
    
    def valmap(self, value, istart, istop, ostart, ostop):
        return ostart + (ostop - ostart) * ((value - istart) / (istop - istart))
    
    def compute_arc_wheel_speeds(self, point1, point2, time_delay):
        dx = point2[0] - point1[0]
        dy = point2[1] - point1[1]
        distance = np.sqrt(dx**2 + dy**2)
        
        forward_speed = distance / time_delay
        
        current_heading = np.arctan2(point1[3], point1[2])
        target_angle = np.arctan2(dy, dx)
        angle_diff = target_angle - current_heading
        
        if angle_diff > np.pi:
            angle_diff -= 2 * np.pi
        elif angle_diff < -np.pi:
            angle_diff += 2 * np.pi
            
        forward_ratio = np.cos(angle_diff) 
        sideways_ratio = np.sin(angle_diff)
        
        side_factor = abs(sideways_ratio) * 0.8
        
        if sideways_ratio > 0:
            fl = forward_speed * (forward_ratio + side_factor)
            fr = forward_speed * (forward_ratio - side_factor)
            rl = forward_speed * (forward_ratio - side_factor)
            rr = forward_speed * (forward_ratio + side_factor)
        else:
            fl = forward_speed * (forward_ratio - side_factor)
            fr = forward_speed * (forward_ratio + side_factor)
            rl = forward_speed * (forward_ratio + side_factor)
            rr = forward_speed * (forward_ratio - side_factor)
            
        return round(fl, 3), round(fr, 3), round(rl, 3), round(rr, 3)
    
    def follow_path(self):
        try:
            sequence_types = self.carbot.seqList
            
            for i in range(len(self.carbot.pltPoints) - 1):
                next_i = nexti(i, len(self.carbot.pltPoints))
                print(f"Moving to point {i+1} of {len(self.carbot.pltPoints)}")
                
                is_arc = False
                if i < len(sequence_types):
                    is_arc = "arc" in sequence_types[i]
                
                if is_arc:
                    print(f"Following arc segment with smooth motion")
                    wheel_speeds = self.compute_arc_wheel_speeds(
                        self.carbot.pltPoints[i],
                        self.carbot.pltPoints[next_i],
                        self.carbot.timeDelay
                    )
                else:
                    print(f"Following line segment")
                    wheel_speeds = computeWheelSpeed(
                        self.carbot.pltPoints[i],
                        self.carbot.pltPoints[next_i],
                        self.carbot.timeDelay,
                        self.carbot.robotWidth,
                        self.carbot.robotLength,
                    )
                
                powers = self.map_wheel_speeds_to_power(wheel_speeds)
                
                self.visualize_step(i, wheel_speeds)
                
                if not self.simulate_only and ON_PI:
                    self.control_wheels_directly(powers)
                    time.sleep(self.carbot.timeDelay)
                else:
                    time.sleep(0.1)
                    print(f"[SIM] Moving wheels at powers: FL={powers[0]}%, FR={powers[1]}%, RL={powers[2]}%, RR={powers[3]}%")
            
            if not self.simulate_only and ON_PI:
                stop_car()
            else:
                print("[SIM] Path complete, robot would stop here")
                
            print("Path following completed!")
            plt.ioff()
            plt.show()
            
        except KeyboardInterrupt:
            print("Path following interrupted!")
            if not self.simulate_only:
                stop_car()
            plt.close()
        except Exception as e:
            print(f"Error following path: {str(e)}")
            if not self.simulate_only:
                stop_car()
            plt.close()
    
    def cleanup(self):
        if not self.simulate_only and ON_PI:
            destroy()
        plt.close('all')


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Follow a path with a mecanum robot')
    parser.add_argument('--path', type=str, help='Path to the path.txt file')
    parser.add_argument('--simulate', action='store_true', help='Simulation only, no robot movement')
    args = parser.parse_args()
    
    try:
        follower = PathFollower(
            path_file=args.path,
            simulate_only=args.simulate
        )
        
        follower.follow_path()
        
        input("Press Enter to exit...")
    
    except KeyboardInterrupt:
        print("Program interrupted by user")
    finally:
        if 'follower' in locals():
            follower.cleanup()
