# Chapter 6 review: sockets, Celery and Pyro4

This folder has two things:

1. **Check results** for every original Chapter 6 file, run one by one.
2. **`chapter06_all_in_one.py`**: one small program that uses the main Chapter 6 functions.

Tested on Linux with Python 3.13, RabbitMQ, Celery 5.7.0 and Pyro4 4.82. Not tested on Windows.

## Setup

```
python -m pip install celery pyro4
```

- **Sockets** need nothing extra.
- **Celery** needs a RabbitMQ broker on localhost, or set `BROKER_URL` to another broker.
- **Pyro4** needs the name server: `python -m Pyro4.naming`.

## Check results

### socket folder

| File | Result | Problem and fix |
|---|---|---|
| server.py + client.py | Works | The server prints the literal text `[addr],[port]` instead of the address. Fix: `print(f"Connected with {addr}")`. |
| server2.py + client2.py | **Bug: only the first chunk is sent** | The `f.close()`, `Donesending`, thank-you and `conn.close()` lines are indented inside the `while` loop, so the connection closes after one 1024-byte chunk. With a 3100-byte test file the client got 1050 bytes. The small sample `mytext.txt` hides the bug. Fix: move those four lines out of the loop, one indent level to the left. The server also doesn't set `SO_REUSEADDR`, so the port stays busy for about a minute after it stops. |
| addTask.py + addTask_main.py | Works | Needs RabbitMQ and `celery -A addTask worker`. The worker computed `add(5, 5)` = 10. The result isn't printed, and there is no result backend. |
| mytext.txt | Data | Sample file for `server2.py`. |
| received.txt | Output | Written by `client2.py`. |

### Celery folder

| File | Result | Note |
|---|---|---|
| addTask.py + addTask_main.py | Works | Start the worker with `celery -A addTask worker`. The result isn't printed, and there is no result backend. |

### Pyro4 folder

| File | Result | Note |
|---|---|---|
| First Example (pyro_server.py + pyro_client.py) | Works | Start the name server, then the server, then the client. The client asks for a name and prints a welcome message. |
| Second Example (chain) | Works | Output: `passed on from 1`, `passed on from 2`, `passed on from 3`, `complete at 1`. Needs the name server and three server processes. |
| desktop.ini, `__pycache__` | Clutter | Not code. Can be deleted. |

## Running `chapter06_all_in_one.py`

```
python chapter06_all_in_one.py socket          # no setup needed

python chapter06_all_in_one.py celery          # needs RabbitMQ, and in another terminal:
                                               #   celery -A chapter06_all_in_one worker --loglevel=info
                                               # (Windows: add --pool=solo)

python -m Pyro4.naming                         # terminal 1, keep running
python chapter06_all_in_one.py pyro-service    # terminal 2, keep running
python chapter06_all_in_one.py pyro            # terminal 3

python -m Pyro4.naming                         # terminal 1 (if not already running)
python chapter06_all_in_one.py chain 1         # terminals 2, 3 and 4: chain 1, chain 2, chain 3
python chapter06_all_in_one.py chain 2
python chapter06_all_in_one.py chain 3
python chapter06_all_in_one.py chain-client    # one more terminal
```

## What the program uses

- **Sockets:** `socket`, `bind`, `listen`, `accept`, `create_connection`, `sendall`, `recv`, `SO_REUSEADDR`, and chunked sending of a file. The time server and file server run in threads.
- **Celery:** `Celery` app, `@app.task(name=...)`, `delay`, `result.get`. The task has an explicit name because a task defined in a script run directly otherwise gets a `__main__` name.
- **Pyro4 remote object:** `Pyro4.expose`, `Daemon`, `locateNS`, `register`, `requestLoop`, `Proxy("PYRONAME:...")`.
- **Pyro4 chain:** objects that call the next object in the ring through a proxy, and a message that stops when it comes back to the start.

## Test results for `chapter06_all_in_one.py`

| Mode | Result |
|---|---|
| socket | Time server replied with the current time. File client received all 2626 bytes, including the thank-you line. |
| celery | Worker returned `10` for `add(5, 5)`. |
| pyro | `hello student` |
| chain-client | `['passed on from 1', 'passed on from 2', 'passed on from 3', 'complete at 1']` |
