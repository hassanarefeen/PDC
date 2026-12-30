# Chapter 05 — Async Math Task Runner

## 1. Purpose

This is a small integrated application based on the five original Python files
in Chapter 05. Instead of running each example as an unrelated program, the
application combines the chapter's main concepts in one practical workflow.

The program accepts small numbers, runs four mathematical jobs concurrently,
shows their state changes, collects their results, and then compares sequential,
thread-pool, and process-pool execution.

## 2. Chapter 05 source-file mapping

| Original source file | Concept used in this application |
|---|---|
| `asyncio_coroutine.py` | Coroutines and a finite-state workflow (`WAITING`, `RUNNING`, `COMPLETED`) |
| `asyncio_event_loop.py` | Event-loop callbacks using `call_soon()` and `call_later()` |
| `asyncio_task_manipulation.py` | Concurrent asyncio tasks for factorial, Fibonacci, and binomial coefficient |
| `asyncio_and_futures.py` | `asyncio.Future`, `set_result()`, and `add_done_callback()` |
| `concurrent_futures_pooling.py` | Sequential execution, `ThreadPoolExecutor`, and `ProcessPoolExecutor` |

## 3. Requirements

- Python 3.9 or newer recommended.
- No third-party packages are required.
- The program uses Python's standard-library modules: `asyncio`,
  `concurrent.futures`, `math`, and `time`.

## 4. How to run

Open a terminal in the folder containing the Python file and run:

```bash
python chapter05_async_math_runner.py
```

Example input:

```text
Enter N for sum, factorial and Fibonacci (0-20): 5
Enter n for binomial coefficient (0-20): 5
Enter k (0 <= k <= n): 2
```

The final mathematical results should include:

- Sum 1..5 = 15
- Factorial 5 = 120
- Fibonacci position 5 = 5
- Binomial coefficient C(5, 2) = 10

The program also prints state transitions, callback messages, Future completion
notifications, and the executor comparison results.

## 5. Main reusable functions

| Function | Purpose |
|---|---|
| `sum_first_n(number)` | Adds integers from 1 through `number` |
| `factorial(number)` | Calculates factorial asynchronously |
| `fibonacci(number)` | Calculates a Fibonacci value asynchronously |
| `binomial_coefficient(n, k)` | Calculates combinations, n choose k |
| `change_state(job_name, current_state, new_state)` | Checks and reports a state transition |
| `run_job(job_name, operation, result_future)` | Runs one coroutine and publishes its result through a Future |
| `run_math_tasks(number, n, k)` | Creates and gathers all asyncio tasks |
| `pool_workload(number)` | Provides a small repeatable workload for executor examples |
| `run_pool_comparison()` | Compares sequential, thread-pool, and process-pool execution |
| `main()` | Runs the complete application |

## 6. How the concepts work together

1. The user enters values.
2. The event loop schedules start/progress callbacks.
3. `asyncio.create_task()` schedules the mathematical jobs.
4. Each job moves through the small state machine.
5. Each job stores its result in an `asyncio.Future`.
6. The Future's done callback announces the completed result.
7. The application prints a final report.
8. The executor section runs the same workload sequentially, with threads,
   and with processes.

## 7. Important notes

- The original Chapter 05 examples use older asyncio syntax such as
  `@asyncio.coroutine` and `yield from`. This application uses modern
  `async def`, `await`, `asyncio.create_task()`, and `asyncio.run()`.
- The original `time.clock()` timing call is replaced by
  `time.perf_counter()`.
- The state machine is kept small and deterministic so its transitions are
  easy to understand and demonstrate.
- Thread and process pool timings depend on the computer. A small workload
  may not run faster in parallel because starting workers has overhead.
- This is an educational demonstration, not a production student-management
  system.

## 8. Suggested practical explanation

"This application combines the Chapter 05 concepts in an Async Math Task
Runner. Coroutines perform the calculations, the event loop schedules
callbacks, asyncio Tasks run the jobs concurrently, Futures deliver completed
results, and concurrent.futures demonstrates sequential, thread-pool, and
process-pool execution."
