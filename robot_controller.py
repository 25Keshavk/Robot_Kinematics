import time
try:
    import busio
    from adafruit_pca9685 import PCA9685
    import RPi.GPIO as GPIO
    HARDWARE_AVAILABLE = True
except ImportError:
    print("Hardware libraries not available - running in simulation mode only")
    HARDWARE_AVAILABLE = False

import math_utils
from vehicle import Vehicle

# Create vehicle instance from the simulator
vehicle = Vehicle()

# Hardware setup - only execute if running on hardware with the required
# libraries
if HARDWARE_AVAILABLE:
    # Set up Raspberry Pi GPIO pins
    SCL = 3
    SDA = 2

    # adafruit forces GPIO.setmode(GPIO.BCM)
    GPIO.setmode(GPIO.BCM)

    # I2C for PCS9685 and Gyro
    # Create i2c bus interface to access PCA9685
    i2c = busio.I2C(SCL, SDA)
    pca = PCA9685(i2c)
    pca.frequency = 1000  # set pwm clock in Hz

    # Motor pin definitions
    # Front controller, PCA channel
    ENAFR = 0
    IN1FR = 1
    IN2FR = 2

    IN3FL = 5
    IN4FL = 6
    ENBFL = 4

    # Rear controller, PCA channel
    ENARR = 8
    IN1RR = 9
    IN2RR = 10

    IN3RL = 13
    IN4RL = 14
    ENBRL = 12

    # Encoders, GPIO.board pin
    S1FR = 17  # pin 11
    S2FR = 27  # pin 13
    S1FL = 22  # pin 15
    S2FL = 23  # pin 16
    S1RR = 5   # pin 29
    S2RR = 6   # pin 31
    S1RL = 19  # pin 35
    S2RL = 26  # pin 37

    # Set up pins for ENA and ENB
    PWMOEN = 16
    GPIO.setup(PWMOEN, GPIO.OUT)
    GPIO.output(PWMOEN, 0)  # enable output

    # Set up encoder pins
    encoderPins = [S1FR, S2FR, S1FL, S2FL, S1RR, S2RR, S1RL, S2RL]
    for pin in encoderPins:
        GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)

# Initialize encoder counts (used even in simulation mode for consistency)
encFR = 0
encFL = 0
encRR = 0
encRL = 0

# Reduce wheel speeds by half to lower power consumption and battery drain
SPEED_MULTIPLIER = 0.5

# PID controller
pid_controllers = {
    "FL": math_utils.initPIDController(vehicle.delay),
    "FR": math_utils.initPIDController(vehicle.delay),
    "RL": math_utils.initPIDController(vehicle.delay),
    "RR": math_utils.initPIDController(vehicle.delay)
}


def set_direction(wheel, direction):
    """Set the direction of a wheel (forward or backward)"""
    if not HARDWARE_AVAILABLE:
        return

    if wheel == "FR":
        if direction == "forward":
            pca.channels[IN1FR].duty_cycle = 0
            pca.channels[IN2FR].duty_cycle = 0xffff
        else:
            pca.channels[IN1FR].duty_cycle = 0xffff
            pca.channels[IN2FR].duty_cycle = 0
    elif wheel == "FL":
        if direction == "forward":
            pca.channels[IN3FL].duty_cycle = 0
            pca.channels[IN4FL].duty_cycle = 0xffff
        else:
            pca.channels[IN3FL].duty_cycle = 0xffff
            pca.channels[IN4FL].duty_cycle = 0
    elif wheel == "RR":
        if direction == "forward":
            pca.channels[IN1RR].duty_cycle = 0
            pca.channels[IN2RR].duty_cycle = 0xffff
        else:
            pca.channels[IN1RR].duty_cycle = 0xffff
            pca.channels[IN2RR].duty_cycle = 0
    elif wheel == "RL":
        if direction == "forward":
            pca.channels[IN3RL].duty_cycle = 0
            pca.channels[IN4RL].duty_cycle = 0xffff
        else:
            pca.channels[IN3RL].duty_cycle = 0xffff
            pca.channels[IN4RL].duty_cycle = 0


