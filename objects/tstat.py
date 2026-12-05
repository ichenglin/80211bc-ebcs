import time
from dataclasses import dataclass


@dataclass
class TimerStat:
    total: int = 0
    count: int = 0
    start: int = 0

    def add(self, elapsed: int) -> None:
        self.total += elapsed
        self.count += 1
        self.start  = self.start or time.perf_counter_ns()

    def age(self) -> int:
        return (time.perf_counter_ns() - self.start)
