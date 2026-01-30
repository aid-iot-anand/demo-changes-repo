# import asyncio
# import websockets
# import socket
# import sys
# import signal

# HOST = "127.0.0.1"
# PORT = 8765

# shutdown_event = asyncio.Event()
# server = None


# # ---------------------- Socket with forced release ----------------------

# def create_reusable_socket():
#     s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

#     # Allow reuse
#     s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

#     # Kill TIME_WAIT immediately on close (Windows fix)
#     s.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, b"\x01\x00\x00\x00\x00\x00\x00\x00")

#     s.bind((HOST, PORT))
#     s.listen(5)
#     s.setblocking(False)
#     return s


# # ---------------------- WebSocket handler ----------------------

# async def handler(ws):
#     try:
#         async for msg in ws:
#             print("Received:", msg)

#             if msg.lower() == "hi":
#                 await ws.send("Server says hi!")

#             elif msg.lower() == "shutdown":
#                 await ws.send("OK")
#                 print("Shutdown requested")
#                 shutdown_event.set()

#     except:
#         pass


# # ---------------------- Shutdown ----------------------

# async def shutdown():
#     print("Closing WebSocket server...")

#     if server:
#         server.close()
#         await server.wait_closed()

#     # Cancel everything
#     for task in asyncio.all_tasks():
#         if task is not asyncio.current_task():
#             task.cancel()

#     await asyncio.sleep(0.05)

#     print("Python exiting cleanly")
#     sys.exit(0)


# # ---------------------- Main ----------------------

# async def main():
#     global server

#     try:
#         sock = create_reusable_socket()
#     except OSError:
#         print("[PY] Port busy — exiting")
#         sys.exit(0)

#     server = await websockets.serve(handler, sock=sock)

#     print(f"[PY] Python IPC running on ws://{HOST}:{PORT}")

#     await shutdown_event.wait()
#     await shutdown()


# # ---------------------- Signals ----------------------

# def force_exit(*_):
#     shutdown_event.set()

# signal.signal(signal.SIGINT, force_exit)
# signal.signal(signal.SIGTERM, force_exit)

# asyncio.run(main())



import asyncio
import websockets
import signal
import sys

HOST = "127.0.0.1"
PORT = 8765

shutdown_event = asyncio.Event()
server = None

# ------------------ WebSocket Handler ------------------

async def handler(ws):
    async for msg in ws:
        print("Received:", msg)

        if msg.lower() == "hi":
            await ws.send("Server says hi!")

        elif msg.lower() == "shutdown":
            print("Shutdown requested")
            await ws.send("OK")
            shutdown_event.set()

# ------------------ Main ------------------

async def main():
    global server

    try:
        server = await websockets.serve(handler, HOST, PORT)
    except OSError:
        print("Port busy — exiting")
        sys.exit(0)

    print(f"Python IPC running on ws://{HOST}:{PORT}")

    # Wait for shutdown
    await shutdown_event.wait()

    print("Closing WebSocket server...")
    server.close()
    await server.wait_closed()

    print("Python exiting cleanly")
    sys.exit(0)

# ------------------ OS signal support ------------------

def handle_exit(*_):
    shutdown_event.set()

signal.signal(signal.SIGINT, handle_exit)
signal.signal(signal.SIGTERM, handle_exit)

asyncio.run(main())