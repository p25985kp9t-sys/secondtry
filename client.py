import asyncio
import websockets
import json
import io
import pyautogui
from PIL import ImageGrab
import random

# Disable PyAutoGUI delays for low latency
pyautogui.PAUSE = 0.001
pyautogui.FAILSAFE = False

# CONFIGURATION VARIABLES
SERVER_HOST = "localhost"  # Change to your Cloud Server IP for global use
SERVER_PORT = "8080"       # Change to 443 if using a secure domain setup

# Generate the 2-digit code natively
SESSION_CODE = str(random.randint(10, 99))

async def transmit_screen(websocket):
    """Captures desktop images and sends them as raw bytes over the socket."""
    while True:
        try:
            # Take screenshot and scale down quality to maximize transmission speed
            screen = ImageGrab.grab()
            img_byte_arr = io.BytesIO()
            screen.save(img_byte_arr, format='JPEG', quality=35)
            binary_data = img_byte_arr.getvalue()
            
            await websocket.send(binary_data)
        except Exception:
            break
        await asyncio.sleep(0.05)  # Targets roughly 20 frames per second

async def receive_inputs(websocket):
    """Listens for JSON string inputs sent from the Chrome browser."""
    screen_w, screen_h = pyautogui.size()
    
    async for message in websocket:
        try:
            data = json.loads(message)
            action = data.get("action")
            
            if action == "mousemove":
                # Scale relative decimal positions (0.0 - 1.0) back to real pixel values
                target_x = int(data["x"] * screen_w)
                target_y = int(data["y"] * screen_h)
                pyautogui.moveTo(target_x, target_y)
                
            elif action == "click":
                pyautogui.click()
                
            elif action == "keypress":
                key = data.get("key")
                if len(key) == 1:
                    pyautogui.write(key)
                else:
                    pyautogui.press(key.lower())
        except Exception:
            pass

async def main():
    # Build standard connection URI string
    uri = f"ws://{SERVER_HOST}:{SERVER_PORT}/ws/client?code={SESSION_CODE}"
    
    print(f"\n======================================")
    print(f" SHARE THIS 2-DIGIT CODE: {SESSION_CODE} ")
    print(f"======================================\n")
    print("Connecting to central routing infrastructure...")
    
    async with websockets.connect(uri) as websocket:
        print("Connected! Waiting for Chrome controller input streams...")
        # Run screen recording and command input tracking concurrently
        await asyncio.gather(transmit_screen(websocket), receive_inputs(websocket))

if __name__ == "__main__":
    asyncio.run(main())
