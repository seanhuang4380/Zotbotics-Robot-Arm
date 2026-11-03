1. Initialize Camera and ESP32
Perception
2. Capture Image, detect the box, and classify
Calculation (python)
3. If detection is successful, calculate physical coords of the box
4. determine the destination
ESP32
5. pickup the box and drop it at the destination, reading feedback and handling errors from encoders as needed
6. direct arm to conveyor belt