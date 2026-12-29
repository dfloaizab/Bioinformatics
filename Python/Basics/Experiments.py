# --- MODEL ---
from dataclasses import dataclass, field
from datetime import date

@dataclass
class Sample:
    sample_id: str
    organism: str
    collection_date: date
    sequences: list = field(default_factory=list)

    def add_sequence(self, seq):
        self.sequences.append(seq)

    def stats(self) -> dict:
        if not self.sequences:
            return {}
        lengths = [len(s) for s in self.sequences]
        gc_vals = [s.gc_content() for s in self.sequences]
        return {
            "n_sequences": len(self.sequences),
            "avg_length": sum(lengths) / len(lengths),
            "avg_gc": sum(gc_vals) / len(gc_vals),
        }


class ExperimentRepository:
    """Patrón Repository: abstrae el almacenamiento de muestras"""
    def __init__(self):
        self._store: dict[str, Sample] = {}

    def save(self, sample: Sample):
        self._store[sample.sample_id] = sample

    def find_by_id(self, sid: str) -> Sample | None:
        return self._store.get(sid)

    def find_by_organism(self, organism: str) -> list[Sample]:
        return [s for s in self._store.values() if s.organism == organism]

    def all(self) -> list[Sample]:
        return list(self._store.values())


# --- VIEW ---
class ExperimentView:
    def show_sample(self, sample: Sample):
        stats = sample.stats()
        print(f"\n=== Muestra: {sample.sample_id} ===")
        print(f"  Organismo   : {sample.organism}")
        print(f"  Fecha       : {sample.collection_date}")
        if stats:
            print(f"  Secuencias  : {stats['n_sequences']}")
            print(f"  Long. media : {stats['avg_length']:.1f} nt")
            print(f"  GC medio    : {stats['avg_gc']:.2%}")
        else:
            print("  Sin secuencias registradas.")

    def show_list(self, samples: list[Sample]):
        if not samples:
            print("No se encontraron muestras.")
            return
        for s in samples:
            print(f"  [{s.sample_id}] {s.organism} — {s.collection_date}")

    def show_error(self, msg: str):
        print(f"[ERROR] {msg}")


# --- CONTROLLER ---
class ExperimentController:
    def __init__(self, repo: ExperimentRepository, view: ExperimentView):
        self._repo = repo
        self._view = view

    def register_sample(self, sid: str, organism: str, cdate: date) -> Sample:
        sample = Sample(sid, organism, cdate)
        self._repo.save(sample)
        return sample

    def add_sequence_to_sample(self, sid: str, seq):
        sample = self._repo.find_by_id(sid)
        if not sample:
            self._view.show_error(f"Muestra '{sid}' no encontrada.")
            return
        sample.add_sequence(seq)

    def show_sample_report(self, sid: str):
        sample = self._repo.find_by_id(sid)
        if not sample:
            self._view.show_error(f"Muestra '{sid}' no encontrada.")
            return
        self._view.show_sample(sample)

    def list_by_organism(self, organism: str):
        results = self._repo.find_by_organism(organism)
        self._view.show_list(results)
