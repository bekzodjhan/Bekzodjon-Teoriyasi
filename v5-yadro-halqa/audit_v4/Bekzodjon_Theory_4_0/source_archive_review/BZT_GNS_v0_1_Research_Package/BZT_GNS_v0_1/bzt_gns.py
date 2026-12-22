#!/usr/bin/env python3
"""BZT-GNS v0.1: unlimited-length (arbitrary precision) base-12 digit network prototype.

The network is a canonical directed path of place-nodes. Each node stores one
BZT digit; edges link adjacent place indices. Extra visual cross-links do not
change numeric value and are intentionally excluded from the canonical encoding.
"""
from __future__ import annotations
import argparse, json, random

BASE = 12
MAX_DIGIT = BASE - 1
TOKENS = [f"{{{i:02d}}}" for i in range(BASE)]
TOKEN_TO_VALUE = {t:i for i,t in enumerate(TOKENS)}
NAMES = ["Null","Aru","Beka","Cira","Doru","Esha","Faro","Gelu","Hira","Ivo","Jora","Kelu"]

def trim(d):
    while len(d) > 1 and d[-1] == 0:
        d.pop()
    return d

def int_to_digits(n: int) -> list[int]:
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("Input must be an integer")
    if n < 0:
        raise ValueError("v0.1 supports non-negative integers only")
    if n == 0:
        return [0]
    out=[]
    while n:
        n, r = divmod(n, BASE)
        out.append(r)
    return out  # least-significant digit first

def digits_to_int(d: list[int]) -> int:
    if not isinstance(d, list) or not d:
        raise ValueError("digit sequence must be a non-empty list")
    if any(not isinstance(x, int) or isinstance(x, bool) or x < 0 or x >= BASE for x in d):
        raise ValueError("Each BZT digit must be an integer in 0..11")
    n=0
    for x in reversed(trim(d[:])):
        if not isinstance(x, int) or x < 0 or x >= BASE:
            raise ValueError("Each BZT digit must be in 0..11")
        n = n*BASE + x
    return n

def encode_digits(d: list[int]) -> str:
    if not isinstance(d, list) or not d:
        raise ValueError("digit sequence must be a non-empty list")
    if any(not isinstance(x, int) or isinstance(x, bool) or x < 0 or x >= BASE for x in d):
        raise ValueError("Each BZT digit must be an integer in 0..11")
    return "".join(TOKENS[x] for x in reversed(trim(d[:])))

def encode(n: int) -> str:
    d=int_to_digits(n)
    return encode_digits(d)

def parse(s: str) -> list[int]:
    if not s or len(s)%4:
        raise ValueError("BZT string must be a non-empty sequence of 4-character digit tokens")
    msd=[]
    for i in range(0,len(s),4):
        t=s[i:i+4]
        if t not in TOKENS:
            raise ValueError(f"Unknown BZT digit token: {t}")
        msd.append(TOKEN_TO_VALUE[t])
    # Canonical form disallows leading zero unless the number is zero.
    if len(msd)>1 and msd[0]==0:
        raise ValueError("Non-canonical BZT numeral: leading zero")
    return list(reversed(msd))

def decode(s: str) -> int:
    return digits_to_int(parse(s))

def add_digits(a,b):
    out=[]; carry=0
    for i in range(max(len(a),len(b))):
        t=(a[i] if i<len(a) else 0)+(b[i] if i<len(b) else 0)+carry
        out.append(t%BASE); carry=t//BASE
    if carry: out.append(carry)
    return trim(out)

def compare_digits(a,b):
    a=trim(a[:]); b=trim(b[:])
    if len(a)!=len(b): return -1 if len(a)<len(b) else 1
    for x,y in zip(reversed(a),reversed(b)):
        if x!=y: return -1 if x<y else 1
    return 0

def subtract_digits(a,b):
    if compare_digits(a,b)<0: raise ValueError("Subtraction v0.1 requires left >= right")
    out=[]; borrow=0
    for i in range(len(a)):
        t=a[i]-(b[i] if i<len(b) else 0)-borrow
        borrow=1 if t<0 else 0
        if borrow: t+=BASE
        out.append(t)
    if borrow: raise AssertionError("borrow invariant failed")
    return trim(out)

