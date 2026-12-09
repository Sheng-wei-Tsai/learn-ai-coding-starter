---
description: Start the Sloperator playground server on a port, reusing one that is already running
---

Start the Sloperator playground server on port $ARGUMENTS (default 8080 when no
argument is given).

Current TCP listeners:

!`lsof -nP -iTCP -sTCP:LISTEN`

1. Check the listener list above for an existing Sloperator server. A Sloperator
   server is a `python` process listening on the requested port.
2. If one is already listening on that port, do not start another. Report the
   port and the PID, and confirm the server is reachable.
3. Otherwise start it in the background from the project root:
   `uv run playground/server.py <port>`
4. Confirm it is listening, then report the URL.

Never kill an existing server unless asked.
