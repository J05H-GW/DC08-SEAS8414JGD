from typing import Dict, List, Tuple
def humanize_feature(n:str)->str:
    m={'length':'Domain length','entropy':'Shannon entropy (character randomness)',
       'digit_ratio':'Ratio of digits','vowel_ratio':'Ratio of vowels','has_hyphen':'Presence of hyphen',
       'unique_chars':'Number of unique characters','consonant_run_max':'Longest consonant sequence',
       'char_diversity':'Character-set diversity'}
    return m.get(n,n)
def summarize_contributions(contrib_row:Dict[str,float], topk:int=3)->Dict[str,List[Tuple[str,float,str]]]:
    d={k:v for k,v in contrib_row.items() if k.lower()!='biasterm'}
    pos=sorted([(k,v) for k,v in d.items() if v>=0], key=lambda x:x[1], reverse=True)[:topk]
    neg=sorted([(k,v) for k,v in d.items() if v<0], key=lambda x:x[1])[:topk]
    def ann(item):
        k,v=item; hint=''
        if k=='entropy' and v>0: hint='High entropy suggests algorithmic randomness typical of DGAs.'
        elif k=='digit_ratio' and v>0: hint='A large fraction of digits can indicate synthetic names.'
        elif k=='vowel_ratio' and v<0: hint='Human-readable domains often have more vowels.'
        elif k=='consonant_run_max' and v>0: hint='Long runs of consonants appear less pronounceable.'
        elif k=='length' and v>0: hint='Very long domains are sometimes generated to avoid collisions.'
        elif k=='has_hyphen' and v>0: hint='Hyphens are frequently used in algorithmic combinations.'
        elif k=='char_diversity' and v>0: hint='High diversity may indicate randomized strings.'
        return (humanize_feature(k), float(v), hint)
    return {'risk_drivers':[ann(x) for x in pos], 'benign_signals':[ann(x) for x in neg]}