def multiply_digits(a,b):
    out=[0]*(len(a)+len(b)+1)
    for i,x in enumerate(a):
        carry=0
        for j,y in enumerate(b):
            t=out[i+j]+x*y+carry
            out[i+j]=t%BASE
            carry=t//BASE
        k=i+len(b)
        while carry:
            t=out[k]+carry
            out[k]=t%BASE
            carry=t//BASE
            k+=1
    return trim(out)

def divmod_digits(a,b):
    if compare_digits(b,[0])==0: raise ZeroDivisionError("BZT division by zero")
    # Long division from most-significant digit; remainder is maintained as BZT digits.
    q_msd=[]; rem=[0]
    for digit in reversed(a):
        rem = trim([digit] + rem)  # rem*12 + digit in little-endian
        lo=0
        while compare_digits(rem,b)>=0:
            rem=subtract_digits(rem,b); lo+=1
        q_msd.append(lo)
    q_lsd=trim(list(reversed(q_msd)))
    return q_lsd, trim(rem)

def add(a,b): return encode_digits(add_digits(parse(a),parse(b)))
def subtract(a,b): return encode_digits(subtract_digits(parse(a),parse(b)))
def multiply(a,b): return encode_digits(multiply_digits(parse(a),parse(b)))
def divide(a,b):
    q,r=divmod_digits(parse(a),parse(b))
    return encode_digits(q), encode_digits(r)

def to_network(s: str) -> dict:
    parse(s)  # validate canonical token sequence before constructing nodes
    d_msd=[TOKENS.index(s[i:i+4]) for i in range(0,len(s),4)]
    nodes=[{"id":f"p{i}","place":len(d_msd)-1-i,"digit":v,"glyph":TOKENS[v],"weight":"12^"+str(len(d_msd)-1-i)} for i,v in enumerate(d_msd)]
    edges=[{"from":f"p{i}","to":f"p{i+1}","kind":"place-order"} for i in range(len(nodes)-1)]
    return {"system":"BZT-GNS","version":"0.1","base":12,"nodes":nodes,"edges":edges}

def tests():
    rng=random.Random(20261221)
    cases=[0,1,11,12,143,144,10**99,10**300,2**2048]
    for n in cases: assert decode(encode(n))==n
    for _ in range(500):
        a=rng.randrange(10**60); b=rng.randrange(10**40)
        ea,eb=encode(a),encode(b)
        assert decode(add(ea,eb))==a+b
        if a>=b: assert decode(subtract(ea,eb))==a-b
        assert decode(multiply(ea,eb))==a*b
        if b:
            q,r=divide(ea,eb)
            assert decode(q)==a//b and decode(r)==a%b
    print("PASS: boundary cases including 10^300 and 2^2048; 500 arithmetic property tests")

def main():
    p=argparse.ArgumentParser()
    sp=p.add_subparsers(dest="cmd",required=True)
    sp.add_parser("test")
    e=sp.add_parser("encode"); e.add_argument("integer",type=int)
    d=sp.add_parser("decode"); d.add_argument("bzt")
    n=sp.add_parser("network"); n.add_argument("bzt"); n.add_argument("--out",default="network.json")
    for cmd in ("add","subtract","multiply","divide"):
        q=sp.add_parser(cmd); q.add_argument("left"); q.add_argument("right")
    a=p.parse_args()
    if a.cmd=="test": tests()
    elif a.cmd=="encode": print(encode(a.integer))
    elif a.cmd=="decode": print(decode(a.bzt))
    elif a.cmd=="network":
        obj=to_network(a.bzt); open(a.out,"w",encoding="utf-8").write(json.dumps(obj,indent=2)); print(a.out)
    elif a.cmd=="add": print(add(a.left,a.right))
    elif a.cmd=="subtract": print(subtract(a.left,a.right))
    elif a.cmd=="multiply": print(multiply(a.left,a.right))
    elif a.cmd=="divide":
        q,r=divide(a.left,a.right); print("quotient:",q); print("remainder:",r)

if __name__=="__main__": main()
