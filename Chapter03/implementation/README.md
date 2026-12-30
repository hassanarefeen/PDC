# Chapter 3 – Parallel Processing Pipeline

## Project overview

This small Python project demonstrates several multiprocessing concepts from Chapter 3 by combining them into one practical example: a parallel number-processing pipeline.

The program generates random integers, squares them using multiple worker processes, and distributes the results to consumer processes.

## Concepts demonstrated

1. **Process subclass (`Producer`)** – A custom process generates 10 random integers.
2. **Pipe** – The producer sends each integer to the main process through a one-way communication flow.
3. **Process Pool (`Pool.map`)** – Four worker processes calculate the square of each integer in parallel.
4. **Queue** – The main process sends the squared values to the consumer processes.
5. **Barrier** – Three consumers wait until all have reached the barrier before starting to process queue items.
6. **Lock** – Consumers and the heartbeat share a lock when printing, preventing their output lines from being interleaved.
7. **Daemon process** – A background heartbeat process starts before the pipeline, prints periodic status messages while the work runs, and is configured to stop when the main process exits.
8. **`terminate()` and `join()`** – A deliberately long-running process is started, terminated, and joined to demonstrate process control.
9. **Sentinel value** – `None` signals that there is no more data to read from the pipe or queue.

## Requirements

- Python 3.8 or newer (recommended)
- No third-party packages are required. The project uses Python's built-in `multiprocessing`, `random`, and `time` modules.

## Project files

```text
Chapter03/implementation/
├── parallel_pipeline.py
└── README.md
```

## How to run

Open a terminal in the project folder.

### Windows

```powershell
python parallel_pipeline.py
```

If your system uses the Python launcher:

```powershell
py parallel_pipeline.py
```

### Linux / macOS

```bash
python3 parallel_pipeline.py
```

The script includes the `if __name__ == "__main__":` guard required for safe multiprocessing startup on Windows, which uses the spawn process-start method.

## What happens when it runs?

1. A daemon heartbeat process starts and prints status ticks in the background.
2. The `Producer` process generates 10 random numbers between 1 and 100 and sends them through a pipe.
3. The main process receives the numbers and waits for the producer to finish.
4. A pool of four worker processes squares the numbers using `square()`.
5. The main process places the squared values and one stop signal per consumer into a queue.
6. Three consumer processes synchronize at a barrier and then retrieve and print values from the queue. A lock protects each print operation.
7. A `SlowTask` process is started, checked, terminated, and joined.
8. The program prints a completion message. The daemon heartbeat ends when the main process exits.

## Example output

Your numbers and squared results will differ on each run because the producer uses random values. The order in which consumers print results can also vary because they run concurrently.

```text
  [Heartbeat] tick 0
Numbers from producer: [4, 12, 7, ...]
Squares from pool: [16, 144, 49, ...]
  [Consumer-0] got squared value 16
  [Consumer-1] got squared value 144
  [Consumer-2] got squared value 49
SlowTask alive before terminate: True
  [Heartbeat] tick 1
SlowTask alive after terminate: False, exitcode=...
Pipeline finished. The daemon heartbeat stops with main.
```

## Important notes

- The exact random values, consumer assignment, and output order are not fixed.
- The lock prevents simultaneous print statements from mixing together; it does **not** guarantee the order of results.
- `Pool.map()` returns results in the same order as the input list, even though the work is performed by multiple worker processes.
- The `Barrier(3)` is configured for exactly three consumer processes.
- The `None` sentinel is sent once to each consumer so every consumer can stop after the work is complete.
- `terminate()` stops the demonstration `SlowTask` process; it is not intended as a general substitute for graceful shutdown in real applications.

## Verification

The supplied `parallel_pipeline.py` was checked for Python syntax and executed successfully in a test run. The test completed the producer, pool, consumers, heartbeat, and process-termination stages without errors.

## Learning outcome

This project shows how Python multiprocessing can coordinate separate processes, exchange data, distribute work across a pool, synchronize consumers, protect shared output, and control background or long-running processes.
