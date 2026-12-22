"""A local socket through which another app (the camera capture app) can ask for Focus.

Focus puts every connected pod that is not in boost into boost, for a brighter view while
focusing; ending it turns boost off again on just those pods.

Protocol: one JSON object per line each way, over a Unix socket.
  request  {"focus": true}  or  {"focus": false}
  reply    {"ok": true, "focus": true, "message": "boost on: fred"}
           {"ok": false, "focus": false, "message": "why not"}
A client that disconnects while Focus is on ends it, so a quit or crash of the other app
cannot leave the pods boosted.
"""

import asyncio
import json
import socket
from collections.abc import Awaitable, Callable
from pathlib import Path

# focus(on) -> (ok, message); it must never raise.
FocusHandler = Callable[[bool], Awaitable[tuple[bool, str]]]


class FocusServer:
    def __init__(self, path: Path, handler: FocusHandler) -> None:
        self.path = path
        self._handler = handler
        self._server: asyncio.AbstractServer | None = None
        self._clients: set[asyncio.Task] = set()

    async def start(self) -> bool:
        """Listen on ``path``. False if another running window already does."""
        if self.path.exists():
            if _answers(self.path):
                return False
            self.path.unlink()  # left behind by a window that did not quit cleanly
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._server = await asyncio.start_unix_server(self._serve, path=str(self.path))
        return True

    async def close(self) -> None:
        if self._server is not None:
            self._server.close()
            for task in list(self._clients):
                task.cancel()
            await asyncio.gather(*self._clients, return_exceptions=True)
            self._server = None
            self.path.unlink(missing_ok=True)

    async def _serve(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        task = asyncio.current_task()
        if task is not None:
            self._clients.add(task)
        focus_on = False  # whether this client has Focus on
        try:
            while line := await reader.readline():
                try:
                    request = json.loads(line)
                    on = request["focus"]
                    if not isinstance(on, bool):
                        raise TypeError
                except (ValueError, KeyError, TypeError):
                    reply = {"ok": False, "focus": focus_on, "message": "bad request"}
                else:
                    ok, message = await self._handler(on)
                    focus_on = on if ok or not on else focus_on
                    reply = {"ok": ok, "focus": focus_on, "message": message}
                writer.write(json.dumps(reply).encode() + b"\n")
                await writer.drain()
        except (ConnectionError, asyncio.IncompleteReadError):
            pass
        finally:
            if focus_on:
                await self._handler(False)
            writer.close()
            if task is not None:
                self._clients.discard(task)


def _answers(path: Path) -> bool:
    """Whether something is listening on the Unix socket at ``path``."""
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
        try:
            s.connect(str(path))
        except OSError:
            return False
        return True
