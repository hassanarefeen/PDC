"""
Chapter 05 Integrated Application
Async Math Task Runner

This small application brings together the main ideas from the five
Chapter 05 examples:
1. Async coroutines and a simple state machine
2. Event-loop callbacks
3. Asyncio tasks
4. Asyncio futures and done callbacks
5. Sequential, ThreadPoolExecutor, and ProcessPoolExecutor execution
"""

import asyncio
import concurrent.futures
import math
import time


# ------------------------------------------------------------
# 1. COROUTINES: small reusable mathematical operations
# ------------------------------------------------------------

async def sum_first_n(number):
    """Return the sum of integers from 1 through number."""
    await asyncio.sleep(0.2)
    return sum(range(1, number + 1))


async def factorial(number):
    """Calculate factorial asynchronously."""
    result = 1
    for value in range(2, number + 1):
        await asyncio.sleep(0.05)
        result *= value
    return result


async def fibonacci(number):
    """Return the number at position 'number' in the Fibonacci sequence."""
    first, second = 0, 1
    for _ in range(number):
        await asyncio.sleep(0.05)
        first, second = second, first + second
    return first


async def binomial_coefficient(n, k):
    """Calculate n choose k."""
    await asyncio.sleep(0.2)
    return math.comb(n, k)


# ------------------------------------------------------------
# 2. COROUTINE STATE MACHINE: track each job's progress
# ------------------------------------------------------------

ALLOWED_STATES = {
    "WAITING": "RUNNING",
    "RUNNING": "COMPLETED",
}


async def change_state(job_name, current_state, new_state):
    """Validate and display a job-state transition."""
    if ALLOWED_STATES.get(current_state) != new_state:
        raise ValueError(
            f"Invalid state change for {job_name}: "
            f"{current_state} -> {new_state}"
        )

    await asyncio.sleep(0)
    print(f"[STATE] {job_name}: {current_state} -> {new_state}")
    return new_state


# ------------------------------------------------------------
# 3. EVENT LOOP CALLBACKS
# ------------------------------------------------------------

def show_start_message():
    print("[CALLBACK] Event loop started; preparing math tasks.")


def show_progress_message():
    print("[CALLBACK] Math tasks are being processed...")


def show_future_result(future):
    """Called automatically when a result Future is completed."""
    if future.exception() is not None:
        print(f"[FUTURE CALLBACK] Job failed: {future.exception()}")
    else:
        print(f"[FUTURE CALLBACK] Result received: {future.result()}")


# ------------------------------------------------------------
# 4. ASYNCIO TASKS + FUTURES
# ------------------------------------------------------------

async def run_job(job_name, operation, result_future):
    """Run one coroutine as a task and publish its result through a Future."""
    state = await change_state(job_name, "WAITING", "RUNNING")

    try:
        result = await operation
        await change_state(job_name, state, "COMPLETED")
        result_future.set_result((job_name, result))
    except Exception as error:
        result_future.set_exception(error)
        raise


async def run_math_tasks(number, n, k):
    """Schedule all math operations together and collect their Future results."""
    loop = asyncio.get_running_loop()

    loop.call_soon(show_start_message)
    # Every run takes at least 0.2 s, so this fires while the tasks are working.
    loop.call_later(0.1, show_progress_message)

    jobs = [
        ("Sum 1..N", sum_first_n(number)),
        ("Factorial", factorial(number)),
        ("Fibonacci", fibonacci(number)),
        ("Binomial coefficient", binomial_coefficient(n, k)),
    ]

    result_futures = []
    tasks = []

    for job_name, operation in jobs:
        result_future = loop.create_future()
        result_future.add_done_callback(show_future_result)
        result_futures.append(result_future)

        task = asyncio.create_task(
            run_job(job_name, operation, result_future)
        )
        tasks.append(task)

    # Wait until every asyncio Task has finished.
    await asyncio.gather(*tasks)

    # Read the completed Future values.
    results = [future.result() for future in result_futures]
    return results


# ------------------------------------------------------------
# 5. CONCURRENT.FUTURES: sequential, thread and process pools
# ------------------------------------------------------------

def pool_workload(number):
    """A small CPU workload used to demonstrate executor submission."""
    total = 0
    for value in range(100_000):
        total += (value % 10) * number
    return number, total


def run_pool_comparison():
    """Run the same workload sequentially, with threads, and with processes."""
    numbers = [1, 2, 3, 4, 5]

    print("\n========== EXECUTOR COMPARISON ==========")

    # Sequential execution
    start = time.perf_counter()
    sequential_results = [pool_workload(item) for item in numbers]
    sequential_time = time.perf_counter() - start
    print("\nSequential results:", sequential_results)
    print(f"Sequential time: {sequential_time:.4f} seconds")

    # Thread pool execution
    start = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        thread_results = list(executor.map(pool_workload, numbers))
    thread_time = time.perf_counter() - start
    print("\nThread pool results:", thread_results)
    print(f"Thread pool time: {thread_time:.4f} seconds")

    # Process pool execution
    start = time.perf_counter()
    with concurrent.futures.ProcessPoolExecutor(max_workers=3) as executor:
        process_results = list(executor.map(pool_workload, numbers))
    process_time = time.perf_counter() - start
    print("\nProcess pool results:", process_results)
    print(f"Process pool time: {process_time:.4f} seconds")

    print("\nNote: timings depend on your computer and are not guaranteed")
    print("to show Thread/Process Pool faster for such a small workload.")


# ------------------------------------------------------------
# MAIN APPLICATION
# ------------------------------------------------------------

def main():
    print("=" * 52)
    print("             ASYNC MATH TASK RUNNER")
    print("=" * 52)

    try:
        number = int(input("Enter N for sum, factorial and Fibonacci (0-20): "))
        if not 0 <= number <= 20:
            raise ValueError("N must be between 0 and 20.")

        n = int(input("Enter n for binomial coefficient (0-20): "))
        k = int(input("Enter k (0 <= k <= n): "))
        if not 0 <= n <= 20 or not 0 <= k <= n:
            raise ValueError("Use values where 0 <= k <= n <= 20.")

    except ValueError as error:
        print("Invalid input:", error)
        return

    print("\n========== ASYNC MATH RESULTS ==========")
    # asyncio.run() creates, runs, and closes the event loop.
    results = asyncio.run(run_math_tasks(number, n, k))

    print("\n========== FINAL REPORT ==========")
    for job_name, result in results:
        print(f"{job_name}: {result}")

    # Blocking code: called after the event loop has closed, never inside it.
    run_pool_comparison()


if __name__ == "__main__":
    main()
