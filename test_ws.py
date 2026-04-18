import sys
import websockets
import asyncio

async def t():
    try:
        async with websockets.connect("ws://127.0.0.1:8000/logs/realtime/stream") as ws:
            print("Connected")
            while True:
                msg = await ws.recv()
                print("Got:", msg)
    except Exception as e:
        print("ERR:", e)

if __name__ == "__main__":
    asyncio.run(t())
