from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass
class Variant:
    chrom: str
    position: int
    ref: str
    alt: str
    quality: float
    depth: int
    allele_freq: float
    passed: bool = True
    flags: list[str] = None

    def __post_init__(self):
        self.flags = self.flags or []

    def flag(self, reason: str):
        self.passed = False
        self.flags.append(reason)


# --- Chain of Responsibility ---
class VariantFilter(ABC):
    def __init__(self):
        self._next: VariantFilter | None = None

    def set_next(self, nxt: VariantFilter) -> VariantFilter:
        self._next = nxt
        return nxt

    def handle(self, variant: Variant) -> Variant:
        if self._next:
            return self._next.handle(variant)
        return variant

    @abstractmethod
    def apply(self, variant: Variant) -> Variant:
        pass

    def __call__(self, variant: Variant) -> Variant:
        variant = self.apply(variant)
        return self.handle(variant)


class QualityFilter(VariantFilter):
    def __init__(self, min_quality: float = 30.0):
        super().__init__()
        self.min_quality = min_quality

    def apply(self, variant: Variant) -> Variant:
        if variant.quality < self.min_quality:
            variant.flag(f"LOW_QUALITY({variant.quality:.1f}<{self.min_quality})")
        return variant


class DepthFilter(VariantFilter):
    def __init__(self, min_depth: int = 10):
        super().__init__()
        self.min_depth = min_depth

    def apply(self, variant: Variant) -> Variant:
        if variant.depth < self.min_depth:
            variant.flag(f"LOW_DEPTH({variant.depth}<{self.min_depth})")
        return variant


class AlleleFrequencyFilter(VariantFilter):
    def __init__(self, min_af: float = 0.05, max_af: float = 0.95):
        super().__init__()
        self.min_af = min_af
        self.max_af = max_af

    def apply(self, variant: Variant) -> Variant:
        af = variant.allele_freq
        if not (self.min_af <= af <= self.max_af):
            variant.flag(f"AF_OUT_OF_RANGE({af:.3f})")
        return variant


# --- Builder ---
class PipelineBuilder:
    def __init__(self):
        self._head: VariantFilter | None = None
        self._tail: VariantFilter | None = None

    def add_filter(self, f: VariantFilter) -> PipelineBuilder:
        if not self._head:
            self._head = f
            self._tail = f
        else:
            self._tail.set_next(f)
            self._tail = f
        return self

    def build(self) -> VariantFilter:
        if not self._head:
            raise ValueError("Pipeline vacío")
        return self._head


# --- Uso ---
pipeline = (
    PipelineBuilder()
    .add_filter(QualityFilter(min_quality=30))
    .add_filter(DepthFilter(min_depth=10))
    .add_filter(AlleleFrequencyFilter(min_af=0.05, max_af=0.95))
    .build()
)

variants = [
    Variant("chr1", 12345, "A", "G", quality=45.0, depth=20, allele_freq=0.35),
    Variant("chr1", 67890, "C", "T", quality=18.0, depth=5,  allele_freq=0.02),
    Variant("chr2", 11111, "G", "A", quality=60.0, depth=30, allele_freq=0.50),
]

for v in variants:
    result = pipeline(v)
    status = "PASS" if result.passed else f"FAIL {result.flags}"
    print(f"chr{v.chrom}:{v.position} {v.ref}>{v.alt} → {status}")
