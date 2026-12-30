import time
import threading
import multiprocessing
import random

NUM_WORKERS = 10
SIZE = 1000000


def do_something(count, out_list):
    for i in range(count):
        out_list.append(random.random())


def run_serial():
    for _ in range(NUM_WORKERS):
        do_something(SIZE, [])


def run_workers(worker_class):
    """Run do_something in NUM_WORKERS threads or processes, each with its own list."""
    jobs = [worker_class(target=do_something, args=(SIZE, []))
            for _ in range(NUM_WORKERS)]
    for j in jobs:
        j.start()
    for j in jobs:
        j.join()


def timed(label, func, *args):
    start_time = time.perf_counter()
    func(*args)
    print("%s time= %.3f" % (label, time.perf_counter() - start_time))


# The guard is required: with the "spawn" start method (Windows, macOS) every
# child process imports this file again.
if __name__ == "__main__":
    timed("serial", run_serial)
    timed("threading", run_workers, threading.Thread)
    timed("processes", run_workers, multiprocessing.Process)
