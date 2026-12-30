# Chapter 4: MPI sensor statistics

`mpi_sensor_stats.py` splits 40 sensor readings between MPI processes, combines the
partial results, and checks them against a serial calculation.

| Step | MPI operation |
|---|---|
| Share the alert threshold and bin count | `bcast` |
| Give each rank its part of the readings | `scatter` |
| Add up the local histograms | `Reduce` with `MPI.SUM` |
| Pass a token around a ring without deadlock | `Create_cart`, `Shift`, `sendrecv` |
| Collect the statistics of every rank | `gather` |

## Run

Needs an MPI runtime plus `python -m pip install mpi4py numpy`.

```bash
mpiexec -n 4 python mpi_sensor_stats.py
```

Any number of processes works. The last two lines should both end in `True`.
