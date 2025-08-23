import math, re
def shannon_entropy(s: str) -> float:
    if not s: return 0.0
    freq = {}
    for ch in s: freq[ch] = freq.get(ch, 0) + 1
    length = len(s); ent = 0.0
    for c in freq.values():
        p = c/length
        ent -= p*math.log2(p)
    return ent
def is_domain_like(s: str) -> bool:
    if "." not in s: return False
    return bool(re.fullmatch(r"[A-Za-z0-9.-]+", s))
