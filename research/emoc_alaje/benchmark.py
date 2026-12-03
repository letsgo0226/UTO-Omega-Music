import json
from itertools import product

TARGET = (0, 2, 4, 2, 0, 2, 4, 2)
def solve():
    candidates = []
    for a,b,c in product(range(5), repeat=3):
        pred = tuple((a+b*n+c*n*n)%5 for n in range(len(TARGET)))
        candidates.append((sum(abs(x-y) for x,y in zip(pred,TARGET)),a,b,c))
    return {"scope":"synthetic quadratic mod 5", "count":len(candidates), "winner":list(min(candidates))}

def verify(cert):
    if cert.get("scope") != "synthetic quadratic mod 5" or cert.get("count") != 125:
        return False
    best = None
    for a in range(5):
        for b in range(5):
            for c in range(5):
                score = sum(abs(TARGET[i]-(a+b*i+c*i*i)%5) for i in range(8))
                item = [score,a,b,c]
                if best is None or item < best:
                    best = item
    return cert.get("winner") == best

if __name__ == "__main__":
    cert = solve()
    assert verify(cert)
    assert not verify(dict(cert, winner=[-1,0,0,0]))
    assert not verify(dict(cert, count=124))
    print(json.dumps(cert))
