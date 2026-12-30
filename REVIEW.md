# Code review

Reviewed: [rgilani18/Python-Parallel-Programming](https://github.com/rgilani18/Python-Parallel-Programming)
at commit `781db0f`. The folder structure is unchanged.

## Logic bugs fixed

| File | Problem | Fix |
|---|---|---|
| `Chapter01/multithreading_test.py`, `thread_and_processes.py` | `Thread(target=do_something(...))` called the function at once in the main thread. The "threads" did nothing, so the timing was serial | Pass `target` and `args` separately |
| `Chapter01/thread_and_processes.py` | No `__main__` guard, which breaks process creation on Windows and macOS | Guard added |
| `Chapter02/Condition.py` | `if` around `wait()` does not re-check the state after waking | `while` |
| `Chapter02/Event.py` | `set()` followed at once by `clear()` could lose items, and the consumer never exited | Clear before draining; `finished` event |
| `Chapter02/Threading_with_queue.py` | Consumers never exited, so the program hung | One sentinel per consumer |
| `Chapter02/implementation/restaurant_sim.py` | Counters were written under one lock and read under another | One `RLock` for all counters |
| `Chapter03/communicating_with_queue.py` | The consumer tested `empty()` and quit before the producer had started | Blocking `get()` and a sentinel |
| `Chapter03/implementation/parallel_pipeline.py` | The heartbeat was described as running during the work but started after it | Started first; shares the print lock |
| `Chapter04/virtualTopology.py` | Crashed when the processes do not fill the grid, for example with 5 | Extra ranks exit cleanly; ranks are reported in the new communicator |
| `Chapter05/asyncio_and_futures.py` | "Sum of N ints" returned the count, not the sum | `count += i` |
| `Chapter05/implementation/chapter05_async_math_runner.py` | The progress callback came after the tasks had finished for small inputs; the process pool ran inside the event loop | Shorter delay; pools run after the loop closes |
| `Chapter06/socket/server2.py` | Closed the connection after the first 1024 bytes | Closing code moved out of the loop |
| `Chapter06/implementation/chapter06_all_in_one.py` | Socket mode crashed without Celery and Pyro4, although it does not use them | Optional imports |
| `Chapter07/implementation/dockerize.py` | A mark of `nan` was accepted and gave "nan%", grade F. 79.996 showed as 80% with grade B | Range check rejects NaN; the grade uses the rounded value |
| `Chapter08/PyCUDA/heterogenousPycuda.py` | Row stride of 4 for a 5x5 matrix, so some elements were doubled twice or missed | Stride 5 |
| `Chapter08/PyOpenCL/vectorSumPyopencl.py`, `elementwisePyopencl.py` | 64-bit NumPy integers passed to a 32-bit `int` kernel | `dtype=np.int32` |

## Security

| File | Problem | Fix |
|---|---|---|
| `Chapter07/codes/.../dockerize.py` | Flask `debug=True` on `0.0.0.0` exposes the Werkzeug debugger, which can run code | `debug=False` |
| `Chapter07/codes/.../Dockerfile` | Base image `python:alpine3.7` is no longer maintained | `python:3.12-slim` |

## Removed or outdated APIs replaced

- `@asyncio.coroutine`, `yield from`, `asyncio.wait()` on coroutines, `get_event_loop()` without a running loop (Chapter 5)
- `time.clock()` (Chapter 5), `numpy.int` (Chapter 4), `threading.currentThread()` (Chapter 2)
- `nose` replaced by `pytest`; `failUnless` and `failIf` replaced or removed (Chapter 9)
- Private `cl._enqueue_read_buffer` replaced by `cl.enqueue_copy` (Chapter 8)

## Smaller changes

- MPI examples that need a fixed number of processes now say so instead of failing with a traceback.
- Chapter 1 benchmarks use 1,000,000 numbers per worker instead of 10,000,000. Ten real
  threads or processes at the old size need more than 3 GB of memory.
- Wrong comments, messages and README paths corrected.
- `Chapter04/implementation/README.md` added.
- Compiled `.pyc` files and `desktop.ini` removed; `.gitignore` added.

## Testing

Tested on Windows 11 with Python 3.15.

| Chapter | Result |
|---|---|
| 1, 2, 3, 5 | Every script runs and exits normally |
| 4 | Every script run with Intel MPI on 1 to 10 processes |
| 6 | Socket examples and the Pyro4 modes of the implementation run. Celery: task registration and a local call only, no broker |
| 7 | Both apps tested with the Flask test client. Docker images not built |
| 8 | Numba CPU example and all PyOpenCL examples run on an Intel GPU |
| 9 | All unit tests and the pytest files pass; `unittest_fail.py` fails on purpose. `winpdb_reborn_code_example.py` runs (without the debugger) |

Not run: PyCUDA and Numba CUDA (no NVIDIA GPU), `rpdb_code_example.py`,
`inside_code_to_debug_pdb.py` and `postmortem.py`
(interactive), the unchanged `Chapter06/Pyro4` and `Chapter06/Celery` examples.
