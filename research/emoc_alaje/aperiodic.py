import sys,math,json
S="import sys,math,json\nS=%r\nif len(sys.argv)==1:print(S%%S,end='')\nelse:\n n=int(sys.argv[1]);assert 0<=n<=100000\n f=lambda k:math.isqrt(2*k*k)\n print(json.dumps([f(k+1)-f(k)-1 for k in range(n)]))\n"
if len(sys.argv)==1:print(S%S,end='')
else:
 n=int(sys.argv[1]);assert 0<=n<=100000
 f=lambda k:math.isqrt(2*k*k)
 print(json.dumps([f(k+1)-f(k)-1 for k in range(n)]))
