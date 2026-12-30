"""
mpi_sensor_stats.py - a small MPI project that combines the Chapter 4 ideas.

Scenario: rank 0 holds a batch of sensor readings. The program:
  1. bcast       rank 0 shares the alert threshold and bin count with all ranks
  2. scatter     the readings are split into one chunk per rank
  3. local work  each rank computes its own count, sum, max and alert count
  4. reduce      every rank's histogram is summed on rank 0 (Reduce, MPI.SUM)
  5. ring        a periodic 1-D Cartesian topology; each rank sends a token to
                 its right neighbour and receives one from its left neighbour
                 with sendrecv (a plain blocking send/recv in both directions
                 can deadlock, as in deadLockProblems.py)
  6. gather      every rank's stats are collected on rank 0 and printed

Run:  mpiexec -n 4 python mpi_sensor_stats.py
"""
import numpy as np
from mpi4py import MPI

comm = MPI.COMM_WORLD
rank = comm.Get_rank()
size = comm.Get_size()
ROOT = 0
N_READINGS = 40

# 1. bcast: root decides the configuration, every rank receives a copy
config = {"threshold": 75, "bins": 5} if rank == ROOT else None
config = comm.bcast(config, root=ROOT)

# 2. scatter: root creates the readings and splits them into one chunk per rank
if rank == ROOT:
    readings = np.random.default_rng(42).integers(0, 101, size=N_READINGS)
    chunks = np.array_split(readings, size)
else:
    readings = None
    chunks = None
my_chunk = comm.scatter(chunks, root=ROOT)

# 3. local work on this rank's chunk
local_hist, _ = np.histogram(my_chunk, bins=config["bins"], range=(0, 101))
local_stats = {
    "rank": rank,
    "count": int(my_chunk.size),
    "sum": int(my_chunk.sum()),
    "max": int(my_chunk.max()) if my_chunk.size else 0,
    "alerts": int(np.sum(my_chunk > config["threshold"])),
}

# 4. reduce: add up all the local histograms on the root
global_hist = np.zeros(config["bins"], dtype=np.int64)
comm.Reduce(local_hist.astype(np.int64), global_hist, op=MPI.SUM, root=ROOT)

# 5. ring: periodic 1-D Cartesian topology, exchange a token with neighbours
ring = comm.Create_cart(dims=[size], periods=[True], reorder=False)
left, right = ring.Shift(0, 1)  # Shift returns (source, dest)
token = f"hello from rank {rank}"
received = ring.sendrecv(token, dest=right, source=left)
local_stats["got_token"] = received

# 6. gather: collect every rank's stats on the root
all_stats = comm.gather(local_stats, root=ROOT)

if rank == ROOT:
    print(f"Config: {config}   processes: {size}   readings: {N_READINGS}")
    print(f"{'rank':>4} {'count':>5} {'sum':>5} {'max':>4} {'alerts':>6}  received token")
    for s in all_stats:
        print(f"{s['rank']:>4} {s['count']:>5} {s['sum']:>5} {s['max']:>4} "
              f"{s['alerts']:>6}  {s['got_token']}")

    total_alerts = sum(s["alerts"] for s in all_stats)
    print(f"Total alerts (summed from gathered stats): {total_alerts}")
    print(f"Global histogram (Reduce): {global_hist.tolist()}")

    # Check the parallel result against a serial calculation
    serial_hist, _ = np.histogram(readings, bins=config["bins"], range=(0, 101))
    print("Matches serial histogram:", bool(np.array_equal(global_hist, serial_hist)))
    print("Matches serial alert count:",
          total_alerts == int(np.sum(readings > config["threshold"])))