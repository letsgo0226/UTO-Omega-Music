import itertools,json,math
T=(0,2,4,2,0,2,4,2)
def candidates():
 for d in range(3):
  for p in itertools.product(range(5),repeat=d+1):
   yield ('poly',p),tuple(sum(a*n**i for i,a in enumerate(p))%5 for n in range(8)),3*len(p)+3
 for j,a in enumerate((math.sqrt(2),math.sqrt(3),(math.sqrt(5)-1)/2)):
  for k in range(5):
   yield ('rotation',(j,k)),tuple(int(5*((n*a+k/5)%1)) for n in range(8)),6
 for a,b in itertools.product(range(5),repeat=2):
  x=a;y=[]
  for n in range(8):
   y.append(x);x=(b*x+1)%5
  yield ('recurrence',(a,b)),tuple(y),6
def score(y,c):return c+sum(abs(a-b) for a,b in zip(T,y))
def solve():
 rows=[(score(y,c),name) for name,y,c in candidates()];return {'count':len(rows),'winner':min(rows)}
def verify(cert):
 rows=list(candidates());w=cert['winner'];return cert['count']==len(rows) and any((score(y,c),name)==w for name,y,c in rows) and all((score(y,c),name)>=w for name,y,c in rows)
if __name__=='__main__':
 c=solve();assert verify(c);assert not verify(dict(c,count=0));assert not verify(dict(c,winner=(-1,c['winner'][1])));print(json.dumps(c))
