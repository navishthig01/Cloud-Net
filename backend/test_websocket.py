
import asyncio
import json
import pytest
import websockets


@pytest.mark.asyncio
async def test_websocket():
    url = "ws://127.0.0.1:8001/ws/live-logs"

    print("Connecting to Cloud Net WebSocket...")

    try:
        async with websockets.connect(url) as websocket:
            print("\nConnection successful!")

            for i in range(3):
                message = await asyncio.wait_for(
                    websocket.recv(),
                    timeout=15,
                )

                data = json.loads(message)

                print(f"\nMessage {i + 1}:")
                print(json.dumps(data, indent=4))

    except asyncio.TimeoutError:
        print("Timeout: No live log message received within 15 seconds.")

    except Exception as error:
        pytest.fail(f"WebSocket test failed: {error}")


if __name__ == "__main__":
    asyncio.run(test_websocket())
