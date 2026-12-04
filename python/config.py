"""Physical constants for the arm. values are placeholders.

Frame: origin on the table directly under the base rotation axis. +X forward, +Z up (mm).
Joint zero positions (degrees, positive = counterclockwise viewed from the arm's left side / from above for base):
    base         0 = arm pointing along +X
    shoulder     0 = upper arm horizontal, positive raises it
    elbow        0 = forearm in line with upper arm
    wrist_pitch  0 = gripper in line with forearm
    wrist_roll   0 = gripper fingers' neutral orientation
"""

# Link lengths (mm)
BASE_HEIGHT = 100.0       # table -> shoulder axis
UPPER_ARM_LENGTH = 150.0  # shoulder axis -> elbow axis
FOREARM_LENGTH = 150.0    # elbow axis -> wrist pitch axis
GRIPPER_LENGTH = 130.0    # wrist pitch axis -> grasp point between the fingers

# Gripper pitch from horizontal (degrees). IK defaults to -90 (straight down); tilts toward this
# limit only when a target is out of reach
FLATTEST_PITCH = -60.0

JOINT_ORDER =["base", "shoulder", "elbow", "wrist_pitch", "wrist_roll"]

# (min, max) in degrees, in the joint convention above. Base servo is 270 deg, all others 180 deg;
# Set the servo's center at the midpoint.
# The midpoints must match centerDeg in esp32/include/config.h.
JOINT_LIMITS = {
    "base": (-135.0, 135.0),
    "shoulder": (-10.0, 170.0),
    "elbow": (-170.0, 10.0),
    "wrist_pitch": (-140.0, 40.0),
    "wrist_roll": (-90.0, 90.0),
}

# Motion
HOME_ANGLES = [0.0, 90.0, -90.0, -90.0, 0.0]  # upper arm vertical, forearm forward, gripper down
MAX_JOINT_SPEED = 60.0  # deg/s, fastest joint speed 
CONTROL_RATE_HZ = 50    # trajectory points sent to the ESP32 per second

# Gripper servo angles (degrees, plain servo angle)
GRIPPER_OPEN = 30.0
GRIPPER_CLOSED = 120.0
GRIPPER_WAIT = 0.5  # s to let the gripper finish opening/closing

# Pick and place (mm)
APPROACH_HEIGHT = 60.0  # hover this far above the box before descending onto it
BIN_POSITIONS = {       # color label -> grasp point when releasing over that bin
    0: (0.0, 220.0, 80.0),
    1: (0.0, -220.0, 80.0),
    2: (-100.0, 200.0, 80.0),
}

# Camera
LOOK_ANGLES = [0.0, 90.0, -90.0, -90.0, 0.0]  # joint angles for taking a picture
CAMERA_INDEX = 0

# Color label -> HSV (low, high) ranges. OpenCV hue runs 0-179; red wraps around 0, so it needs two ranges.
COLOR_RANGES = [
    [((0, 120, 70), (10, 255, 255)), ((170, 120, 70), (179, 255, 255))],  # 0 red
    [((40, 80, 70), (80, 255, 255))],                                     # 1 green
    [((100, 120, 70), (130, 255, 255))],                                  # 2 blue
]
MIN_BOX_AREA = 500  # px; smaller blobs are ignored as noise

# Pixel -> table calibration, taken with the arm at LOOK_ANGLES: a box's pixel center (u, v) at
# 4 spots, and where each spot is on the table (x, y) in mm.
CAMERA_PIXEL_POINTS = [(0, 0), (640, 0), (640, 480), (0, 480)]
CAMERA_TABLE_POINTS = [(300, 120), (300, -120), (120, -120), (120, 120)]
BOX_GRASP_HEIGHT = 30.0  # mm above the table where the gripper closes on a box

# Serial link to the ESP32
SERIAL_PORT = "COM3"
BAUD_RATE = 115200
