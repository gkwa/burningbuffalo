import dataclasses
import os

GIB = 1024**3


@dataclasses.dataclass(frozen=True)
class Reading:
    path: str
    free_bytes: int
    total_bytes: int

    @property
    def free_percent(self) -> float:
        if self.total_bytes == 0:
            return 0.0
        return self.free_bytes / self.total_bytes * 100

    def size_at(self, percent: float) -> str:
        return f"{self.total_bytes * percent / 100 / GIB:.1f}G"

    def describe(self) -> str:
        free = self.free_bytes / GIB
        total = self.total_bytes / GIB
        share = f"{self.free_percent:.1f}% free"
        return f"{share} ({free:.1f}G of {total:.0f}G) on {self.path}"


def read(path: str) -> Reading:
    stats = os.statvfs(path)
    return Reading(
        path=path,
        free_bytes=stats.f_bavail * stats.f_frsize,
        total_bytes=stats.f_blocks * stats.f_frsize,
    )
