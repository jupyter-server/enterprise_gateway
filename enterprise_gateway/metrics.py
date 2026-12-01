"""Kernel lifecycle metrics recorded by Enterprise Gateway.

HTTP request metrics come from jupyter_server's registry; see webapp.py.
"""

# Copyright (c) Jupyter Development Team.
# Distributed under the terms of the Modified BSD License.

from __future__ import annotations

import time
from collections.abc import Iterator
from contextlib import contextmanager

from prometheus_client import Histogram

KERNEL_DURATION_BUCKETS = [
    0.1,
    0.25,
    0.5,
    1,
    2.5,
    5.0,
    10.0,
    15.0,
    20.0,
    30.0,
    75.0,
    90.0,
    105.0,
    120.0,
]

KERNEL_START_DURATION_SECONDS = Histogram(
    "kernel_start_duration_seconds",
    "Kernel startup duration",
    ["kernel_name", "outcome"],
    buckets=KERNEL_DURATION_BUCKETS,
    namespace="enterprise_gateway",
)

KERNEL_SHUTDOWN_DURATION_SECONDS = Histogram(
    "kernel_shutdown_duration_seconds",
    "Kernel shutdown duration",
    ["kernel_name", "outcome"],
    buckets=KERNEL_DURATION_BUCKETS,
    namespace="enterprise_gateway",
)


@contextmanager
def record_duration(histogram: Histogram, kernel_name: str) -> Iterator[None]:
    """Observe the duration of the block, labelled with whether it raised."""
    start = time.perf_counter()
    outcome = "failure"
    try:
        yield
        outcome = "success"
    finally:
        histogram.labels(kernel_name=kernel_name, outcome=outcome).observe(
            time.perf_counter() - start
        )
