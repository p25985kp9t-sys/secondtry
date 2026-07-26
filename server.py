import asyncio
import random
from websockets.server import serve
import json

# Active sessions storage: { "42": { "client": socket, "browser": socket } }
sessions = {}

async def handle_connection(websocket, path):
    # Parse the path (e.g., /ws/client?code=57 or /ws/browser?code=57)
    try:
        endpoint, query = path.split("?")
        code = query.split("=")[1]
    except Exception:
        await websocket.close()
        return

    # Initialize session tracking dictionary if it doesn't exist
    if code not in sessions:
        sessions[code] = {"client": None, "browser": None}

    if "client" in endpoint:
        sessions[code]["client"] = websocket
        print(f"[SERVER] Client connected with Code: {code}")
    elif "browser" in endpoint:
        sessions[code]["browser"] = websocket
        print(f"[SERVER] Browser connected with Code: {code}")

    try:
        # Listen for messages continuously from this specific connection
        async for message in websocket:
            # If the message is coming from the client, relay it to the browser
            if websocket == sessions[code]["client"]:
                if sessions[code]["browser"]:
                    await sessions[code]["browser"].send(message)
            
            # If the message is coming from the browser, relay it to the client
            elif websocket == sessions[code]["browser"]:
                if sessions[code]["client"]:
                    await sessions[code]["client"].send(message)
                    
    except Exception as e:
        print(f"[SERVER] Connection dropped for code {code}: {e}")
    finally:
        # Clean up session references when a device disconnects
        if sessions[code]["client"] == websocket: sessions[code]["client"] = None
        if sessions[code]["browser"] == websocket: sessions[code]["browser"] = None
        if not sessions[code]["client"] and not sessions[code]["browser"]:
            del sessions[code]

async def main():
    # Run server on port 8080 (For true WSS/443 deployment, a reverse proxy like Nginx is used)
    print("WebSocket Relay Server running on port 8080...")
    async with serve(handle_connection, "0.0.0.0", 8080):
        await asyncio.Future()  # run forever

if __name__ == "__main__":
    asyncio.run(main())
