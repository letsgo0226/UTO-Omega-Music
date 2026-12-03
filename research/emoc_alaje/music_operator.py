import math, wave, struct, sys

def bits(n):
    return [math.isqrt(2*(k+1)**2)-math.isqrt(2*k*k)-1 for k in range(n)]

def score(n):
    return [60+7*b for b in bits(n)]

def render(path,n=64):
    if not 1<=n<=256: raise ValueError('bounded notes')
    rate=22050; length=rate//2
    with wave.open(path,'wb') as w:
        w.setparams((1,2,rate,0,'NONE','not compressed'))
        for p in score(n):
            f=440*2**((p-69)/12)
            data=[]
            for j in range(length):
                t=j/rate; e=min(1,j/220,(length-1-j)/1100)
                y=e*(.25*math.sin(2*math.pi*f*t)+.08*math.sin(4*math.pi*f*t)+.12*math.sin(2*math.pi*130.8128*t)+.07*math.sin(2*math.pi*164.8138*t))
                data.append(int(32767*y))
            w.writeframes(struct.pack('<%dh'%length,*data))

def test():
    from decimal import Decimal,localcontext
    with localcontext() as c:
        c.prec=60; a=Decimal(2).sqrt()
        expected=[int((k+1)*a)-int(k*a)-1 for k in range(10000)]
    assert bits(10000)==expected
    assert [(p-60)//7 for p in score(10000)]==expected
    assert sum(expected)==math.isqrt(2*10000**2)-10000
    print('PASS: 10000 symbols, pitch roundtrip, telescoping sum')
if __name__=='__main__':
    test();render(sys.argv[1])
