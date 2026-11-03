from PIL import Image
"""
Captures an image, draws Bounding Boxes, then classifies the image
"""

def init_camera() -> None:
    connect_to_camera()
    configurate() # resolution, frame rate

def detect_object(image: Image) -> dict:
    locate_boxe()
    draw_boundary_box()
    return detected_object

def classify_object(object) -> int:
    """uses color thresholding to classify objects. (May switch to ML later) 
        returns label as int"""
    determine_color()
    return color

def estimate_position(object) -> dict:
    calculate_object_center()
    convert_pixel_to_world()
    return position

def get_object_information() -> dict:
    """Takes a picture with camera and returns {"color": int, "position": (,,)} """
    image = capture_image()
    object = detect_object(image)

    color = classify_object(object)
    position = estimate_position(object)
    object_information = {"color": color, "position": position}

    return object_information 
