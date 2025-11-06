from collections import Counter
from typing import List, Tuple

class StatisztikaNM:
    def __init__(self, adatok: List[float] | None = None):
        self.adatok: List[float] = list(adatok) if adatok else []

    def frissit(self, uj_adatok: List[float]) -> None:
        self.adatok.extend(uj_adatok)

    def atlag(self) -> float:
        return sum(self.adatok) / len(self.adatok) if self.adatok else 0.0

    def median(self) -> float:
        n = len(self.adatok)
        if n == 0:
            return 0.0
        r = sorted(self.adatok)
        k = n // 2
        return r[k] if n % 2 == 1 else (r[k - 1] + r[k]) / 2

    def modusz(self) -> float:
        if not self.adatok:
            return 0.0
        return Counter(self.adatok).most_common(1)[0][0]

    def minimum(self) -> float:
        return min(self.adatok) if self.adatok else 0.0

    def maximum(self) -> float:
        return max(self.adatok) if self.adatok else 0.0

    def gyakorisag(self) -> List[Tuple[float, int]]:
        return Counter(self.adatok).most_common()

def normalizal_nm(adatok: List[float]) -> List[float]:
    if not adatok:
        return []
    mn, mx = min(adatok), max(adatok)
    if mx == mn:
        return [0.0 for _ in adatok]
    return [(x - mn) / (mx - mn) for x in adatok]
