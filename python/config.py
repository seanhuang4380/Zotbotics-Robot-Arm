"""Physical constants for the arm. All values are PLACEHOLDERS until the arm is built and measured.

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

# Gripper pitch from horizontal (degrees). IK prefers -90 (straight down) and tilts toward this
# limit only when a target is out of reach. Check finger/box clearance before making it flatter.
FLATTEST_PITCH = -60.0

JOINT_ORDER =["base", "shoulder", "elbow", "wrist_pitch", "wrist_roll"]

# (min, max) in degrees, in the joint convention above. Base servo is 270 deg, all others 180 deg;
# each span must match how that servo is physically mounted. Set the servo's center at the midpoint.
JOINT_LIMITS = {
    "base": (-135.0, 135.0),
    "shoulder": (-10.0, 170.0),
    "elbow": (-170.0, 10.0),
    "wrist_pitch": (-140.0, 40.0),
    "wrist_roll": (-90.0, 90.0),
}
