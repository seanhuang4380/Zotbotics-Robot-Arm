"""Calculates inverse kinematics and movement path from coordinates. 
    Sends joint commands to ESP32, recalibrating based on feedback from encoders"""

def initialize_robot() -> None:
    establish_robot_configuration()
    establish_joint_limits()
    move_to_home_position()

def calculate_inverse_kinematics(target_position) -> dict:
    calculate_required_joint_angles()
    check_joint_limits()
    return joint_angles

def plan_trajectory(start_position, target_position):
    calculate_movement_path()
    check_for_collisions()
    return trajectory

def execute_movement(trajectory):
    """Sends join commands to ESP32, then waits for feedback. 
        If needed, recalculates path and updates trajectory."""
    send_joint_commands()