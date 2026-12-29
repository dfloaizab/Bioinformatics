from __future__ import annotations
from abc import ABC, abstractmethod

class BioSequence(ABC):
    """    
    Abstract base class for all biological sequences.
    """
    def __init__(this, seq:str, organism:str="unknown"):
        this._seq = seq.upper()
        this._organism = organism

    @property
    def sequence(this):
        return this._seq
    
    @abstractmethod
    def complement(this) -> "BioSequence":
        """
        Return the complementary (and reverse-complementary) sequence.
        The exact meaning depends on the molecule type:
        - DNA  → reverse complement (A↔T, C↔G, reversed)
        - RNA  → reverse complement (A↔U, C↔G, reversed)
        - Protein → not defined biologically; subclass should raise.
        """
        pass
    
    def gc_content(this) -> float:
        """
        Calculate the GC content of the sequence.
        GC content is the fraction of nucleotides that are guanine (G)
        or cytosine (C).  It is widely used as a quality indicator and
        for primer design.
        """
        gc = this._seq.count('G') + this._seq.count("C")
        return gc / len(this._seq) if this._seq else 0.0
    
    
    def find_motif(this, motif:str) -> list[int]:
        """
        Find all starting positions of a motif within the sequence.
        Uses a sliding-window search (O(n·m) time).  For production use
        consider the Boyer-Moore or KMP (Knuth-Morris-Pratt) algorithm for longer sequences.
        """
        motif = motif.upper()
        return [i for i in range(len(this._seq)) if this._seq.startswith(motif,i)]
