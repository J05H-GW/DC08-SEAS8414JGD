from __future__ import annotations
import string
from dataclasses import dataclass
from .utils import shannon_entropy
VOWELS=set("aeiou"); ALPHANUM=set(string.ascii_lowercase+string.digits)
@dataclass
class DomainFeatures:
    length:int; entropy:float; digit_ratio:float; vowel_ratio:float; has_hyphen:int
    unique_chars:int; consonant_run_max:int; char_diversity:float
    def to_row(self)->dict:
        return {k:getattr(self,k) for k in vars(self)}
def longest_consonant_run(s:str)->int:
    m=0;c=0
    for ch in s:
        if ch.isalpha() and ch.lower() not in VOWELS: c+=1; m=max(m,c)
        else: c=0
    return m
def compute_features(domain:str)->DomainFeatures:
    d=domain.strip().lower(); length=len(d); ent=shannon_entropy(d)
    digits=sum(ch.isdigit() for ch in d); vowels=sum(ch in VOWELS for ch in d)
    uniq=len(set(d)); hyphen=1 if "-" in d else 0; cons=longest_consonant_run(d)
    div=(uniq/length) if length else 0.0
    return DomainFeatures(length, ent, (digits/length) if length else 0.0,
                          (vowels/length) if length else 0.0, hyphen, uniq, cons, div)
