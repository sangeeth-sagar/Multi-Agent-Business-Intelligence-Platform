import asyncio
import json
import redis.asyncio as aioredis
from fastapi import WebSocket, WebSocketDisconnect
from app.config import get_settings

settings = get_settings()
_TERMINAL_STATUSES = {"completed", "failed"}


class PlanWebSocketManager:
    """
    Streams Redis pub/sub messages to a WebSocket client.
    connect() awaits the stream directly — FastAPI keeps the WS open
    for the entire duration. No fire-and-forget tasks.
    """

    async def connect(self, websocket: WebSocket, job_id: str) -> None:
        await websocket.accept()
        await self._stream(websocket, job_id)

    async def _stream(self, websocket: WebSocket, job_id: str) -> None:
        redis_client = None
        pubsub = None
        try:
            redis_client = await aioredis.from_url(
                settings.redis_url,
                decode_responses=True,
            )
            pubsub = redis_client.pubsub()
            await pubsub.subscribe(f"plan:{job_id}")

            max_idle_seconds = 300
            idle = 0
            while idle < max_idle_seconds:
                raw_message = await pubsub.get_message(
                    ignore_subscribe_messages=True,
                    timeout=1.0,
                )
                if raw_message is None:
                    idle += 1
                    await asyncio.sleep(0.3)
                    continue

                idle = 0
                data: str = raw_message["data"]

                try:
                    await websocket.send_text(data)
                except (WebSocketDisconnect, Exception):
                    return

                try:
                    parsed = json.loads(data)
                    if parsed.get("status") in _TERMINAL_STATUSES:
                        return
                except (json.JSONDecodeError, TypeError):
                    if data.startswith("[FINAL]"):
                        return

        except asyncio.CancelledError:
            pass
        except WebSocketDisconnect:
            pass
        except Exception as e:
            try:
                await websocket.send_text(json.dumps({
                    "type": "log",
                    "text": f"[WebSocket Error] {e}",
                    "status": "failed",
                }))
            except Exception:
                pass
        finally:
            if pubsub is not None:
                try:
                    await pubsub.unsubscribe(f"plan:{job_id}")
                    await pubsub.aclose()
                except Exception:
                    pass
            if redis_client is not None:
                try:
                    await redis_client.aclose()
                except Exception:
                    pass
            try:
                await websocket.close()
            except Exception:
                pass

    async def disconnect(self):
        pass