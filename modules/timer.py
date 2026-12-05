import threading
import time
from collections import defaultdict
from typing import ClassVar

from modules.report import report_timer
from objects.tstat import TimerStat


class Timer:
    timer_stats: ClassVar[defaultdict[str, TimerStat]] = defaultdict(lambda: TimerStat())
    timer_lock:  ClassVar[threading.Lock]              = threading.Lock()

    def __init__(self, name="Timer"):
        self.name = name

    def __enter__(self):
        self.start = time.perf_counter_ns()
        return self

    def __exit__(self, *args):
        elapsed = (time.perf_counter_ns() - self.start)
        with Timer.timer_lock:
            Timer.timer_stats[self.name].add(elapsed)

    @classmethod
    def report(cls, clear: bool = False) -> None:
        with Timer.timer_lock:
            report_timer(cls.timer_stats)
            if clear:
                Timer.timer_stats.clear()