def set_speed(wheel, speed):
    """Set the speed of a wheel (0-100%)"""
    if not HARDWARE_AVAILABLE:
        return

    # Apply the speed multiplier
    speed = speed * SPEED_MULTIPLIER

    # Convert speed to 16-bit value (0-65535)
    duty_cycle = int(abs(speed) * 65535 / 100)

    if wheel == "FR":
        pca.channels[ENAFR].duty_cycle = duty_cycle
    elif wheel == "FL":
        pca.channels[ENBFL].duty_cycle = duty_cycle
    elif wheel == "RR":
        pca.channels[ENARR].duty_cycle = duty_cycle
    elif wheel == "RL":
        pca.channels[ENBRL].duty_cycle = duty_cycle


def read_encoders():
    """Read all encoders and update counts"""
    global encFR, encFL, encRR, encRL

    if not HARDWARE_AVAILABLE:
        # In simulation mode, just return current values
        return encFR, encFL, encRR, encRL

    return encFR, encFL, encRR, encRL


def stop_all():
    """Stop all motors"""
    wheels = ["FR", "FL", "RR", "RL"]
    for wheel in wheels:
        set_speed(wheel, 0)


def send_wheel_speeds(wheel_speeds):
    """
    Send wheel speeds to the physical robot
    wheel_speeds is a tuple of (fl, fr, rl, rr) speeds
    """
    fl_speed, fr_speed, rl_speed, rr_speed = wheel_speeds

    # Convert calculated speeds to motor commands
    # First determine direction
    fl_dir = "forward" if fl_speed >= 0 else "backward"
    fr_dir = "forward" if fr_speed >= 0 else "backward"
    rl_dir = "forward" if rl_speed >= 0 else "backward"
    rr_dir = "forward" if rr_speed >= 0 else "backward"

    # Set directions
    set_direction("FL", fl_dir)
    set_direction("FR", fr_dir)
    set_direction("RL", rl_dir)
    set_direction("RR", rr_dir)

    # Apply power using math_utils.getWheelPower
    fl_power = abs(math_utils.getWheelPower(fl_speed, 0))
    fr_power = abs(math_utils.getWheelPower(fr_speed, 1))
    rl_power = abs(math_utils.getWheelPower(rl_speed, 2))
    rr_power = abs(math_utils.getWheelPower(rr_speed, 3))

    # Set speeds
    set_speed("FL", fl_power)
    set_speed("FR", fr_power)
    set_speed("RL", rl_power)
    set_speed("RR", rr_power)

    # Read encoders for feedback
    return read_encoders()


def run_path():
    """Run the robot along the defined path"""
    print("Starting robot on path...")
    for i in range(len(vehicle.pltPoints) - 1):
        next_i = math_utils.nexti(i, len(vehicle.pltPoints))

        if vehicle.drive == "tank":
            wheel_speeds = math_utils.computeTankWheelSpeed(
                vehicle.pltPoints[i],
                vehicle.pltPoints[next_i],
                vehicle.delay,
                vehicle.robotWidth,
                vehicle.robotLength
            )
        else:  # mecanum
            wheel_speeds = math_utils.computeWheelSpeed(
                vehicle.pltPoints[i],
                vehicle.pltPoints[next_i],
                vehicle.delay,
                vehicle.robotWidth,
                vehicle.robotLength
            )

        # Send wheel speeds to the robot
        send_wheel_speeds(wheel_speeds)

        # Wait for the control interval
        time.sleep(vehicle.delay)

    # Stop at the end of the path
    stop_all()
    print("Path complete")


def cleanup():
    """Clean up GPIO and stop motors"""
    stop_all()
    if HARDWARE_AVAILABLE:
        GPIO.output(PWMOEN, 1)  # disable outputs of PCA9685
        GPIO.cleanup()
    print("Robot shutdown complete")


if __name__ == "__main__":
    try:
        # Run the robot along the path
        run_path()
    except KeyboardInterrupt:
        # Handle Ctrl+C
        print("Program interrupted by user")
    finally:
        # Clean up properly
        cleanup()
