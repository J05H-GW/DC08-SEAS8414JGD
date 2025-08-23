#!/usr/bin/env python3
import argparse, random, string
from pathlib import Path
def rand_legit():
    words=["alpha","beta","gamma","delta","omega","tech","data","cloud","secure","logic","micro","net","soft","green","blue","fast","smart","intel","prime","core","luna","nova","terra","astro","neo","viva","meta","vera","mega"]
    tlds=[".com",".org",".net",".io",".co",".ai",".dev",".info"]
    w=random.choice(words)+random.choice(words)
    if random.random()<0.3: w+=str(random.randint(1,999))
    return w+random.choice(tlds)
def rand_dga():
    tlds=[".biz",".info",".top",".xyz",".online",".site",".net",".com"]
    L=random.randint(10,26)
    consonants=''.join([c for c in string.ascii_lowercase if c not in "aeiou"])
    pool=consonants+consonants+string.digits+string.ascii_lowercase
    s=''.join(random.choice(pool) for _ in range(L))
    if random.random()<0.4:
        import random as R
        pos=R.sample(range(2,L-2), k=R.randint(1,2))
        s=''.join(('-' if i in pos else ch) for i,ch in enumerate(s))
    return s+random.choice(tlds)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--out", default="data/dga_synth.csv")
    ap.add_argument("--ratio_dga", type=float, default=0.5)
    a=ap.parse_args()
    n_dga=int(a.n*a.ratio_dga); n_leg=a.n-n_dga
    out=Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        f.write("domain,label\n")
        for _ in range(n_leg): f.write(f"{rand_legit()},legit\n")
        for _ in range(n_dga): f.write(f"{rand_dga()},dga\n")
    print(f"[✓] Wrote {out} with {n_leg} legit and {n_dga} dga.")
if __name__=="__main__":
    random.seed(1337); main()
