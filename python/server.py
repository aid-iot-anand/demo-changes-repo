import asyncio
import websockets
import sys

# Define your state machine logic here
async def state_machine_handler(websocket):
    print("Electron Client Connected")
    try:
        async for message in websocket:
            # Logic based on React input
            if message == "START_DEVICE":
                await websocket.send("STATE:RUNNING")
            elif message == "STOP_DEVICE":
                await websocket.send("STATE:IDLE")
    except websockets.exceptions.ConnectionClosed:
        print("Connection closed by Electron")
    finally:
        # Cleanup hardware resources here
        print("Cleaning up hardware and exiting...")
        sys.exit(0)

async def main():
    # Start the server on port 8765
    async with websockets.serve(state_machine_handler, "localhost", 8765):
        await asyncio.Future()  # Run forever until process is killed

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        sys.exit(0)
