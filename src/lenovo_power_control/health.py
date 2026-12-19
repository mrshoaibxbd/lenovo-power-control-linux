from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Health:
    ratio: float
    indicator: float
    loss: float


def capacity(full, design) -> Health | None:
    if not all(isinstance(v, (float, int)) and isfinite(v) and v > 0 for v in (full, design)):
        return None
    ratio = full / design * 100
    if not isfinite(ratio):
        return None
    return Health(ratio, min(100, ratio), max(0, 100 - ratio))
