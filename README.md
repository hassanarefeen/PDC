# Parallel & Distributed Computing

| Folder | Contents |
|---|---|
| `Chapter 2/` | Assignment 2: bounded writer/reader pipeline |
| `Chapter01/` to `Chapter09/` | Book examples, reviewed and fixed for current Python versions |
| `ChapterNN/implementation/` | Small projects that combine the ideas of a chapter (chapters 2 to 7) |

[REVIEW.md](REVIEW.md) lists every problem found in the review, the fix, and what was tested.

## Requirements

Python 3.9 or newer. Chapters 1, 2, 3 and 5 need only the standard library.

| Chapter | Extra requirements |
|---|---|
| 4 | `mpi4py`, `numpy` and an MPI runtime (`mpiexec`) |
| 6 | `celery` and RabbitMQ; `pyro4` and its name server. The socket examples need nothing |
| 7 | `flask`, or Docker |
| 8 | `numba`, `pycuda` (NVIDIA GPU) or `pyopencl` (OpenCL driver) |
| 9 | `pytest`; `rpdb` for the remote debugging example |

## Sources

- `Chapter01/` to `Chapter09/` come from
  [rgilani18/Python-Parallel-Programming](https://github.com/rgilani18/Python-Parallel-Programming),
  a fork of the code for *Python Parallel Programming Cookbook, Second Edition* by
  Giancarlo Zaccone (Packt). The book examples are Copyright (c) 2019 Packt, under the
  MIT License in [LICENSE](LICENSE).
- The original `implementation/` projects were written by rgilani18.
- The first import commit holds the unmodified originals; the commit after it holds the changes.
