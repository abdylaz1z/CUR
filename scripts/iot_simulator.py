"""Простой симулятор, который подключается к WebSocket и шлёт телеметрию."""
import asyncio
import json
import random
import websockets

async def run(uri='ws://localhost:8000/ws/iot/telemetry/', company_id=None):
    if company_id:
        uri = uri + f'?company={company_id}'
    async with websockets.connect(uri) as ws:
        i = 0
        while True:
            i += 1
            payload = {
                'id': f'DEV-{(i%3)+1}',
                'identifier': f'DEV-{(i%3)+1}',
                'lat': 55.7 + random.random()*0.2,
                'lon': 37.5 + random.random()*0.2,
                'temperature': 15 + random.random()*10,
                'humidity': 30 + random.random()*40,
                'company': company_id,
            }
            await ws.send(json.dumps(payload))
            await asyncio.sleep(2)

if __name__ == '__main__':
    uri = 'ws://localhost:8000/ws/iot/telemetry/'
    # optional argument: company id
    import sys
    cid = sys.argv[1] if len(sys.argv) > 1 else None
    asyncio.run(run(uri, cid))
