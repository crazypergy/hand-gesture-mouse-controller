# Test pyautogui
# Import pyautogui
import pyautogui

#--Settings--
# Turn off the corner fail-safe feature
pyautogui.FAILSAFE = False

# --Screen Size--
# Get the screen width and height with pyautogui.size()
screen_width, screen_height = pyautogui.size()
# Print the screen size
print(f"Screen size: {screen_width}x{screen_height}")

# -- Move the mouse to the center of the screen --
# Work out center coordinates (half the width, half the height)
center_x = screen_width // 2
center_y = screen_height // 2
pyautogui.moveTo(center_x, center_y)

# -- Confirm the mouse position --
 #Print the current mouse position
current_mouse_x, current_mouse_y = pyautogui.position()

#Should match the center coordinates
print(f"Current mouse position: {current_mouse_x}, {current_mouse_y}")