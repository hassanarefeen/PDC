"""
parallel_pipeline.py - a small project that combines the Chapter 3 ideas.

Flow:
  Producer (Process subclass) --Pipe--> main process collects numbers
  main --Pool.map--> squares are computed in parallel
  squares --Queue--> consumer processes print them
                     (Barrier: consumers start together, Lock: clean output)
  Heartbeat (named daemon process) starts first and prints while the work runs
  SlowTask (named process) is started and then terminate()d

Runs on Windows (spawn) and Linux (fork).
"""
import multiprocessing as mp
import random
import time

SENTINEL = None  # marks "no more data" in pipes and queues


class Producer(mp.Process):
    """Subclassed Process: sends random numbers through a pipe, then a sentinel."""

    def __init__(self, conn, count):
        super().__init__(name="Producer")
        self.conn = conn
        self.count = count

    def run(self):
        for _ in range(self.count):
            self.conn.send(random.randint(1, 100))
        self.conn.send(SENTINEL)
        self.conn.close()


def square(x):
    return x * x


def consumer(name, barrier, lock, queue):
    """Waits at the barrier so all consumers start together, then drains the queue."""
    barrier.wait()
    while True:
        item = queue.get()
        if item is SENTINEL:
            break
        with lock:
            print(f"  [{name}] got squared value {item}", flush=True)


def heartbeat(lock):
    """Daemon process: it is stopped automatically when the main program exits."""
    for tick in range(1000):
        with lock:
            print(f"  [Heartbeat] tick {tick}", flush=True)
        time.sleep(0.5)


def slow_task():
    while True:
        time.sleep(1)


if __name__ == "__main__":
    lock = mp.Lock()  # shared by every child process that prints

    # Daemon: starts before the pipeline so that it runs alongside all the work
    heart = mp.Process(name="Heartbeat", target=heartbeat, args=(lock,), daemon=True)
    heart.start()

    # 1. Pipe: the producer sends numbers to the main process
    parent_conn, child_conn = mp.Pipe()
    producer = Producer(child_conn, count=10)
    producer.start()
    child_conn.close()  # main only reads, so it closes its copy of the write end

    numbers = []
    while True:
        value = parent_conn.recv()
        if value is SENTINEL:
            break
        numbers.append(value)
    producer.join()
    print("Numbers from producer:", numbers)

    # 2. Pool: square the numbers in parallel
    with mp.Pool(processes=4) as pool:
        squares = pool.map(square, numbers)
    print("Squares from pool:", squares)

    # 3. Queue + Barrier + Lock: consumers print the results
    queue = mp.Queue()
    barrier = mp.Barrier(3)
    consumers = [
        mp.Process(name=f"Consumer-{i}", target=consumer,
                   args=(f"Consumer-{i}", barrier, lock, queue))
        for i in range(3)
    ]
    for c in consumers:
        c.start()
    for sq in squares:
        queue.put(sq)
    for _ in consumers:
        queue.put(SENTINEL)  # one sentinel per consumer
    for c in consumers:
        c.join()

    # 4. terminate: a runaway task that we kill
    runaway = mp.Process(name="SlowTask", target=slow_task)
    runaway.start()
    print(f"{runaway.name} alive before terminate: {runaway.is_alive()}")
    time.sleep(1)
    runaway.terminate()
    runaway.join()
    print(f"{runaway.name} alive after terminate: {runaway.is_alive()}, "
          f"exitcode={runaway.exitcode}")

    print("Pipeline finished. The daemon heartbeat stops with main.")
