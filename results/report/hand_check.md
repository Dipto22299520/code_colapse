# Structural clusters: hand check

For each cluster mark whether its solutions share one approach (Y/N), and whether any
two clusters on a task should be merged. Clusters are ordered by size.

## p03310 (222 solutions, 46 clusters)

### cluster 0: 55% of solutions | same approach? [ ]

`b:abs b:max b:min c:for c:maxmin c:nested_loop c:while`

```python
# s015073942
INF = 2 * 10**5 * 10**9
n = int(input())
a = map(int,input().split())
s = [0]
for x in a:
    s.append(s[-1]+x)
ans = INF
p1 = 1
p = 2
p2 = 3
def update():
    global ans
    if p1 < p and p2 < n:
        ans = min(ans , max(s[p1],s[p]-s[p1],s[p2]-s[p],s[n]-s[p2]) -  min(s[p1],s[p]-s[p1],s[p2]-s[p],s[n]-s[p2]) )
    if p2 < n and p1 - 1 >= 1:
        ans = min(ans , max(s[p1-1],s[p]-s[p1-1],s[p2]-s[p],s[n]-s[p2]) -  min(s[p1-1],s[p]-s[p1-1],s[p2]-s[p],s[n]-s[p2]) )
    if p1 < p and p2-1 >= p:
        ans = min(ans , max(s[p1],s[p]-s[p1],s[p2-1]-s[p],s[n]-s[p2-1]) -  min(s[p1],s[p]-s[p1],s[p2-1]-s[p],s[n]-s[p2-1]) )
    if p1-1 >= 1 and p2-1 >= p:
        ans = min(ans , max(s[p1-1],s[p]-s[p1-1],s[p2-1]-s[p],s[n]-s[p2-1]) -  min(s[p1-1],s[p]-s[p1-1],s[p2-1]-s[p],s[n]-s[p2-1]) ) 
while p2 < n and s[p2] - s[p] < s[n] - s[p2]:
    p2 += 1
update()
while True:
    p += 1
    if p + 1 >= n:
        break
    while p1 < p and s[p1] < s[p] - s[p1]:
        p1 += 1
    while p2 < n and s[p2] - s[p] < s[n] - s[p2]:
        p2 += 1
    update()
print(ans)
```

```python
# s428486782
n = int(input())
a = list(map(int, input().split()))

# The 'acc' stands for accumulation.
acc = []
acc.append(a[0])
for i in range(n - 1):
    acc.append(acc[i] + a[i + 1])

# b: border, s: sum
s = [0, 0, 0, 0]
b0 = 0
b2 = 2
score = []
for b1 in range(1, n - 2):
    for i in range(b1 - b0 - 1):
        b0 = b0 + 1
        if (abs(acc[b1] - acc[b0] * 2) > abs(acc[b1] - acc[b0 - 1] * 2)):
            b0 = b0 - 1
            break
    s[0] = acc[b0]
    s[1] = acc[b1] - acc[b0]

    for i in range(n - b2 - 2):
        b2 = b2 + 1
        if (abs(acc[n - 1] - acc[b2] * 2 + acc[b1]) > abs(acc[n - 1] - acc[b2 - 1] * 2 + acc[b1])):
            b2 = b2 - 1
            break
    s[2] = acc[b2] - acc[b1]
    s[3] = acc[n - 1] - acc[b2]

    score.append(max(s) - min(s))

print(min(score))
```

### cluster 1: 8% of solutions | same approach? [ ]

`b:max b:min c:for c:maxmin c:nested_loop c:while f:itertools.accumulate m:itertools`

```python
# s548405582
from itertools import accumulate


def run(n, a):
    # sum_a = [sum(a[0:i+1]) for i in range(n)]
    sum_a = list(accumulate(a))
    li = 0
    ri = 2
    t = sum_a[-1]
    diff = sum_a[-1]
    # 真ん中の切れ込みを順に変更
    # 左の切れ込みの位置はiに対して単調増加
    # 左の切れ込みで真ん中の項を移動するかどうかは、
    # 真ん中の項を除いて、小さい方に入れる
    # ただし単調増加なので、左の切れ込みの左側が
    # 小さいときに真ん中を左の切れ込みの左側に入れる
    # 右も同様に考える
    for i in range(1, n-2):
        while sum_a[i] > sum_a[li+1] + sum_a[li]:
            li += 1
        while t + sum_a[i] > sum_a[ri+1] + sum_a[ri]:
            ri += 1
        p = sum_a[li]
        q = sum_a[i] - p
        r = sum_a[ri] - q - p
        s = t - sum_a[ri]
        diff = min(diff, max(p, q, r, s) - min(p, q, r, s))
    return diff


def read_line():
    n = int(input())
    a = list(map(int, input().split()))
    return (n, a)


def main():
    n, a = read_line()
    print(run(n, a))


if __name__ == '__main__':
    main()
```

```python
# s562775345
import sys
sys.setrecursionlimit(100000000)
input = sys.stdin.readline
MOD = 10 ** 9 + 7
INF = 10 ** 15
from itertools import accumulate

def equal_l(cumsum,i):
    f = lambda j:abs(cumsum[i + 1] - 2*cumsum[j])
    l = 1
    r = i + 1
    while r - l > 1:
        mid = (l + r)//2
        if f(mid) - f(mid - 1) >= 0:
            r = mid
        else:
            l = mid
    #print('equeal_l:{0},{1}'.format(l,r))
    return cumsum[i + 1] - cumsum[l],cumsum[l]

def equal_r(cumsum,i,N):
    f = lambda j:abs(cumsum[-1] - cumsum[i + 1] - 2*(cumsum[j] - cumsum[i + 1]))
    l = i + 2
    r = N
    while r - l > 1:
        mid = (l + r)//2
        if f(mid) -  f(mid - 1) >= 0:
            r = mid
        else:
            l = mid
    #print('equeal_r:{0},{1}'.format(l,r))
    return  cumsum[-1] - cumsum[l],cumsum[l] - cumsum[i + 1]

def main():
    N = int(input())
    A = list(map(int,input().split()))
    cumsum = list(accumulate([0] + A))
    ans = INF
    for i in range(1,N - 2):
        a,b = equal_l(cumsum,i)
        c,d = equal_r(cumsum,i,N)
        ret = max(a,b,c,d) - min(a,b,c,d)
        ans = min(ans,ret)
    print(ans)
    
if __name__ == '__main__':
    main()
```

### cluster 2: 4% of solutions | same approach? [ ]

`b:abs b:max b:min b:sum c:maxmin c:nested_loop c:slice c:while`

```python
# s262867736
N = int(input())
As = list(map(int, input().split()))

ans = float('inf')
iB, iD = 1, 3
(P, Q, R), S = As[:3], sum(As[3:])

# 真ん中の区切りを全通り試す
for iC in range(2, N - 1):
    while P < Q and As[iB] <= Q - P:
        P += As[iB]
        Q -= As[iB]
        iB += 1

    while R < S and As[iD] <= S - R:
        R += As[iD]
        S -= As[iD]
        iD += 1

    ans = min(ans, max(P, Q, R, S) - min(P, Q, R, S))

    Q += As[iC]
    R -= As[iC]

print(ans)
```

```python
# s965885508
def main():
    num = int(input())
    data = list(map(int, input().split()))

    l, c, r = 1, 2, 3
    P = sum(data[:l])
    Q = sum(data[l:c])
    R = sum(data[c:r])
    S = sum(data[r:])

    ans = max(P, Q, R, S) - min(P, Q, R, S)

    while c <= num-2:
        while True:
            if abs(P-Q) < abs((P+data[l])-(Q-data[l])):
                break

            if l == c-1:
                break

            P += data[l]
            Q -= data[l]
            l += 1

        while True:
            if abs(R-S) < abs((R+data[r])-(S-data[r])):
                break
            if r == num-1:
                break

            R += data[r]
            S -= data[r]
            r += 1

        ans = min(max(P,Q,R,S)- min(P,Q,R,S), ans)

        # centerについて調整
        Q += data[c]
        R -= data[c]
        c += 1

    print(ans)

if __name__ == '__main__':
    main()
```

### cluster 3: 4% of solutions | same approach? [ ]

`b:abs b:min b:sorted c:for c:maxmin c:nested_loop c:slice c:sort c:while m:itertools`

```python
# s487697316
import sys
from itertools import accumulate

n, *a = map(int, sys.stdin.read().split())

def main():
    ans = float('inf')
    left = 0; right = 2
    p = a[0]; q = 0; r = sum(a[1:3]); s = sum(a[3:])
    for c in range(1, n-2):
        q += a[c]; r -= a[c]
        while left < c - 1:
            nex = a[left+1]
            if abs((q - nex) - (p + nex)) <= abs(q - p):
                q -= nex; p += nex
                left += 1
            else:
                break  
        
        while right < n - 2:
            nex = a[right+1]
            if abs((s - nex) - (r + nex)) <= abs(s - r):
                s -= nex; r += nex
                right += 1
            else:
                break

        res = sorted([p, q, r, s])
        ans = min(ans, res[-1] - res[0])

    return ans

if __name__ == '__main__':
    ans = main()
    print(ans)
```

```python
# s403847084
# 累積和, 尺取り法
from itertools import accumulate
_ = int(input())
*a, = accumulate(map(int,input().split()))
l,r,e,ans = 0, 2, a[-1], a[-1]
for m in a[1:-2]:
    # 右部分列を極力等しくしたい
    while a[r] - m < e - a[r+1]:
        r += 1
    # 左部分列を極力等しくしたい
    while a[l] < m - a[l+1]:
        l += 1
    tmp = sorted([ a[l], m-a[l], a[r]-m, e-a[r] ])
    ans = min(ans, tmp[-1]-tmp[0] )
print(ans)
```

### cluster 4: 1% of solutions | same approach? [ ]

`a:sort b:abs b:min c:for c:maxmin c:nested_loop c:sort c:while`

```python
# s767247654
import sys

n = int(input())
a = list(map(int, input().split()))
aa = [0]
for i in range(n):
    aa.append(aa[i] + a[i])

ans = sys.maxsize

def getdiff(left, center, right):
    return abs((aa[center] - aa[left]) - (aa[right] - aa[center]))

L = 1
R = 3

for C in range(2, n):
    while L + 1 < C and getdiff(0, L, C) > getdiff(0, L + 1, C):
        L += 1
    while R + 1 < n and getdiff(C, R, n) > getdiff(C, R + 1, n):
        R += 1
    pqrs = [aa[L], aa[C] - aa[L], aa[R] - aa[C], aa[n] - aa[R]]
    pqrs.sort()
    ans = min(ans, pqrs[3] - pqrs[0])

print(ans)
```

```python
# s101079543
import sys
 
n = int(input())
a = list(map(int, input().split()))
aa = [0]
for i in range(n):
    aa.append(aa[i] + a[i])
 
ans = sys.maxsize
 
def getdiff(left, center, right):
    return abs((aa[center] - aa[left]) - (aa[right] - aa[center]))
 
L = 1
R = 3
 
for C in range(2, n):
    while L + 1 < C and getdiff(0, L, C) > getdiff(0, L + 1, C):
        L += 1
    while R + 1 < n and getdiff(C, R, n) > getdiff(C, R + 1, n):
        R += 1
    pqrs = [aa[L], aa[C] - aa[L], aa[R] - aa[C], aa[n] - aa[R]]
    pqrs.sort()
    ans = min(ans, pqrs[3] - pqrs[0])
 
print(ans)
```

### cluster 5: 1% of solutions | same approach? [ ]

`b:abs b:enumerate b:max b:min b:sorted c:comprehension c:for c:lambda c:maxmin c:slice c:sort f:bisect.bisect_left f:itertools.accumulate f:itertools.islice m:bisect m:itertools`

```python
# s803690842
from itertools import accumulate, islice
from bisect import bisect_left

n = int(input())
xs = [int(x) for x in input().split()]
ys = list(accumulate(xs))
zs, total = ys[:-1], ys[-1]

rs = range(2, n-2)
v = []
for i, z in islice(enumerate(zs), 1, n-1):
    j = bisect_left(zs, z//2)
    splits = ((zs[j+k], z - zs[j+k]) for k in (-1, 0, 1) if 0 <= j+k <= i)
    a, b = min(splits, key=lambda s:abs(s[0]-s[1]))

    j = bisect_left(zs, (total - z)//2 + z)
    splits = ((zs[j+k] - z, total - zs[j+k]) for k in (-1, 0, 1) if i <= j+k <= n-2)
    c, d = min(splits, key=lambda s:abs(s[0]-s[1]))

    minn, _, _, maxx = sorted((a,b,c,d))
    v.append(maxx - minn)

print(min(v) if v else max(xs) - min(xs))
```

```python
# s202606419
from itertools import accumulate, islice
from bisect import bisect_left
 
n = int(input())
xs = [int(x) for x in input().split()]
 
ys = list(accumulate(xs))
zs, total = ys[:-1], ys[-1]
 
res = max(xs) - min(xs)
for i, z in islice(enumerate(zs), 1, n-1):
    j = bisect_left(zs, z//2)
    splits = ((zs[j+k], z - zs[j+k]) for k in (-1, 0, 1) if 0 <= j+k <= i)
    a, b = min(splits, key=lambda s:abs(s[0]-s[1]))
 
    j = bisect_left(zs, (total - z)//2 + z)
    splits = ((zs[j+k] - z, total - zs[j+k]) for k in (-1, 0, 1) if i <= j+k <= n-2)
    c, d = min(splits, key=lambda s:abs(s[0]-s[1]))
 
    minn, _, _, maxx = sorted((a,b,c,d))
    if maxx - minn < res:
        res = maxx - minn
 
print(res)
```

### cluster 6: 4% of solutions | same approach? [ ]

`b:abs b:max b:min c:for c:maxmin c:nested_loop f:bisect.bisect_left m:bisect`

```python
# s844924264
from bisect import bisect_left
n=int(input())
a=list(map(int,input().split()))
bl=[0]
for i in a:bl.append(bl[-1]+i)
br=[0]
for i in a[::-1]:br.append(br[-1]+i)
def fl(r):
  suma=bl[r+1]
  ir=bisect_left(bl,suma//2)
  ans11,ans12=bl[ir],suma-bl[ir]
  ans21,ans22=bl[ir-1],suma-bl[ir-1]
  if abs(ans11-ans12)<abs(ans21-ans22):return[ans11,ans12]
  else:return[ans21,ans22]
def fr(l):
  r=(n-1)-l
  suma=br[r+1]
  ir=bisect_left(br,suma//2)
  ans11,ans12=br[ir],suma-br[ir]
  ans21,ans22=br[ir-1],suma-br[ir-1]
  if abs(ans11-ans12)<abs(ans21-ans22):return[ans11,ans12]
  else:return[ans21,ans22]
ans=10**20
for i in range(1,n-1):
  l=i
  r=i+1
  ll,lr=fl(i)
  rl,rr=fr(i+1)
  ans=min(ans,max(ll,lr,rl,rr)-min(ll,lr,rl,rr))
print(ans)
```

```python
# s895574678
from bisect import bisect_left

N = int(input())
A = [int(i) for i in input().split()]

s = sum(A)
for i in range(1, N) :
    A[i] += A[i-1]

ret = float('inf')
for b in range(1, N - 1) :
    a = bisect_left(A, A[b] / 2)
    c = bisect_left(A, A[b] + (s - A[b]) / 2)
    for i in [a - 1, a] :
        for j in [c - 1, c] :
            if not 0 <= i < b < j < N - 1 :
                continue
            cut = [A[i], A[b] - A[i], A[j] - A[b], s - A[j]]
            ret = min(ret, max(cut) - min(cut))
            
print(ret)
```

### cluster 7: 4% of solutions | same approach? [ ]

`b:abs b:max b:min c:for c:maxmin f:itertools.accumulate m:bisect m:itertools`

```python
# s757937846
from itertools import accumulate
from bisect import *
n = int(input())
a = list(map(int, input().split()))

a = [0]+list(accumulate(a))
#print(a)
ans = 10**18
for i in range(2, n):
    b = []
    m = a[i]
    l = bisect_right(a, m/2)
    if abs(a[l]-m/2) <= abs(a[l-1]-m/2):
        b.append(a[l])
        b.append(m-a[l])
    else:
        b.append(a[l-1])
        b.append(m-a[l-1])
    r = bisect_left(a, (a[-1]+m)/2)
    if abs(a[r]-(a[-1]+m)/2) <= abs(a[r-1]-(a[-1]+m)/2):
        b.append(a[r]-m)
        b.append(a[-1]-a[r])
    else:
        b.append(a[r-1]-m)
        b.append(a[-1]-a[r-1])

    #print(b)
    ans = min(ans, max(b)-min(b))

print(ans)
```

```python
# s396211672
from itertools import accumulate
import bisect

N=int(input())
A=[int(x) for x in input().split()]
S=list(accumulate(A))

def solve(x):
  cnt=S[x]
  L=bisect.bisect_left(S,cnt/2)
  R=bisect.bisect_left(S,(cnt+S[N-1])/2)
  L2=L-1
  R2=R-1
  res=10**10
  if R < N:
    ans=[S[L],cnt-S[L],S[R]-cnt,S[N-1]-S[R]]
    ans2=[S[L2],cnt-S[L2],S[R]-cnt,S[N-1]-S[R]]
    res=min(res,max(ans)-min(ans),max(ans2)-min(ans2))
  if R2 < N:
    ans3=[S[L],cnt-S[L],S[R2]-cnt,S[N-1]-S[R2]]
    ans4=[S[L2],cnt-S[L2],S[R2]-cnt,S[N-1]-S[R2]]
    res=min(res,max(ans3)-min(ans3),max(ans4)-min(ans4))
  return res

res=10**10
for i in range(N):
  a=solve(i)
  res=min(res,a)
print(res)
```

### cluster 8: 0% of solutions | same approach? [ ]

`a:cumsum a:min c:slice c:slice_step f:numpy.abs f:numpy.array f:numpy.max f:numpy.min f:numpy.searchsorted f:numpy.vstack f:numpy.where m:numpy`

```python
# s675658478
import sys
read = sys.stdin.buffer.read
readline = sys.stdin.buffer.readline
readlines = sys.stdin.buffer.readlines

import numpy as np

N = int(readline())
A = np.array(read().split(),np.int64)

Acum = A.cumsum(); S = Acum[-1]
Acum2 = Acum+Acum
I1 = np.searchsorted(Acum2,Acum)
P1 = Acum[I1]; Q1 = Acum-P1
P2 = P1 - A[I1]; Q2 = P1+Q1-P2
P = np.where(np.abs(P1-Q1) > np.abs(P2-Q2),P2,P1); Q = P1+Q1-P

A = A[::-1]
Acum = A.cumsum(); S = Acum[-1]
Acum2 = Acum+Acum
I1 = np.searchsorted(Acum2,Acum)
P1 = Acum[I1]; Q1 = Acum-P1
P2 = P1 - A[I1]; Q2 = P1+Q1-P2
R = np.where(np.abs(P1-Q1) > np.abs(P2-Q2),P2,P1); S = P1+Q1-R

R = R[::-1]; S = S[::-1]

P,Q,R,S = P[:-1],Q[:-1],R[1:],S[1:]

PQRS = np.vstack([P,Q,R,S])

PQRS

score = np.max(PQRS,axis=0) - np.min(PQRS,axis=0)
answer = score.min()
print(answer)
```

### cluster 9: 0% of solutions | same approach? [ ]

`a:extend b:abs b:max b:min c:comprehension c:for c:maxmin c:ternary f:bisect.bisect_right f:itertools.accumulate m:bisect m:itertools`

```python
# s340752973
def d_equal_cut(N, A):
    import itertools
    import bisect

    cumsum = [0] + list(itertools.accumulate(A))  # Aの累積和

    def get_sum(left, right):
        # A[left]~A[right]の総和を得る
        return cumsum[right+1] - cumsum[left]

    def get_optimum_division(left, right):
        # A[left]~A[right]を、前後の総和の差を最小にするように分解する
        total = get_sum(left, right)
        # A[left]~A[right]の総和の半分以上になる要素の要素番号を求める
        # left, right はAの要素番号を指定しているので、
        # cumsumのために[0]をつけた分+1して、最後に-1している
        mid = bisect.bisect_right(
            cumsum, cumsum[left] + total/2, left+1, right+1) - 1

        # midがleftまたはrightと一致しないとき、真ん中の切り方は2通りある
        # (真ん中の要素を左側に入れるか右側に入れるか)ので、
        # 両方計算して差が小さな方を採用する
        diff1, diff2 = float('inf'), float('inf')
        if mid != left:
            sum_L1 = get_sum(left, mid-1)
            sum_R1 = get_sum(mid, right)
            diff1 = abs(sum_L1 - sum_R1)
        if mid != right:
            sum_L2 = get_sum(left, mid)
            sum_R2 = get_sum(mid+1, right)
            diff2 = abs(sum_L2 - sum_R2)
        return [sum_L1, sum_R1] if diff1 <= diff2 else [sum_L2, sum_R2]

    # 真ん中の区切りを全通り試す
    ans = float('inf')
    # 0~mid_cut番の要素を「左側」、mid_cut~N-1番の要素を「右側」とする
    # Aの1番からN-3番までが「左と右を分ける仕切り」になれる
    # (0, N-2, N-1番をその仕切りにすると、空な部分列ができてしまう)
    for mid_cut in range(1, (N-3) + 1):
        total = []
        total.extend(get_optimum_division(0, mid_cut))
        total.extend(get_optimum_division(mid_cut+1, N-1))
        ans = min(ans, abs(max(total) - min(total)))
    return ans

N = int(input())
A = [int(i) for i in input().split()]
print(d_equal_cut(N, A))
```

### cluster 10: 0% of solutions | same approach? [ ]

`a:format a:get_array a:query b:abs b:max b:min c:class c:for c:maxmin c:nested_loop f:bisect.bisect_left m:bisect`

```python
# s595367086
import bisect
import sys
sys.setrecursionlimit(10**9)

def mi(): return map(int,input().split())
def ii(): return int(input())
def isp(): return input().split()
def deb(text): print("-------\n{}\n-------".format(text))

class Accumulation:
    def __init__(self,X,accumfunc,init_val=0):
        self.X = X
        self.accumfunc = accumfunc

        N = len(X)
        v1 = [0] * (N+1)
        v1[0] = init_val

        for i in range(N):
            v1[i+1] = accumfunc(v1[i],X[i])

        self.v1 = v1
    
    # 0-index
    def query(self,l,r):
        return self.v1[r+1] - self.v1[l]
    
    def get_array(self):
        return self.v1

INF=10**20
def main():
    N=ii()
    A=list(mi())
    B = []
    for a in A:
        B.append(a*2)

    def add(x,y): return x+y

    acc = Accumulation(A,add)
    accB = Accumulation(B,add)

    vA = acc.get_array()
    vB = accB.get_array()

    ans = INF
    for j in range(N):
        i1 = bisect.bisect_left(vB,vA[j+1]) - 1 

        Q,P=0,INF
        for di in [-1,0,1]:
            if not 0<= i1+di < N: continue
            q,p = acc.query(i1+di+1,j), acc.query(0,i1+di)
            if abs(p-q) < abs(P-Q):
                Q,P = q,p

        S,R = 0,INF
        i2 = bisect.bisect_left(vB,vA[N]+vA[j+1]) - 1
        for di in [-1,0,1]:
            if not 0<= i2+di < N: continue
            s,r = acc.query(i2+di+1,N-1), acc.query(j+1,i2+di)
            if abs(s-r) < abs(S-R):
                S,R=s,r



        ans = min(ans,abs(max(P,Q,R,S) - min(P,Q,R,S)))


    print(ans)





if __name__ == "__main__":
    main()
```

### cluster 11: 0% of solutions | same approach? [ ]

`a:get a:items a:join b:abs b:id b:max b:min b:repr b:sum c:comprehension c:dict c:maxmin c:nested_loop c:slice c:while f:inspect.currentframe m:functools m:inspect m:math`

```python
# s790507126
from inspect import currentframe

def chkprint(*args):
    names = {id(v):k for k,v in currentframe().f_back.f_locals.items()}
    print(', '.join(names.get(id(arg),'???')+' = '+repr(arg) for arg in args))

from functools import reduce
from math import floor, ceil

N = int(input())
A = list(map(int, input().split()))

left = 1
center = 2
right = 3

res = 10**16



p = sum(A[0:left])
q = sum(A[left:center])
r = sum(A[center:right])
s = sum(A[right:])

# print(A)

while center <= N - 2:
  while True:
    if abs(p-q) < abs(p-q+2*A[left]):
      break

    if left == center-1:
      break

    p += A[left]
    q -= A[left]
    left += 1

  while True:
    if abs(r-s) < abs(r-s+2*A[right]):
      break

    if right == N-1:
      break

    r += A[right]
    s -= A[right]
    right += 1

  res = min(max(p,q,r,s)-min(p,q,r,s),res)

  # print(A[0:left], A[left:center], A[center:right], A[right:], res)
  q += A[center]
  r -= A[center]
  center += 1

print(res)
```

### cluster 12: 0% of solutions | same approach? [ ]

`a:insert b:max b:min c:comprehension c:for c:maxmin c:slice f:bisect.bisect_left m:bisect m:collections m:heapq m:math m:random`

```python
# s478754106
#!usr/bin/env python3
from collections import defaultdict
from collections import deque
from heapq import heappush, heappop
import sys
import math
import bisect
import random
def LI(): return list(map(int, sys.stdin.readline().split()))
def I(): return int(sys.stdin.readline())
def LS():return list(map(list, sys.stdin.readline().split()))
def S(): return list(sys.stdin.readline())[:-1]
def IR(n):
    l = [None for i in range(n)]
    for i in range(n):l[i] = I()
    return l
def LIR(n):
    l = [None for i in range(n)]
    for i in range(n):l[i] = LI()
    return l
def SR(n):
    l = [None for i in range(n)]
    for i in range(n):l[i] = S()
    return l
def LSR(n):
    l = [None for i in range(n)]
    for i in range(n):l[i] = LS()
    return l
sys.setrecursionlimit(1000000)
mod = 1000000007

#A
def A():
    return

#B
def B():
    return

#C
def C():
    return

#D
def D():
    n = I()
    a = LI()
    for i in range(n-1):
        a[i+1] += a[i]
    a.insert(0,0)
    ans = float("inf")
    for m in range(3,n):
        lu = a[m-1]
        ru = a[n]-a[m-1]
        lm = bisect.bisect_left(a,lu//2)
        rm = bisect.bisect_left(a,ru//2+a[m-1])
        k = [a[lm],a[m-1]-a[lm],a[rm]-a[m-1],a[n]-a[rm]]
        if min(k):
            ans = min(ans,max(k)-min(k))
        lm -= 1
        k = [a[lm],a[m-1]-a[lm],a[rm]-a[m-1],a[n]-a[rm]]
        if min(k):
            ans = min(ans,max(k)-min(k))
        rm -= 1
        k = [a[lm],a[m-1]-a[lm],a[rm]-a[m-1],a[n]-a[rm]]
        if min(k):
            ans = min(ans,max(k)-min(k))
        lm += 1
        k = [a[lm],a[m-1]-a[lm],a[rm]-a[m-1],a[n]-a[rm]]
        if min(k):
            ans = min(ans,max(k)-min(k))
    print(ans)
    return

#E
def E():
    return

#F
def F():
    return

#G
def G():
    return

#H
def H():
    return

#Solve
if __name__ == "__main__":
    D()
```

### cluster 13: 0% of solutions | same approach? [ ]

`a:min b:abs b:max b:min c:bitwise c:for c:lambda c:maxmin c:nested_loop c:slice f:numpy.array f:numpy.cumsum f:numpy.maximum f:numpy.minimum f:numpy.searchsorted m:numpy`

```python
# s690540178
# -*- coding: utf-8 -*-
from sys import stdin
import numpy as np

d_in = lambda: int(stdin.readline())  # N = d_in()
ds_in = lambda: list(map(int, stdin.readline().split()))  # List = ds_in()


def left_diff(array):
    """
    array: ordered ndarray, len(array) >= 2
    """
    x = (array[-1] + 1) >> 1
    mid = np.searchsorted(array, x)
    if abs(array[-1] - array[mid] * 2) < abs(array[-1] - array[mid-1] * 2):
        return array[mid], array[-1] - array[mid]
    else:
        return array[mid-1], array[-1] - array[mid-1]


def right_diff(array, offset):
    """
    array: ordered ndarray, len(array) >= 2
        target array or list

    offset: int
        offset value for right array
    """
    x = (array[-1] - offset + 1) >> 1
    mid = np.searchsorted(array, x + offset)
    if abs(array[-1] - array[mid] * 2 + offset)\
            < abs(array[-1] - array[mid-1] * 2 + offset):
        return array[mid] - offset, array[-1] - array[mid]
    else:
        return array[mid-1] - offset, array[-1] - array[mid-1]


def calc_max_diff(p, q, r, s):
    return max(p, q, r, s) - min(p, q, r, s)


if __name__ == '__main__':
    N = d_in()
    a_array = np.array(ds_in())

    cum_a = np.cumsum(a_array)
    left_cut_points = (cum_a[1:-2] + 1) // 2
    left_mid_points = np.searchsorted(cum_a, left_cut_points)
    right_cut_points = (cum_a[-1] + cum_a[1:-2] + 1) // 2
    right_mid_points = np.searchsorted(cum_a, right_cut_points)
    
    ans = float('inf')
    for i in range(2):
        for j in range(2):
            P = cum_a[left_mid_points-i]
            Q = cum_a[1:-2] - P
            R = cum_a[right_mid_points-j] - cum_a[1:-2]
            S = cum_a[-1] - cum_a[right_mid_points-j]
            MAX = np.maximum(np.maximum(P, Q), np.maximum(R, S))
            MIN = np.minimum(np.minimum(P, Q), np.minimum(R, S))
            ans = min(ans, (MAX - MIN).min())

    print(ans)
```

### cluster 14: 0% of solutions | same approach? [ ]

`a:popleft b:max b:min c:for c:maxmin c:slice f:bisect.bisect_left f:collections.deque m:bisect m:collections`

```python
# s485937518
import bisect
from collections import deque
n=int(input())
A=list(map(int,input().split()))
S=[A[0]]
for i in range(n-1):
  S.append(S[-1]+A[i+1])
ans=10**15
A1=deque([A[0]])
A2=deque(A[1:n])
for i in range(2,n-1):
  A1.append(A[i-1])
  A2.popleft()
  if len(A1)==2:
    M1=max(A1)
    m1=min(A1)
  else:
    x=bisect.bisect_left(S,S[i-1]//2,lo=0,hi=i+1)
    M11=max(S[x-1],S[i-1]-S[x-1])
    m11=min(S[x-1],S[i-1]-S[x-1])
    M12=max(S[x],S[i-1]-S[x])
    m12=min(S[x],S[i-1]-S[x])
    M1=min(M11,M12)
    m1=max(m11,m12)
  if len(A2)==2:
    M2=max(A2)
    m2=min(A2)
  else:
    x=bisect.bisect_left(S,S[i-1]+(S[-1]-S[i-1])//2,lo=0,hi=n)
    M21=max(S[x-1]-S[i-1],S[-1]-S[x-1])
    m21=min(S[x-1]-S[i-1],S[-1]-S[x-1])
    M22=max(S[x]-S[i-1],S[-1]-S[x])
    m22=min(S[x]-S[i-1],S[-1]-S[x])
    M2=min(M21,M22)
    m2=max(m21,m22)
  a=max(M1,M2)-min(m1,m2)
  if a<ans:
    ans=a
print(ans)
```

### cluster 15: 0% of solutions | same approach? [ ]

`a:sort b:abs b:max b:min c:comprehension c:for c:lambda c:maxmin c:nested_loop c:sort c:while m:bisect m:collections m:heapq m:itertools m:math m:random`

```python
# s151978264
#!/usr/bin/env python3
from collections import defaultdict
from collections import deque
from heapq import heappush, heappop
import sys
import math
import bisect
import random
import itertools
sys.setrecursionlimit(10**5)
stdin = sys.stdin
bisect_left = bisect.bisect_left
bisect_right = bisect.bisect_right
def LI(): return list(map(int, stdin.readline().split()))
def LF(): return list(map(float, stdin.readline().split()))
def LI_(): return list(map(lambda x: int(x)-1, stdin.readline().split()))
def II(): return int(stdin.readline())
def IF(): return float(stdin.readline())
def LS(): return list(map(list, stdin.readline().split()))
def S(): return list(stdin.readline().rstrip())
def IR(n): return [II() for _ in range(n)]
def LIR(n): return [LI() for _ in range(n)]
def FR(n): return [IF() for _ in range(n)]
def LFR(n): return [LI() for _ in range(n)]
def LIR_(n): return [LI_() for _ in range(n)]
def SR(n): return [S() for _ in range(n)]
def LSR(n): return [LS() for _ in range(n)]
mod = 1000000007
inf = float('INF')

#A
def A():
    n = II()
    if n % 2:
        print(2 * n)
    else:
        print(n)
    return

#B
def B():
    n = II()
    a = LI()
    a.sort()
    print(a[n-1]-a[0])
    return

#C
def C():
    return

# D
# 解説AC
# BCDEのC,Dの仕切り位置を右に移動させていくと
# B,CとD,Eの仕切り位置について右にしか移動しないこと
# がわかれば終わりだった。
# わかりたい
def D():
    n = II()
    a = LI()
    for i in range(n - 1):
        a[i + 1] += a[i]
    l, r = 0, 0
    ans = inf
    for center in range(1, n - 2):
        r = max(r, center + 1)
        while center - l > 1:
            if abs(a[center] - 2 * a[l]) > abs(a[center] - 2 * a[l + 1]):
                l += 1
            else:
                break
        while n - 1 - r > 1:
            if abs(a[n - 1] - a[r] - (a[r] - a[center])) > abs(a[n - 1] - a[r + 1] - (a[r + 1] - a[center])):
                r += 1
            else:
                break
        b = a[l]
        c = a[center] - a[l]
        d = a[r] - a[center]
        e = a[n - 1] - a[r]
        ans = min(ans, max(b, c, d, e) - min(b, c, d, e))
    print(ans)

        
    return

#Solve
if __name__ == '__main__':
    D()
```

### cluster 16: 0% of solutions | same approach? [ ]

`a:sort b:abs b:min b:next c:comprehension c:for c:generator c:maxmin c:nested_loop c:sort f:itertools.accumulate m:itertools`

```python
# s125091684
#!/usr/bin/env python3
import sys
import itertools
INF = float("inf")


def solve(N: int, A: "List[int]"):

    wa = list(itertools.accumulate(A))
    # print(wa)
    m = INF
    # しゃくとり法
    atama1, atama2 = 0, 2
    # 真ん中iを固定する
    for i in range(1, N-2):
        # 0からi-1までの分割位置を決める
        # 最も前後の数列の和が近くなるように

        # 前の虫
        s0, s1 = wa[atama1], wa[i]-wa[atama1]
        for j in range(atama1+1, i):
            t0, t1 = wa[j], wa[i]-wa[j]
            # print(s0, s1, t0, t1, atama1)
            if t0 >= t1:
                if abs(s1-s0) >= abs(t1-t0):
                    s0, s1 = t0, t1
                    atama1 += 1
                break
            s0, s1 = t0, t1
            atama1 += 1
        # print(s0, s1, t0, t1)

        # 後ろの虫
        s2, s3 = wa[atama2]-wa[i], wa[N-1]-wa[atama2]
        for j in range(atama2+1, N):
            t2, t3 = wa[j]-wa[i], wa[N-1]-wa[j]
            if t2 >= t3:
                if abs(s3-s2) >= abs(t3-t2):
                    s2, s3 = t2, t3
                    atama2 += 1
                break
            s2, s3 = t2, t3
            atama2 += 1

        s = [s0, s1, s2, s3]
        # print(s)
        s.sort()
        m = min(s[3]-s[0], m)

    print(m)
    return


def main():

    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    A = [int(next(tokens)) for _ in range(N)]  # type: "List[int]"
    solve(N, A)


if __name__ == '__main__':
    main()
```

### cluster 17: 0% of solutions | same approach? [ ]

`a:sort b:abs c:dict c:for c:nested_loop c:sort c:while`

```python
# s824322260
N=int(input())
alist=list(map(int,input().split()))

def bs_left(mid,mp):
  sum2=abs(2*slist[mid]-slist[mp])
  if mid==0:
    sum1=sum2
  else:
    sum1=abs(2*slist[mid-1]-slist[mp])
  if mid==mp:
    sum3=sum2
  else:
    sum3=abs(2*slist[mid+1]-slist[mp])

  if sum2<=sum1 and sum2<=sum3:
    return 0
  elif sum1<sum2:
    return -1
  elif sum2>sum3:
    return 1    

def bs_right(mid,mp):
  sum2=abs(2*(slist[mid]-slist[mp])-(slist[-1]-slist[mp]))
  if mid==0:
    sum1=sum2
  else:
    sum1=abs(2*(slist[mid-1]-slist[mp])-(slist[-1]-slist[mp]))
  if mid==mp:
    sum3=sum2
  else:
    sum3=abs(2*(slist[mid+1]-slist[mp])-(slist[-1]-slist[mp]))

  if sum2<=sum1 and sum2<=sum3:
    return 0
  elif sum1<sum2:
    return -1
  elif sum2>sum3:
    return 1    
  
slist=[]
asum=0
for a in alist:
  asum+=a
  slist.append(asum)
#print(alist)
#print(slist)

dic_lp,dic_rp={},{}
for mp in range(1,N-2):  
  #lp
  l,r=0,mp-1
  while(l<=r):
    mid=(l+r)//2
    ret=bs_left(mid,mp)
    if ret==1:
      l=mid+1
    elif ret==-1:
      r=mid-1
    else:
      dic_lp[mp]=mid
      #print(mp,mid)
      break
  
  #rp
  l,r=mp+1,N-2
  while(l<=r):
    mid=(l+r)//2
    ret=bs_right(mid,mp)
    if ret==1:
      l=mid+1
    elif ret==-1:
      r=mid-1
    else:
      dic_rp[mp]=mid
      #print(mp,mid)
      break
    
min_diff=10**9
for mp in range(1,N-2):
  lp=dic_lp[mp]
  rp=dic_rp[mp]
  
  sum1=slist[lp]
  sum2=slist[mp]-slist[lp]
  sum3=slist[rp]-slist[mp]
  sum4=slist[-1]-slist[rp]
  #print(sum1,sum2,sum3,sum4)
  
  sum_list=[sum1,sum2,sum3,sum4]
  sum_list.sort()
  diff=sum_list[-1]-sum_list[0]
  #print(lp,mp,rp,diff)
  if diff<min_diff:
    min_diff=diff    
  
print(min_diff)
```

### cluster 18: 0% of solutions | same approach? [ ]

`a:sort b:min c:for c:maxmin c:nested_loop c:sort f:bisect.bisect_left m:bisect`

```python
# s835983981
import bisect
n = int(input())
a = list(map(int, input().split()))

cum = [0]
for ai in a:
    cum.append(cum[-1] + ai)

ans = float('inf')

for i in range(2, n-1):
    bc = cum[i]
    de = cum[-1] - cum[i]
    bc_mid = bc / 2
    de_mid = (cum[i] + cum[-1]) / 2

    i_bc = bisect.bisect_left(cum, bc_mid)
    i_de = bisect.bisect_left(cum, de_mid)

    # print(i_bc)
    # print(i_de)

    for cum_b in (cum[i_bc-1], cum[i_bc]):
        for cum_d in (cum[i_de-1], cum[i_de]):
            b = cum_b
            c = bc - b
            d = cum_d - bc
            e = de - d
            bcde = [b, c, d, e]
            bcde.sort()
            ans = min(ans, bcde[-1]-bcde[0])

print(ans)
```

### cluster 19: 0% of solutions | same approach? [ ]

`a:tolist b:abs c:for c:nested_loop c:slice c:slice_step c:while f:numpy.abs f:numpy.array f:numpy.cumsum f:numpy.max f:numpy.min m:numpy`

```python
# s392180197
# 解説みて実装
import numpy as np


N = int(input())
A = list(map(int, input().split()))
C = np.cumsum(A).tolist()

LL = [np.inf] * N
LR = [np.inf] * N

l = 0

for m in range(N-1):
    if l < m:
        LL[m] = C[l]
        LR[m] = C[m] - C[l]
        while l < m:
            LL_tmp = C[l+1]
            LR_tmp = C[m] - C[l+1]
            if abs(LL[m] - LR[m]) >= abs(LL_tmp - LR_tmp):
                l    += 1
                LL[m] = C[l]
                LR[m] = C[m] - C[l]
            else:
                break

B = A[::-1]
D = np.cumsum(B).tolist()

RL = [np.inf] * N
RR = [np.inf] * N

r = 0

for m in range(N-1):
    if r < m:
        RR[m] = D[r]
        RL[m] = D[m] - D[r]
        while r < m:
            RR_tmp = D[r+1]
            RL_tmp = D[m] - D[r+1]
            if abs(RR[m] - RL[m]) >= abs(RR_tmp - RL_tmp):
                r    += 1
                RR[m] = D[r]
                RL[m] = D[m] - D[r]
            else:
                break

RR = RR[::-1]
RL = RL[::-1]

X = np.array([LL[:-1], LR[:-1], RL[1:], RR[1:]])[:, 1:-1]

print(int(np.min(np.abs(np.max(X, axis=0) - np.min(X, axis=0)))))
```

### cluster 20: 0% of solutions | same approach? [ ]

`b:abs b:chr b:max b:min b:ord b:pow c:comprehension c:for c:maxmin c:nested_loop c:slice c:while f:itertools.accumulate m:bisect m:collections m:copy m:heapq m:itertools m:math`

```python
# s395263444
import bisect
import copy
import heapq
import math
import sys
from collections import *
from itertools import accumulate, combinations, permutations, product
# from math import gcd
def input():
    return sys.stdin.readline()[:-1]
def ruiseki(lst):
    return [0]+list(accumulate(lst))
mod=pow(10,9)+7
al=[chr(ord('a') + i) for i in range(26)]
direction=[[1,0],[0,1],[-1,0],[0,-1]]

n=int(input())
a=list(map(int,input().split()))

lst=ruiseki(a)
ans=float('inf')

kirekomi=[1,3]

for i in range(2,n-1):
    while 1:
        if abs(lst[kirekomi[0]]-(lst[i]-lst[kirekomi[0]]))>abs(lst[kirekomi[0]+1]-(lst[i]-lst[kirekomi[0]+1])):
            kirekomi[0]+=1
        else:
            break
    
    while 1:
        if abs((lst[n]-lst[kirekomi[1]])-(lst[kirekomi[1]]-lst[i]))>abs((lst[n]-lst[kirekomi[1]+1])-(lst[kirekomi[1]+1]-lst[i])):
            kirekomi[1]+=1
        else:
            break
    
    # print(kirekomi)
    p=lst[kirekomi[0]]
    q=lst[i]-lst[kirekomi[0]]
    r=lst[kirekomi[1]]-lst[i]
    s=lst[n]-lst[kirekomi[1]]
    anslst=[p,q,r,s]
    ans=min(ans,max(anslst)-min(anslst))
    # print(anslst)
print(ans)
```

### cluster 21: 0% of solutions | same approach? [ ]

`b:abs b:chr b:max b:min b:reversed b:sum c:comprehension c:for c:maxmin c:nested_loop c:while m:bisect m:collections m:datetime m:heapq m:itertools m:math m:queue m:string`

```python
# s924647531
from collections import defaultdict
import sys,heapq,bisect,math,itertools,string,queue,datetime
sys.setrecursionlimit(10**8)
INF = float('inf')
mod = 10**9+7
eps = 10**-7
AtoZ = [chr(i) for i in range(65,65+26)]
atoz = [chr(i) for i in range(97,97+26)]

def inpl(): return list(map(int, input().split()))
def inpl_s(): return list(input().split())

N = int(input())
aa = inpl()
SUM = sum(aa)
SUMaa_L = [0]
SUMaa_R = [SUM]

tmp = 0
for a in aa:
	tmp += a
	SUMaa_L.append(tmp)
	SUMaa_R.append(SUM-tmp)

cutL = []
l = 1
SUML = SUMaa_L[l]
for cutM in range(2,N-1):
	SUM = SUMaa_L[cutM]
	while SUML < SUM/2:
		l += 1
		SUML = SUMaa_L[l]
	l1,l2 = SUMaa_L[l-1], SUMaa_L[l]
	r1,r2 = SUM-l1, SUM-l2
	if abs(l1-r1) > abs(l2-r2):
		cutL.append([l2,r2])
	else:
		cutL.append([l1,r1])

cutR = []
r = N-1
SUMR = SUMaa_R[r]
for cutM in reversed(range(2,N-1)):
	SUM = SUMaa_R[cutM]
	while SUMR < SUM/2:
		r -= 1
		SUMR = SUMaa_R[r]
	l1,l2 = SUMaa_R[r+1], SUMaa_R[r]
	r1,r2 = SUM-l1, SUM-l2
	if abs(l1-r1) > abs(l2-r2):
		cutR.append([l2,r2])
	else:
		cutR.append([l1,r1])

ans = INF
for i in range(N-3):
	a,b = cutL[i]
	c,d = cutR[N-4-i]
	ans = min(ans,max(a,b,c,d)-min(a,b,c,d))

print(ans)
```

### cluster 22: 1% of solutions | same approach? [ ]

`b:abs b:enumerate b:max b:min c:comprehension c:for c:maxmin c:nested_loop`

```python
# s267714208
def equal_cut(N: int, A: list) -> int:
    Sa = [0] * (N + 1)  # A の累積和
    for i, a in enumerate(A):
        Sa[i + 1] = Sa[i] + a

    li, ri = 1, 3
    ans = float('inf')
    for mi in range(2, N - 1):
        # 中心の区切り mi を固定して左右の区間内で最適な
        # 区切り位置 li, ri を決めていく
        # B, C, D, E = A[:li], A[li:mi], A[mi:ri], A[ri:]
        if ri <= mi:
            ri = mi + 1

        # 適切な li を決める
        for temp_li in range(li + 1, mi):
            P, Q = Sa[temp_li - 1], Sa[mi] - Sa[temp_li - 1]
            nP, nQ = Sa[temp_li], Sa[mi] - Sa[temp_li]

            if abs(nP - nQ) <= abs(P - Q):
                # nP と nQ が近くなら li を更新する
                li = temp_li
            else:
                # nP と nQ が遠ざかり始めたらこれ以上 li を
                # 右に移動しても差は広がる一方で探索する意味
                # がないので打ち切り
                break

        # 適切な ri を決める
        for temp_ri in range(ri + 1, N):
            R, S = Sa[temp_ri - 1] - Sa[mi], Sa[N] - Sa[temp_ri - 1]
            nR, nS = Sa[temp_ri] - Sa[mi], Sa[N] - Sa[temp_ri]

            if abs(nR - nS) <= abs(R - S):
                ri = temp_ri
            else:
                break

        P = Sa[li]
        Q = Sa[mi] - Sa[li]
        R = Sa[ri] - Sa[mi]
        S = Sa[N] - Sa[ri]
        temp = max(P, Q, R, S) - min(P, Q, R, S)

        if temp < ans:
            ans = temp

    return ans


if __name__ == "__main__":
    N = int(input())
    A = [int(s) for s in input().split()]
    ans = equal_cut(N, A)
    print(ans)
```

```python
# s494022624
N=int(input())
A=[int(i) for i in input().split()]
S=[0 for i in range(N+1)]
for i in range(N):
    S[i+1]=S[i]+A[i]
B=A[::-1]
T=[0 for i in range(N+1)]
for i in range(N):
    T[i+1]=T[i]+B[i]
F=[0 for i in range(N)]
G=[0 for i in range(N)]
for i in range(N):
    LS=S[i+1]
    k=0
    if i!=0:
        k=F[i-1]
    if k!=0:
        k-=1
    tmp=LS
    for j in range(k,i+1):
        L=S[j]
        R=LS-S[j]
        if abs(R-L)<=tmp:
            F[i]=j
        else:
            break
        tmp=abs(R-L)
    if F[i]<=0:
        F[i]=0
for i in range(N):
    RS=T[i+1]
    k=0
    if i!=0:
        k=G[i-1]
    if k!=0:
        k-=1
    tmp=LS
    for j in range(k,i+1):
        L=T[j]
        R=RS-T[j]
        if abs(R-L)<=tmp:
            G[i]=j
        else:
            break
        tmp=abs(R-L)
    if G[i]<=0:
        G[i]=0
ans=S[N]
for i in range(N):
    A=[0 for i in range(4)]
    k=0
    if i!=0:
        k=F[i-1]
    A[0]=S[k]
    A[1]=S[i]-S[k]
    A[2]=T[N-i]-T[G[N-i-1]]
    A[3]=T[G[N-i-1]]
    score=max(A)-min(A)
    if ans>score:
        ans=score
print(ans)
```

### cluster 23: 1% of solutions | same approach? [ ]

`b:abs b:max b:min b:next b:sum c:comprehension c:for c:generator c:maxmin c:nested_loop c:while`

```python
# s240423480
n = int(input())
a = [int(item) for item in input().split()]

cumsum = [0] * n
for i in range(n):
  if i == 0:
    cumsum[0] = a[0]
  else:
    cumsum[i] = cumsum[i-1] + a[i]
    
l = 0
r = 2
ans = sum(a)
for i in range(1, n-1):
  while cumsum[i] - cumsum[l+1] > cumsum[l]:
    l += 1
  while cumsum[-1] - cumsum[r+1] > cumsum[r] - cumsum[i]:
    r += 1
  a = cumsum[l]
  b = cumsum[i] - cumsum[l]
  c = cumsum[r] - cumsum[i]
  d = cumsum[-1] - cumsum[r]
  
  ans = min(ans, max(a,b,c,d) - min(a,b,c,d))
print(ans)
```

```python
# s399017368
#!/usr/bin/env python3

import sys
sys.setrecursionlimit(300000)


def solve(N: int, A: "List[int]"):
    s = sum(A)
    cums = [0]
    for v in A:
        cums.append(cums[-1] + v)

    ret = float('inf')
    i, j, k = 1, 2, 3
    while j < N - 1:
        lm = cums[j]
        while i < j - 1 and cums[i] < lm // 2:
            i += 1
        if i > 2 and abs(lm - 2 * cums[i]) > abs(lm - 2 * cums[i - 1]):
            i -= 1

        rm = cums[N] - cums[j]
        while k < N - 1 and cums[k] - cums[j] < rm // 2:
            k += 1
        if k > j + 1 and abs(rm - 2 * (cums[k] - cums[j])) > abs(rm - 2 * (cums[k - 1] - cums[j])):
            k -= 1

        a, b, c, d = cums[i], cums[j] - cums[i], cums[k] - cums[j], cums[N] - cums[k]
        tmp = max(a, b, c, d) - min(a, b, c, d)
        #print(tmp, i, j, k, ':', a, b, c, d, '\n')
        ret = min(ret, tmp)
        j += 1
    print(ret)
    return

def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    A = [int(next(tokens)) for _ in range(N)]  # type: "List[int]"
    solve(N, A)

if __name__ == '__main__':
    main()
```

### cluster 24: 0% of solutions | same approach? [ ]

`b:abs b:max b:min b:next c:comprehension c:for c:generator c:maxmin c:nested_loop c:try c:while m:collections m:fractions m:functools m:itertools m:math`

```python
# s552604129
#!/usr/bin/env python3
import sys
from math import *
from itertools import *
from collections import *
from functools import *
try:
    from math import gcd
except Exception:
    from fractions import gcd


def bs(a, lo, hi, f):
    olo = lo
    ohi = hi
    while (lo + 1) < hi:
        mid = (lo + hi) // 2
        v = f(ohi, mid, olo)
        if 0 < v:
            lo = mid
        elif v < 0:
            hi = mid
        else:
            return mid
    if abs(f(ohi, lo, olo)) < abs(f(ohi, hi, olo)):
        return lo
    else:
        return hi

def solve(N: int, A: "List[int]"):

    def _g(li, ci, ri):
        a = acc[li - 1] - acc[0]
        b = acc[ci - 1] - acc[li-1]
        c = acc[ri - 1] - acc[ci - 1]
        d = acc[-1] - acc[ri - 1]
        cr = max([a, b, c, d]) - min([a, b, c, d])
        return cr

    def _f(h, m, l):
        return ((acc[h - 1] - acc[m-1]) - (acc[m - 1] - acc[l - 1]))

    acc = [0] + list(accumulate(A))

    ret = float('inf')
    for i in range(3, len(acc) - 1):
        li = bs(acc, 1, i, _f)
        ri = bs(acc, i, len(acc), _f)
        cv = _g(li, i, ri)
        ret = min(ret, cv)
    return ret


def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    A = [ int(next(tokens)) for _ in range(N) ]  # type: "List[int]"
    result = solve(N, A)
    print(result)

if __name__ == '__main__':
    main()
```

### cluster 25: 0% of solutions | same approach? [ ]

`b:abs b:max b:min b:pow b:sorted c:comprehension c:for c:maxmin c:nested_loop c:sort c:while f:itertools.accumulate m:itertools m:math`

```python
# s912675959
#atcoder template
def main():
    import sys
    imput = sys.stdin.readline
    #文字列入力の時は上記はerrorとなる。
    #ここにコード
    #input
    N = int(input())
    A = list(map(int, input().split()))

    #output
    import itertools
    import math
    B = list(itertools.accumulate(A))

    def f(a, i):
        return abs(B[i]-B[a]-B[a])
    def g(b, i):
        return abs(B[-1]-B[b]- (B[b]- B[i]))
    answer = pow(10, 10)
    for i in range(1, N-2):
        left1 = 0
        right1 = i
        while left1 + 2 < right1:
            c1 = left1 + (right1 - left1)//3
            c2 = right1 - (right1 - left1)//3
            if f(c1, i) > f(c2, i):#条件が満たされる:
                left1 = c1
            else:
                right1 = c2
        left2 = i
        right2 = N-1
        while left2 + 2 < right2:
            c3 = left2 + (right2 - left2)//3
            c4 = right2 - (right2 - left2)//3
            if g(c3, i) > g(c4, i):#条件が満たされる:
                left2 = c3
            else:
                right2 = c4
        p = sorted([(f(j, i), j) for j in range(left1, right1+1)])[0][1]
        q = sorted([(g(j, i), j) for j in range(left2, right2+1)])[0][1]
        m = min(B[p], B[i]-B[p], B[q]-B[i], B[-1]-B[q])
        M = max(B[p], B[i]-B[p], B[q]-B[i], B[-1]-B[q])
        answer = min(answer, M-m)

    print(answer)

    #N = 1のときなどcorner caseを確認！
if __name__ == "__main__":
    main()
```

### cluster 26: 0% of solutions | same approach? [ ]

`b:abs b:max b:min b:sorted c:comprehension c:for c:global c:maxmin c:nested_loop c:sort c:while`

```python
# s263278525
n=int(input())
a=list(map(int,input().split()))
s=[a[0]]
for i in range(1,n):
    s.append(s[-1]+a[i])

def f(c,i):
    global n,a,s
    return abs(s[c]-(s[i]-s[c]))

def g(c,i):
    global n,a,s
    return abs((s[c]-s[i])-(s[n-1]-s[c]))

ans=[]
for i in range(1,n-2):
    ans_=[]
    #左側決める
    l,r=0,i
    while l+2<r:
        c1=(l*2+r)//3
        c2=(l+2*r)//3
        if f(c1,i)>f(c2,i):
            l=c1
        else:
            r=c2
    x=sorted([(f(j,i),j) for j in range(l,r+1)])[0][1]
    ans_.append(s[x])
    ans_.append(s[i]-s[x])

    #右側決める
    l,r=i+1,n-1
    while l+2<r:
        c1=(l*2+r)//3
        c2=(l+2*r)//3
        if g(c1,i)>g(c2,i):
            l=c1
        else:
            r=c2
    x=sorted([(g(j,i),j) for j in range(l,r+1)])[0][1]
    ans_.append(s[x]-s[i])
    ans_.append(s[n-1]-s[x])

    ans.append(max(ans_)-min(ans_))
print(min(ans))
```

### cluster 27: 0% of solutions | same approach? [ ]

`b:abs b:max b:min b:sum c:for c:maxmin c:nested_loop c:slice c:while f:itertools.accumulate m:collections m:copy m:heapq m:itertools m:math m:operator m:re m:string`

```python
# s958718867
import sys, re
from collections import deque, defaultdict, Counter
from math import ceil, sqrt, hypot, factorial, pi, sin, cos, radians
from heapq import heappop, heappush, heapify, heappushpop
from itertools import permutations, combinations, product, accumulate
from operator import itemgetter, mul
from copy import deepcopy
from string import ascii_lowercase, ascii_uppercase, digits

def input(): return sys.stdin.readline().strip()
def INT(): return int(input())
def MAP(): return map(int, input().split())
def LIST(): return list(map(int, input().split()))
sys.setrecursionlimit(10 ** 9)
INF = float('inf')
MOD = 10 ** 9 + 7

N = INT()
A = LIST()
B = list(accumulate(A))

l, c, r = 0, 1, 2
P = sum(A[:l])
Q = sum(A[l:c])
R = sum(A[c:r])
S = sum(A[r:])

ans = INF

for c in range(1, N-1):
	while True:
		if abs(P-Q) < abs((P+A[l])-(Q-A[l])):
			break
		if l == c-1:
			break
		P += A[l]
		Q -= A[l]
		l += 1

	while True:
		if abs(R-S) < abs((R+A[r])-(S-A[r])):
			break
		if r == N-1:
			break
		R += A[r]
		S -= A[r]
		r += 1

	ans = min(max(P, Q, R, S)-min(P, Q, R, S), ans)

	Q += A[c]
	R -= A[c]

print(ans)
```

### cluster 28: 0% of solutions | same approach? [ ]

`b:abs b:max b:min b:sum c:maxmin c:nested_loop c:slice c:while m:bisect m:collections m:heapq m:itertools`

```python
# s137609058
# https://atcoder.jp/contests/abc102/tasks/arc100_b

import itertools
from collections import Counter
from collections import defaultdict
from collections import deque
import bisect
from heapq import heappush, heappop

def main():
    n = int(input())
    al = list(map(int, input().split()))

    l, c, r = 1, 2, 3
    P = sum(al[:l])
    Q = sum(al[l:c])
    R = sum(al[c:r])
    S = sum(al[r:])

    ans = max(P, Q, R, S) - min(P, Q, R, S)

    while c <= n - 2:
        while True:
            if abs(P - Q) < abs((P + al[l]) - (Q - al[l])):  # これ以上差が縮まらないなら break
                break

            if l == c - 1:
                break

            P += al[l]
            Q -= al[l]
            l += 1

        while True:
            if abs(R - S) < abs((R + al[r]) - (S - al[r])): # これ以上差が縮まらないなら break
                break
            if r == n - 1:
                break

            R += al[r]
            S -= al[r]
            r += 1

        ans = min(max(P, Q, R, S) - min(P, Q, R, S), ans)

        # center を一つ右に進める
        Q += al[c]
        R -= al[c]
        c += 1

    print(ans)

if __name__ == '__main__':
    main()
```

### cluster 29: 0% of solutions | same approach? [ ]

`b:abs b:max b:min c:comprehension c:for c:global c:maxmin c:slice c:slice_step c:while m:math`

```python
# s427761648
import math

n = int(input())

a = [int(i) for i in input().split(" ")]
ar = a[::-1]
a = [0] + a
ar = [0] + ar
s = [0] * (n + 1)
sr = [0] * (n + 1)
li = 0
ri = n

for i in range(1, n + 1):
    s[i] = a[i] + s[i - 1]
    sr[i] = ar[i] + sr[i - 1]
    
def f(a):
    return max(a) - min(a)

def fs(rr):
    global li
    while abs(s[rr] - 2 * s[li]) > abs(s[rr] - 2 * s[li + 1]):
        li += 1
        
def fsr(rr):
    global ri
    while abs(sr[rr] - 2 * sr[ri]) > abs(sr[rr] - 2 * sr[ri - 1]):
        ri -= 1

m_min = 2 * 10**14
for i in range(2, n - 1):
    fs(i)
    fsr(n - i)
    m = f([s[li], s[i] - s[li], sr[ri], sr[n - i] - sr[ri]])
    if m < m_min:
        m_min = m
        
print(m_min)
```

### cluster 30: 0% of solutions | same approach? [ ]

`b:abs b:max b:min c:comprehension c:for c:lambda c:maxmin c:ternary f:itertools.accumulate m:itertools`

```python
# s580272635
# -*- coding: utf-8 -*-
from itertools import accumulate


def two_pointers(ary, l, r, split, ary_func, comb_func, comp_func):

    left = ary_func(ary, l, split)
    right = ary_func(ary, split, r)
    val = comb_func(left, right)

    for i in range(split + 1, r):
        tmp_left = ary_func(ary, l, i)
        tmp_right = ary_func(ary, i, r)
        tmp_val = comb_func(tmp_left, tmp_right)

        if comp_func(val, tmp_val):
            return i - 1, val, left, right
        else:
            left = tmp_left
            right = tmp_right
            val = tmp_val

    else:
        return r - 1, val, left, right


if __name__ == '__main__':
    n = int(input())
    a = [int(_) for _ in input().split()]
    cul_ary = [0] + list(accumulate(a))

    l_split = 1
    r_split = 3
    griefs = []

    for i in range(2, n - 1):
        l_split, l_diff, p, q = two_pointers(
            cul_ary, 0, i, l_split, lambda ary, l, r: ary[r] - ary[l],
            lambda left, right: abs(left - right),
            lambda val1, val2: True if val1 < val2 else False)

        r_split, r_diff, r, s = two_pointers(
            cul_ary, i, n, r_split, lambda ary, l, r: ary[r] - ary[l],
            lambda left, right: abs(left - right),
            lambda val1, val2: True if val1 < val2 else False)

        griefs.append(max(p, q, r, s) - min(p, q, r, s))

    print(min(griefs))
```

### cluster 31: 0% of solutions | same approach? [ ]

`b:abs b:max b:min c:dict c:for c:maxmin c:nested_loop c:ternary f:time.time m:bisect m:collections m:decimal m:functools m:heapq m:itertools m:math m:random m:time`

```python
# s189975398
# -*- coding: utf-8 -*-
import bisect
import heapq
import math
import random
import sys
from collections import Counter, defaultdict
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal
from functools import lru_cache, reduce
from itertools import combinations, combinations_with_replacement, product, permutations

sys.setrecursionlimit(10000)


def read_int():
    return int(input())


def read_int_n():
    return list(map(int, input().split()))


def read_float():
    return float(input())


def read_float_n():
    return list(map(float, input().split()))


def read_str():
    return input()


def read_str_n():
    return list(map(str, input().split()))


def error_print(*args):
    print(*args, file=sys.stderr)


def mt(f):
    import time

    def wrap(*args, **kwargs):
        s = time.time()
        ret = f(*args, **kwargs)
        e = time.time()

        error_print(e - s, 'sec')
        return ret

    return wrap


@mt
def slv(N, A):
    # ans = 0
    ans = sys.maxsize

    S = [0] * (N+1)
    for i in range(0, N):
        S[i+1] = A[i] + S[i]
    
    lj = 1
    left_diffs = {}
    for i in range(2, N-1):
        left_diff = (sys.maxsize, 0, 0)
        for j in range(lj, i):
            a = S[j]-S[0]
            b = S[i]-S[j]
            # print(j, A[0:j], A[j:i], a, b, abs(a-b))
            if left_diff[0] > abs(a-b):
                left_diff = (abs(a-b), a, b)
            else:
                break
        lj = j-1 if j-1 > 0 else 1
        left_diffs[i] = left_diff

    right_diffs = {}
    rj = N-1
    for i in range(N-1-1, 2-1, -1):
        right_diff = (sys.maxsize, 0, 0)
        # for j in range(i+1, N):
        for j in range(rj, i, -1):
            c = S[j]-S[i]
            d = S[-1]-S[j]
            # print(j, A[i:j], A[j:], c, d, abs(c-d))
            if right_diff[0] > abs(c-d):
                right_diff = (abs(c-d), c, d)    
            else:
                break
        rj = j+1 if j+1 < N else N-1
        right_diffs[i] = right_diff
    
    for i in range(2, N-1): 
        _, a, b = left_diffs[i]
        _, c, d = right_diffs[i]
        # print(a, b, c, d)
        ans = min(ans, (max(a, b, c, d) - min(a, b, c, d)))
    return ans
     

def main():
    N = read_int()
    A = read_int_n() 

    # N = int(2.0e+5)
    # A = [random.randint(1, int(1e+9)) for _ in range(N)]
    print(slv(N, A))


if __name__ == '__main__':
    main()
```

### cluster 32: 0% of solutions | same approach? [ ]

`b:abs b:max b:min c:for c:maxmin c:nested_loop c:slice c:slice_step`

```python
# s336067770
n = int(input())

l = list(map(int,input().split()))

acc = []

s = 0
for c in l:
    s += c
    acc.append(s)

#find the left part best bars

left = [-1]*(n-1)
# left[i] is the best bar when middle bar is between i and i+1

L = 0
M = 1

for M in range(1,n-2):
    if M == 1:
        left[M] = 0
    else:
        #judge left bar go forward or not?!
        pre_bar = left[M-1]
        pre_gap = abs(acc[pre_bar] - (acc[M]-acc[pre_bar]))
        next_bar = M-1
        for nxt_bar in range(pre_bar+1,M):
            nxt_gap = abs(acc[nxt_bar]-(acc[M]-acc[nxt_bar]))
            if nxt_gap > pre_gap:
                next_bar = nxt_bar - 1
                break
            else:
                pre_gap = nxt_gap
        left[M] = next_bar
#print(left)



#find the right part best bars
right = [-1]*(n-1)
# right[i] is the best bar when middle bar is between i and i+1

for M in range(1,n-2)[::-1]:
    if M == n-3:
        right[M] = n - 2
    else:
        #judge right bar go backward or not?!
        pre_bar = right[M+1]
        pre_gap = abs(acc[n-1]-acc[pre_bar] - (acc[pre_bar] - acc[M]))
        next_bar = M+1
        for nxt_bar in range(M+1,pre_bar)[::-1]:
            nxt_gap = abs(acc[n-1]-acc[nxt_bar] - (acc[nxt_bar]-acc[M]))
            if nxt_gap > pre_gap:
                next_bar = nxt_bar + 1
                break
            else:
                pre_gap = nxt_gap
        right[M] = next_bar
#print(right)

res = acc[n-1] + 1
for M in range(1,n-2):
    L = left[M]
    R = right[M]
    a,b,c,d = acc[L],acc[M]-acc[L],acc[R]-acc[M],acc[n-1]-acc[R]
    gap = max(a,b,c,d)-min(a,b,c,d)
    res = min(res,gap)

print(res)
```

### cluster 33: 1% of solutions | same approach? [ ]

`b:abs b:max b:min c:for c:maxmin f:bisect.bisect_right m:bisect`

```python
# s255852258
import bisect
N = int(input())
A = list(map(int, input().split()))

A_sum = []
tmp = 0
for a in A:
  tmp += a
  A_sum.append(tmp)

ans = 10**10
for part_mid in range(1,N-2):
  sum_l = A_sum[part_mid]
  part_lft = bisect.bisect_right(A_sum, (A_sum[part_mid]+0)//2)-1
  if part_lft == -1 or abs(2*A_sum[part_lft+1] - A_sum[part_mid]) < abs(2*A_sum[part_lft] - A_sum[part_mid]):
    part_lft += 1
  
  part_rgt = bisect.bisect_right(A_sum, (A_sum[N-1]+A_sum[part_mid])//2)-1
  if part_rgt < part_mid or abs(2*A_sum[part_rgt+1] - (A_sum[N-1]+A_sum[part_mid])) < abs(2*A_sum[part_rgt] - (A_sum[N-1]+A_sum[part_mid])):
    part_rgt += 1
  s = [A_sum[part_lft], A_sum[part_mid] - A_sum[part_lft], A_sum[part_rgt]-A_sum[part_mid], A_sum[N-1] - A_sum[part_rgt]]
  ans = min(ans, max(s) - min(s))
  #print(s, part_mid, A_sum)
  
print(ans)
```

```python
# s688387322
import bisect

n=int(input())
arr=list(map(int,input().split()))
acum=[0]
for i in range(n):
  acum.append(acum[-1]+arr[i])
ans=10**18
for i in range(2,n-1):
  suma=acum[i]
  sumb=acum[n]-suma
  posa=bisect.bisect_right(acum,suma//2)
  diffa=10**18
  if posa>=2:
    mina=min(acum[posa-1],acum[i]-acum[posa-1])
    maxa=max(acum[posa-1],acum[i]-acum[posa-1])
    diffa=maxa-mina
  if posa!=i:
    tmina=min(acum[posa],acum[i]-acum[posa])
    tmaxa=max(acum[posa],acum[i]-acum[posa])
    tdiffa=tmaxa-tmina
    if tdiffa<diffa:
      diffa=tdiffa
      mina=tmina
      maxa=tmaxa
  posb=bisect.bisect_right(acum,suma+sumb//2)
  diffb=10**18
  if posb>=i+2:
    minb=min(acum[posb-1]-acum[i],acum[n]-acum[posb-1])
    maxb=max(acum[posb-1]-acum[i],acum[n]-acum[posb-1])
    diffb=maxb-minb
  if posa!=n+1:
    tminb=min(acum[posb]-acum[i],acum[n]-acum[posb])
    tmaxb=max(acum[posb]-acum[i],acum[n]-acum[posb])
    tdiffb=tmaxb-tminb
    if tdiffb<diffb:
      diffb=tdiffb
      minb=tminb
      maxb=tmaxb
  ans=min(ans,max(maxa,maxb)-min(mina,minb))
print(ans)
```

### cluster 34: 0% of solutions | same approach? [ ]

`b:abs b:min b:sorted c:comprehension c:for c:maxmin c:sort c:while m:bisect`

```python
# s527433736
import bisect

def cumsum(inlist):
    s = 0
    outlist = [0]
    for i in inlist:
        s += i
        outlist.append(s)
    return outlist

def bis(inlist, l, r):
    ok = r
    ng = l
    while ok - ng > 1:
        mid = (ok+ng)//2
        if inlist[r] - 2*inlist[mid] + inlist[l] > 0:
            ng = mid
        else:
            ok = mid
    upper = inlist[r] - 2*inlist[ok] + inlist[l]
    lower = inlist[r] - 2*inlist[ng] + inlist[l]
    if abs(upper) > abs(lower):
        return inlist[r] - inlist[ng], inlist[ng] - inlist[l]
    else:
        return inlist[r] - inlist[ok], inlist[ok] - inlist[l]



n = int(input())
num = [ int(v) for v in input().split() ]
accum_num = cumsum(num)
ans_list = []

for i in range(2,n+1-2):
    a, b = bis(accum_num, 0, i)
    c, d = bis(accum_num, i, n)
    ans_list2 = sorted([a, b, c, d])
    ans_list.append(ans_list2[-1] - ans_list2[0])
print(min(ans_list))
```

### cluster 35: 0% of solutions | same approach? [ ]

`b:abs b:sorted c:comprehension c:for c:nested_loop c:sort c:while`

```python
# s095302123
n = int(input())
a_list = [int(x) for x in input().split()]

temp_list = [0] * (n + 1)
for i in range(1, n + 1):
    temp_list[i] = a_list[i - 1] + temp_list[i - 1]
 
l = 1
r = 3
ans = temp_list[-1]
for m in range(2, n - 1):
    gap_min = abs((temp_list[m] - temp_list[l]) - (temp_list[l] - temp_list[0]))
    while l < m:
        l += 1
        gap = abs((temp_list[m] - temp_list[l]) - (temp_list[l] - temp_list[0]))
        if gap < gap_min:
            gap_min = gap
        else:
            l -= 1
            break
    else:
        l -= 1
    
    gap_min = abs((temp_list[n] - temp_list[r]) - (temp_list[r] - temp_list[m]))
    while r < n:
        r += 1
        gap = abs((temp_list[n] - temp_list[r]) - (temp_list[r] - temp_list[m]))
        if gap < gap_min:
            gap_min = gap
        else:
            r -= 1
            break
    else:
        r -= 1
    
    num_list = sorted([temp_list[l] - temp_list[0], temp_list[m] - temp_list[l], temp_list[r] - temp_list[m], temp_list[n] - temp_list[r]])
    ans_temp = num_list[3] - num_list[0]
    if ans_temp < ans:
        ans = ans_temp
print(ans)
```

### cluster 36: 0% of solutions | same approach? [ ]

`b:max b:min b:next b:reversed c:comprehension c:for c:generator c:maxmin c:nested_loop c:set c:try c:while f:itertools.product m:itertools m:typing`

```python
# s569251287
#!/usr/bin/env python3
from itertools import product
import sys
try:
    from typing import List
except ImportError:
    pass


def bsearch1(i: int, a: "List[int]"):
    lb = 0
    rb = len(a) + 1
    while lb + 1 < rb:
        m = (lb + rb) // 2
        if a[m] > i:
            rb = m
        else:
            lb = m
    return lb


def bsearch2(i: int, a: "List[int]"):
    lb = 0
    rb = len(a) + 1
    while lb + 1 < rb:
        m = (lb + rb) // 2
        if a[m] > i:
            lb = m
        else:
            rb = m
    return lb


def solve(N: int, A: "List[int]"):
    cumleft = [0] * (N + 1)
    for i in range(N):
        cumleft[i + 1] = cumleft[i] + A[i]

    cumright = [0] * (N + 1)
    for i in reversed(range(N)):
        cumright[i] = cumright[i + 1] + A[i]

    mleft = [bsearch1(cumi // 2, cumleft) for cumi in cumleft]
    mright = [bsearch2(cumi // 2, cumright) for cumi in cumright]
    ans = cumright[0]
    for i in range(2, N + 1 - 2):
        j1s = {mleft[i] - 1, mleft[i], mleft[i] + 1} - {0, i}
        j2s = {mright[i] - 1, mright[i], mright[i] + 1} - {i, N}
        for j1, j2 in product(j1s, j2s):
            p = cumleft[j1]
            q = cumleft[i] - cumleft[j1]
            r = cumleft[j2] - cumleft[i]
            s = cumright[j2]
            ans = min(ans, max(p, q, r, s) - min(p, q, r, s))
    print(ans)


def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    A = [int(next(tokens)) for _ in range(N)]  # type: "List[int]"
    solve(N, A)


if __name__ == '__main__':
    main()
```

### cluster 37: 1% of solutions | same approach? [ ]

`b:max b:min b:sum c:bitwise c:comprehension c:for c:maxmin f:bisect.bisect_right m:bisect`

```python
# s480642723
from bisect import bisect_right as br
N = int(input())
A = [int(a) for a in input().split()]
s = sum(A)
S = [0] * (N+1)
for i in range(N):
    S[i+1] = S[i] + A[i]

mi = 1<<100
for i in range(1, N-1):
    sl = S[i]
    sr = s - sl
    a = br(S, sl//2)
    b = br(S, sl + sr//2)
    L = [S[a], S[i]-S[a], S[b]-S[i], s-S[b]]
    mi = min(mi, max(L) - min(L))
    L = [S[a], S[i]-S[a], S[b-1]-S[i], s-S[b-1]]
    mi = min(mi, max(L) - min(L))
    if a-1 >= 0:
        L = [S[a-1], S[i]-S[a-1], S[b]-S[i], s-S[b]]
        mi = min(mi, max(L) - min(L))
        L = [S[a-1], S[i]-S[a-1], S[b-1]-S[i], s-S[b-1]]
        mi = min(mi, max(L) - min(L))

print(mi)
```

```python
# s173932657
from bisect import bisect_right
n = int(input())
a = [int(x) for x in input().split()]

cum = [0]
for x in a:
  cum.append(cum[-1]+x)

ans = 10**30
for z in range(4):
  for i in range(2,n-1):
    b = cum[bisect_right(cum, cum[i]//2)-1+(z&1)]
    c = cum[i]-b
    d = cum[bisect_right(cum, (cum[n]-cum[i])//2+cum[i])-1+(z>>1&1)] - cum[i]
    e = cum[n] - (b+c+d)
    ans = min(ans, max(b,c,d,e) - min(b,c,d,e))
  
print(ans)
```

### cluster 38: 0% of solutions | same approach? [ ]

`b:max b:min b:sum c:for c:maxmin c:nested_loop c:slice m:math m:statistics`

```python
# s328064570
import statistics
import math

N = int(input())
A = list(map(int, input().split()))


ureshimi = []
k = 0
l = 2

B = 0
C = 0
D = 0
E = 0

sumBC = sum(A[0:2])
sumDE = sum(A) - sumBC

for i in range(2, N - 1):
    for j in range(k, i):
        if j == i - 1:
            k = j
            C = sumBC - B
            break
        elif B + A[j] >= sumBC / 2:
            if sumBC / 2 - B  > A[j] / 2:
                B += A[j]
                k = j + 1
                C = sumBC - B
                break
            else:
                k = j
                C = sumBC - B
                break
        B += A[j]
    for j in range(l, N):
        if j == N - 1:
            l = j
            E = sumDE - D
            break
        elif D + A[j] >= sumDE / 2:
            if sumDE / 2 - D > A[j] / 2:
                D += A[j]
                l = j + 1
                E = sumDE - D
                break
            else:
                l = j
                E = sumDE - D
                break
        D += A[j]
    ureshimi.append(max([B, C, D, E]) - min([B, C, D, E]))
    sumBC += A[i]
    sumDE -= A[i]
    D -= A[i]
        

print(min(ureshimi))
```

### cluster 39: 0% of solutions | same approach? [ ]

`b:max b:min b:sum c:for c:maxmin c:nested_loop m:collections`

```python
# s557622573
#import sys
#import numpy as np
#import math
#import itertools
#from fractions import Fraction
#import itertools
from collections import deque
#import heapq
#from fractions  import gcd
#input=sys.stdin.readline
#import bisect

n=int(input())
a=list(map(int,input().split()))
r=[0]*(n+1)
s=sum(a)
q=0
s=2
ans=10**9
for i in range(n):
    r[i+1]=r[i]+a[i]
for l in range(2,n-1):
    for i in range(q,l):
        if a[i]>r[l]-2*r[i]:
            q=i
            break
    for i in range(s,n):
        if a[i]>(r[-1]-r[l])-2*(r[i]-r[l]):
            s=i
            break
    M=max(r[q],r[l]-r[q],r[-1]-r[l]-(r[-1]-r[s]),r[-1]-r[s])
    m=min(r[q],r[l]-r[q],r[-1]-r[l]-(r[-1]-r[s]),r[-1]-r[s])
   
    ans=min(ans,(M-m))
print(ans)
```

### cluster 40: 0% of solutions | same approach? [ ]

`b:max b:min c:comprehension c:for c:maxmin f:bisect.bisect_left f:itertools.accumulate m:bisect m:collections m:heapq m:itertools m:math m:random m:string`

```python
# s592394206
from collections import defaultdict, deque, Counter
from heapq import heappush, heappop, heapify
import math
import bisect
import random
from itertools import permutations, accumulate, combinations
import sys
import string
from bisect import bisect_left, bisect_right
from math import factorial, ceil, floor


INF = float('inf')
def LI(): return list(map(int, sys.stdin.readline().split()))
def I(): return int(sys.stdin.readline())
def LS(): return sys.stdin.readline().split()
def S(): return sys.stdin.readline().strip()
def IR(n): return [I() for i in range(n)]
def LIR(n): return [LI() for i in range(n)]
def SR(n): return [S() for i in range(n)]
def LSR(n): return [LS() for i in range(n)]
def SRL(n): return [list(S()) for i in range(n)]
def MSRL(n): return [[int(j) for j in list(S())] for i in range(n)]
mod = 1000000007


n = I()
L = list(accumulate(LI() + [0]))
ret = INF
for second_point in range(2, n-1):
    left_sum = L[second_point - 1]
    right_sum = L[-1] - left_sum
    if L[bisect_left(L, left_sum/2)] - left_sum/2 < left_sum/2 - L[bisect_left(L, left_sum/2) - 1] or not bisect_left(L, left_sum/2):
        p = L[bisect_left(L, left_sum/2)]
    else:
        p = L[bisect_left(L, left_sum/2) - 1]
    q = left_sum - p
    if L[bisect_left(L, left_sum + right_sum/2)] - right_sum/2 - left_sum < left_sum + right_sum/2 - L[bisect_left(L, left_sum + right_sum/2) - 1]:
        s = L[-1] - L[bisect_left(L, left_sum + right_sum/2)]
    else:
        s = L[-1] - L[bisect_left(L, left_sum + right_sum/2) - 1]
    r = right_sum - s
    ret = min(ret, max(p, q, r, s) - min(p, q, r, s))


print(ret)
```

### cluster 41: 1% of solutions | same approach? [ ]

`b:max b:min c:comprehension c:for c:maxmin f:bisect.bisect_left m:bisect`

```python
# s625218682
import sys
sys.setrecursionlimit(2147483647)
INF=float("inf")
MOD=10**9+7
input=lambda :sys.stdin.readline().rstrip()
def resolve():
    from bisect import bisect_left as bisect
    n=int(input())
    A=list(map(int,input().split()))
    S=[0]*(n+1)
    for i in range(n):
        S[i+1]=S[i]+A[i]

    ans=INF
    for j in range(1,n):
        i=bisect(S,S[j]/2)
        k=bisect(S,(S[j]+S[-1])/2)
        ans=min(ans,max(S[i],S[j]-S[i],S[k]-S[j],S[-1]-S[k])-min(S[i],S[j]-S[i],S[k]-S[j],S[-1]-S[k]))
        ans=min(ans,max(S[i],S[j]-S[i],S[k-1]-S[j],S[-1]-S[k-1])-min(S[i],S[j]-S[i],S[k-1]-S[j],S[-1]-S[k-1]))
        ans=min(ans,max(S[i-1],S[j]-S[i-1],S[k]-S[j],S[-1]-S[k])-min(S[i-1],S[j]-S[i-1],S[k]-S[j],S[-1]-S[k]))
        ans=min(ans,max(S[i-1],S[j]-S[i-1],S[k-1]-S[j],S[-1]-S[k-1])-min(S[i-1],S[j]-S[i-1],S[k-1]-S[j],S[-1]-S[k-1]))
    print(ans)
resolve()
```

```python
# s599624063
n=int(input())
A=[int(i) for i in input().split()]
AA=[A[0]]
for i in range(1,n):
  AA.append(AA[-1]+A[i])
tot=AA[-1]
import bisect
ans=float("inf")
for i in range(1,n-2):
  cur=AA[i]
  l=bisect.bisect_left(AA,cur//2)
  if l==0:
    L1=[0,float("inf")]
  else:
    L1=[AA[l-1],cur-AA[l-1]]
  L2=[AA[l],cur-AA[l]]
  
  r=bisect.bisect_left(AA,cur+(tot-cur)//2)
  if r-1==i:
    R1=[0,float("inf")]
  else:
    R1=[AA[r-1]-cur,tot-AA[r-1]]
  R2=[AA[r]-cur,tot-AA[r]]
  A11=L1+R1
  A12=L1+R2
  A21=L2+R1
  A22=L2+R2
  a11=max(A11)-min(A11)
  a12=max(A12)-min(A12)
  a21=max(A21)-min(A21)
  a22=max(A22)-min(A22)

  ans=min(ans,a11,a12,a21,a22)
print(ans)
```

### cluster 42: 0% of solutions | same approach? [ ]

`b:max b:min c:for c:global c:lambda c:maxmin f:bisect.bisect_right f:itertools.accumulate m:bisect m:itertools m:os`

```python
# s983598528
import sys, os
from itertools import accumulate
import bisect

f = lambda:list(map(int,input().split()))
if 'local' in os.environ :
    sys.stdin = open('./input.txt', 'r')

n = f()[0]
def get_mid(b, i):
    global n
    front_i_sum = b[i]

    idx1 = bisect.bisect_right(b, front_i_sum/2)
    if idx1 == 0:
        idx1 = 1
        max_fisrt = max(b[0], b[i]-b[0])
        min_first = min(b[0], b[i]-b[0])
    
    else:


        max1 = b[idx1]
        min1 = b[i] - b[idx1]

        max2 = b[i] - b[idx1-1]
        min2 = b[idx1-1]

        if max1 - min1 >= max2 - min2:
            max_fisrt = max2
            min_first = min2
        else:
            max_fisrt = max1
            min_first = min1


    idx2 = bisect.bisect_right(b, front_i_sum + (b[n-1] - b[i])/2)

    if idx2 == i+1:
        max_s = max(b[i+1]- b[i], b[n-1]- b[i+1])
        min_s = min(b[i+1]- b[i], b[n-1]- b[i+1])

    else:
        max1 = b[idx2] - front_i_sum
        min1 = b[n-1] - b[idx2]

        max2 = b[n-1] - b[idx2-1]
        min2 = b[idx2-1] - front_i_sum

        if max1 - min1 >= max2 - min2:
            max_s = max2
            min_s = min2
        else:
            max_s = max1
            min_s = min1
    
    return max(max_fisrt, max_s) - min(min_first, min_s)


def solve():
    a = f()
    b = list(accumulate(a))

    ans = int(2e14)
    for i in range(1, n-2):
        ans = min(ans, get_mid(b, i))

    print(ans)




solve()
```

### cluster 43: 0% of solutions | same approach? [ ]

`b:max b:min c:for c:maxmin c:nested_loop c:recursion c:slice f:math.fabs m:math`

```python
# s464256845
# encoding: utf-8
import math
N = int(input())
A = list(map(int, input().split()))

def binsearch(seq, l, r, tar):
    # print("##", l, r, LmR[l:r + 1], tar)
    m = l + (r - l) // 2
    if l >= r: return l
    elif seq[m] < tar: return binsearch(seq, m + 1, r, tar)
    else: return binsearch(seq, l, m, tar)

# sum(A[i:j]) == Asum[j] - Asum[i]
Asum = [0]
tmp = 0
for Ai in A:
    tmp += Ai
    Asum.append(tmp)

LmR = []
for SAi in Asum[:-1]:
    LmR.append(-Asum[-1] + 2 * SAi)

b1, b3 = (1, 3)
parts = [A[0], A[1], A[2], Asum[N] - Asum[3]]
ans = max(parts) - min(parts)
for b2 in range(2, N - 1):
    parts[1] -= A[b2]
    parts[2] += A[b2]
    if b3 == b2: b3 = b2 + 1
    # b1
    for btmp in range(b1, b2):
        bfr = math.fabs((Asum[b2] - Asum[btmp]) - (Asum[btmp] - Asum[0]))
        aft = math.fabs((Asum[b2] - Asum[btmp + 1]) - (Asum[btmp + 1] - Asum[0]))
        if aft < bfr: continue
        else: break
    b1 = btmp
    # b3
    for btmp in range(b3, N):
        bfr = math.fabs((Asum[N] - Asum[btmp]) - (Asum[btmp] - Asum[b2]))
        aft = math.fabs((Asum[N] - Asum[btmp + 1]) - (Asum[btmp + 1] - Asum[b2]))
        if aft < bfr: continue
        else: break
    b3 = btmp
    # update
    parts = [Asum[b1], Asum[b2] - Asum[b1], Asum[b3] - Asum[b2], Asum[N] - Asum[b3]]
    if ans > max(parts) - min(parts): ans = max(parts) - min(parts)

print(ans)

# TLE
# # find b2 initial position (sub-optimal)
# tar = 0
# b2 = binsearch(LmR, 2, N - 2, tar)
# if tar - LmR[b2 - 1] < LmR[b2] - tar: b2 = max((2, b2 - 1))
# # b1
# tar = -(Asum[N] - Asum[b2])
# b1 = binsearch(LmR, 1, b2 - 1, tar)
# if tar - LmR[b1 - 1] < LmR[b1] - tar: b1 = max((1, b1 - 1))
# # b3
# tar = Asum[b2]
# b3 = binsearch(LmR, b2 + 1, N - 1, tar)
# if tar - LmR[b3 - 1] < LmR[b3] - tar: b3 = max((b2 + 1, b3 - 1))

# parts = (Asum[b1], Asum[b2] - Asum[b1], Asum[b3] - Asum[b2], Asum[-1] - Asum[b3])
# ans = max(parts) - min(parts)
# b2_init = b2

# # sweep b2
# for b2 in range(2, N - 1):
#     # escape
#     if b2 == b2_init: continue
#     elif LmR[b2] < -2 * ans: continue
#     elif LmR[b2] > 2 * ans: break
#     # b1
#     tar = -(Asum[N] - Asum[b2])
#     b1 = binsearch(LmR, 1, b2 - 1, tar)
#     if tar - LmR[b1 - 1] < LmR[b1] - tar: b1 = max((1, b1 - 1))
#     # escape
#     if math.fabs((Asum[b2] - Asum[b1]) - (Asum[b1])) >= ans: continue
#     # b3
#     tar = Asum[b2]
#     b3 = binsearch(LmR, b2 + 1, N - 1, tar)
#     if tar - LmR[b3 - 1] < LmR[b3] - tar: b3 = max((b2 + 1, b3 - 1))
#     parts = (Asum[b1], Asum[b2] - Asum[b1], Asum[b3] - Asum[b2], Asum[-1] - Asum[b3])
#     if max(parts) - min(parts) < ans: ans = max(parts) - min(parts)
    
# print(ans)
```

### cluster 44: 0% of solutions | same approach? [ ]

`b:max b:min c:for c:maxmin c:nested_loop c:set f:bisect.bisect m:bisect`

```python
# s298110696
INF = float('inf')
from bisect import bisect
N = int(input())
A = list(map(int,input().split()))
S = [0]*N
for i in range(N):
    S[i] = S[i-1]+A[i]

ans = INF
for i in range(2,N-1):
    j = bisect(S,S[i-1]/2)
    k = bisect(S,(S[-1]+S[i-1])/2)
    for p in {j-1,min(j,i-2)}:
        for q in {k-1,i,min(k,N-2)}:
            a,b,c,d = S[p],S[i-1]-S[p],S[q]-S[i-1],S[-1]-S[q]
            m = min(a,b,c,d)
            M = max(a,b,c,d)
            ans = min(ans,M-m)

print(ans)
```

### cluster 45: 0% of solutions | same approach? [ ]

`b:max b:min c:for c:maxmin f:bisect.bisect_left m:bisect m:itertools m:numpy`

```python
# s464286684
import numpy
from bisect import bisect_left, bisect_right
from itertools import accumulate

N = int(input())
A = list(map(int, input().split()))
for i in range(1,N):
  A[i]+=A[i-1]

ans=A[N-1]
for m in range(2,N-1):
  sum_left=A[m-1]
  i=bisect_left(A,sum_left/2)
  sum1=A[i]
  if i!=0:
    if A[i]+A[i-1]>sum_left:
      sum1=A[i-1]
  sum2=sum_left-sum1

  sum_right=A[N-1]-sum_left
  i=bisect_left(A,sum_left+sum_right/2)
  sum3=A[i]-sum_left
  if i!=m:
    if A[i]+A[i-1]-2*sum_left>sum_right:
      sum3=A[i-1]-sum_left
  sum4=sum_right-sum3
  max_sum=max(sum1,sum2,sum3,sum4)
  min_sum=min(sum1,sum2,sum3,sum4)
  dif=max_sum-min_sum
  if dif<ans:
    ans=dif

print(ans)
```

## p04020 (295 solutions, 49 clusters)

### cluster 0: 34% of solutions | same approach? [ ]

`c:comprehension c:for`

```python
# s201817813
N = int(input())
A = [int(input()) for i in range(N)]

ans = 0
for i in range(N):
    if A[i] >= 2:
        ans += A[i]//2
        A[i] -= (A[i]//2)*2
    if i != N-1:
        if A[i] == 1 and A[i+1] >= 1:
            A[i] = 0
            A[i+1] -= 1
            ans += 1
print(ans)
```

```python
# s559032734
n = int(input())
a = [int(input()) for _ in range(n)]
ans = 0
cur_sum = 0  # 0が入るまでのsum
for i in range(n):
    if a[i] == 0:
        ans += cur_sum // 2
        cur_sum = 0
    else:
        cur_sum += a[i]
ans += cur_sum // 2
print(ans)
```

### cluster 1: 32% of solutions | same approach? [ ]

`c:for`

```python
# s487601218
n = int(input())
a = []
for i in range(n):
    temp = int(input())
    a.append(temp)

counter = 0
for i in range(n):
    counter += a[i]//2
    a[i] = a[i]%2
    if a[i] == 1:
        if i != n-1 and a[i+1] > 0:
            a[i] += -1
            a[i+1] += -1
            counter += 1
print(counter)
```

```python
# s599312062
n = int(input())
a = []
for i in range(n):
 a.append(int(input()))
count = 0
for i in range(n):
 if (a[i] >= 2):
  count += int(a[i] / 2)
  a[i] = a[i] % 2
 if (i != n-1):
  if (a[i] >= a[i+1]):
   count += a[i+1]
   a[i] -= a[i+1]
   a[i+1] = 0
  else:
   count += a[i]
   a[i+1] -= a[i]
   a[i] = 0
print (count)
```

### cluster 2: 5% of solutions | same approach? [ ]

`b:min c:comprehension c:for c:maxmin`

```python
# s424108374
n = int(input())
a = [int(input()) for i in range(n)]

count=0

for i in range(n):
    if(a[i]>0):
        count+=(a[i]-1)//2
        a[i]=((a[i]-1))%2+1


for i in range(n-1):
    count+=a[i]//2
    a[i]=a[i]%2
    if((a[i]>0) & (a[i+1]>0)):
        MinNum=min(a[i],a[i+1])
        a[i]-=MinNum
        a[i+1]-=MinNum
        count = count+MinNum


count+=a[n-1]//2
a[n-1]=a[n-1]%2

print(count)
```

```python
# s944432568
#貪欲の手順がおかしかった
#同一ペアを組むのはそれ以下の数を除いた後
#editorial参照、さらに単純に0で区切ってn//2になる
n = int(input())
a = []
for _ in range(n):
    a_ = int(input())
    a.append(a_)
#print(a)
ans = 0
"""
for i in range(n-1):
    if a[i]&1:
        ans += a[i]//2
        a[i] = 1
    elif a[i] ==0:
        pass
    else:
        ans += a[i]//2-1
        a[i] = 2
print(a)
print(ans)
"""
for i in range(n-1):
    ans += a[i]//2
    a[i] -= (a[i]//2)*2
    ad = min(a[i],a[i+1])
    ans += ad
    a[i+1] -= ad
##この時点で最後まだ残っている
ans += a[n-1]//2
print(ans)
```

### cluster 3: 2% of solutions | same approach? [ ]

`b:divmod c:comprehension c:for`

```python
# s588773918
N = int(input())
A = [int(input()) for _ in range(N)]
ans = A[0] // 2
A[0] = A[0] % 2
for i in range(1, N):
    if A[i-1] > 0 and A[i-1] + A[i] >= 2:
        ans += 1; A[i] -= 1
    q, r = divmod(A[i], 2); A[i] = r
    ans += q
print(ans)
```

```python
# s243872919
N = int(input())
A = [int(input()) for _ in range(N)]
ans = 0
for i in range(N - 1):
    p, q = divmod(A[i], 2)
    ans += p
    if q and A[i + 1]:
        A[i + 1] += 1
ans += A[-1] // 2
print(ans)
```

### cluster 4: 2% of solutions | same approach? [ ]

`b:divmod c:for`

```python
# s213706308
#B
n = int(input())
cnt = 0
merge = 0
for _ in range(n):
    v = int(input())
    if v==0:
        merge = 0
    else:
        q,r = divmod(v,2)
        cnt += q
        cnt += (merge * r)
        merge = (1-merge)*r + (1-r)*merge
print(cnt)
```

```python
# s700993614
n = int(input())
temp = 0
ans = 0
for i in range(n):
    a = int(input())
    if a != 0:
        q, r = divmod(a+temp, 2)
        ans += q
        temp = r
    else:
        temp = 0
print(ans)
```

### cluster 5: 3% of solutions | same approach? [ ]

`b:sum c:comprehension c:for c:slice`

```python
# s145502698
N = int(input())
A = [int(input()) for _ in range(N)]
ans = 0
if 0 not in A:
  ans = sum(A)//2
else:
  now = 0
  for i in range(N):
    if A[i] == 0 or i == N-1:
      ans += sum(A[now:i+1])//2
      now = i+1
print(ans)
```

```python
# s906903312
N = int(input())
A = []
a = []
for i in range(N):
    x = int(input())
    if x==0:
        b = a[:]
        A.append(b)
        a = []
    else:
        a.append(x)
A.append(a)
cnt = 0
for a in A:
    c = sum(a)
    cnt += c//2
print(cnt)
```

### cluster 6: 1% of solutions | same approach? [ ]

`b:sum c:for`

```python
# s625210397
N=int(input())
t=[]
u=0
for i in range(N):
    s=int(input())
    if s!=0:
        t.append(s)
    if s==0:
        u+=(sum(t)//2)
        t=[]
u+=(sum(t)//2)
print(u)
```

```python
# s925692752
#B - Simplified mahjong
n=int(input())
modlists=[0]*(n+1)
for  i in range(n):
    s=int(input())
    modlists[i]=s
add=0
lefted=0
for i in range(n):
    if modlists[i]!=0:
        add+=modlists[i]
    elif modlists[i]==0:
        lefted+=add%2
        add=0
sums=sum(modlists)
print((sums-lefted)//2)
```

### cluster 7: 2% of solutions | same approach? [ ]

`c:comprehension c:for c:ternary`

```python
# s544991127
N = int(input())
A = [int(input()) for _ in range(N)]

ans = 0
rest = 0
for i, a in enumerate(A):
    if rest == 0:
        ans += a // 2
        rest = a % 2
    else:
        if (a + rest) % 2 == 0:
            ans += (a + rest) // 2
            rest = 0
        else:
            ans += (rest + a) // 2
            rest = 1 if a != 0 else 0

print(ans)
```

```python
# s582316183
import sys
N = int(sys.stdin.readline())
A = [int(sys.stdin.readline()) for _ in range(N)]
ans = 0
for i in range(1, N):
    ans += (A[i - 1] + A[i]) // 2
    if A[i]:
        A[i] = (A[i - 1] + A[i]) % 2
print(A[0] // 2 if N == 1 else ans)
```

### cluster 8: 1% of solutions | same approach? [ ]

`c:bitwise c:for`

```python
# s200868367
t=c=0
for _ in[0]*int(input()):i=int(input());c+=(i+t)//2;t=(i+t)%2&(i>0)
print(c)
```

```python
# s493621990
# https://atcoder.jp/contests/agc003/tasks/agc003_b

enu = enumerate
ra = range
N, *A = map(int, open(0).read().split())
ans = 0


# 先に作れるのは作ったのほうが本当によいのか？←だめ
'''
反例
1...1
2...2
3...1のとき、2同士で先にペアを作る前に上と下に配ったほうがいい
'''
# 1から順にgreedyでは？反例は？なさそう
# ただしカードがないときは作れない(stockが強制的に0になる)ので注意

stock = 0  # or 1
for a in A:
    if a == 0:
        stock = 0
        continue
    a += stock
    ans += a // 2
    stock = a & 1  # %2

print(ans)
```

### cluster 9: 1% of solutions | same approach? [ ]

`c:for c:ternary`

```python
# s089316772
n = int(input())
a1 = int(input())
flag = a1%2
ans = a1//2
for i in range(n-1):
    a = int(input())
    if flag:
        ans+=1 if 0<a else 0
        ans+=(a-1)//2 if a!=0 else 0
        flag=1 if a!=0 and (a-1)%2==1 else 0
    else:
        ans +=a//2
        flag=a%2
print(ans)
```

```python
# s790211068
n = int(input())
a_ls = []
for i in range(n):
    a_ls.append(int(input()))
flg = False
cnt = 0
for a in a_ls:
    if flg:
        a += 1
    cnt += a // 2
    if flg and a == 1:
        flg = False
    else:
        flg = True if a % 2 == 1 else False
print(cnt)
```

### cluster 10: 1% of solutions | same approach? [ ]

`b:enumerate c:comprehension c:for`

```python
# s011481880
n = int(input())
a = [int(input()) for _ in range(n)]

lsts = []
temp = []
for aa in a:
    if aa == 0:
        if temp:
            lsts.append(temp)
            temp = []
    else:
        temp.append(aa)
if temp: lsts.append(temp)

ans = 0

for lst in lsts:
    for i, aa in enumerate(lst):
        ans += aa // 2
        if i != len(lst)-1:
            lst[i+1] -= aa % 2
            ans += aa % 2

print(ans)
```

```python
# s084337270
from sys import stdin, exit
N = int(stdin.readline().rstrip())
A = [int(stdin.readline().rstrip()) for _ in range(N)]
tmp_sum = 0
ans = 0
idx = 0
for i, a in enumerate(A):
    if a == 0:
        ans += (tmp_sum // 2)
        idx = i
        tmp_sum = 0
    else:
        tmp_sum += a
        if i == N-1:
            ans += (tmp_sum // 2)
print(ans)
```

### cluster 11: 1% of solutions | same approach? [ ]

`c:bitwise c:comprehension c:for`

```python
# s485577175
N = int(input())
A = [int(input()) for _ in range(N)]
A.append(0)

ans = 0
for i in range(N):
    ans += A[i]//2
    if A[i]&1 and A[i+1]:
        A[i+1] -= 1
        ans += 1

print(ans)
```

```python
# s841544037
def main():
    n = int(input())
    a = [int(input()) for _ in range(n)]
    ans = 0
    for i in range(n):
        if a[i] == 0:
            continue
        ans += a[i]//2
        if i != n-1 and a[i]&1 and a[i+1] != 0:
            ans += 1
            a[i+1] -= 1
    print(ans)
if __name__ == "__main__":
    main()
```

### cluster 12: 1% of solutions | same approach? [ ]

`c:for c:while`

```python
# s579053889
n=int(input())
a=[]
for _ in range(n):
  a.append(int(input()))
i=0
c=0
ans=0
while i<=n-1:
  if a[i]==0:
    ans+=c//2
    i=i+1
    c=0
  else:
    c+=a[i]
    i=i+1
ans+=c//2
print(ans)
```

```python
# s071969280
#B
n = int(input())
a = []
for i in range(n):
    ai = int(input())
    a.append(ai)

cnt = 0
i = 0
while i < n:
    if a[i] >= 2:
        pairs = a[i] // 2
        cnt += pairs
        a[i] -= (pairs * 2)

    elif a[i] == 1:
        if i + 1 >= n:
            break

        if a[i + 1] > 0:
            cnt += 1
            a[i] -= 1
            a[i + 1] -= 1

        else:
            i += 1

    else:
        i += 1

print(cnt)
```

### cluster 13: 0% of solutions | same approach? [ ]

`a:clear c:for f:functools.reduce f:math.floor m:functools m:math m:operator`

```python
# s714662916
# -*- coding: utf-8 -*-
import math
from functools import reduce
from operator import add
if __name__ == '__main__':
    n = int(input())
    a = [0]
    ans = 0
    for i in range(n):
        tmp = int(input())
        a.append(tmp)
        if tmp == 0:
            ans += math.floor(reduce(add, a) // 2)
            a.clear()
            a.append(0)
    ans += math.floor(reduce(add, a) // 2)
    print(ans)
```

### cluster 14: 0% of solutions | same approach? [ ]

`a:count b:sum c:comprehension c:for`

```python
# s696346603
n=int(input())
a=[int(input()) for _ in range(n)]

if a.count(0)==0:
    print(sum(a)//2)
else:
    tmp_sum=0
    ans=0
    for i in range(n):
        if a[i]==0:
            ans+=tmp_sum//2
            tmp_sum=0
        else:
            tmp_sum+=a[i]
    ans+=tmp_sum//2

    print(ans)
```

### cluster 15: 0% of solutions | same approach? [ ]

`a:keys c:dict c:for f:collections.defaultdict m:collections`

```python
# s756404262
from collections import defaultdict
dic = defaultdict(int) 
N = int(input())
for i in range(N):
  temp = int(input())
  dic[i+1] = temp
#print(dic)
ans = 0
L = list(dic.keys())
nokori = -1
for i in range(N):
  if dic[L[i]] >= 1 and L[i]-nokori <= 1:
    ans += 1
    dic[L[i]] -=1
    nokori = -1
  ans += dic[L[i]]//2
  if dic[L[i]]%2 == 1:
    nokori = L[i]
print(ans)
```

### cluster 16: 0% of solutions | same approach? [ ]

`a:pop c:for c:lambda c:while`

```python
# s056760054
printn = lambda x: print(x,end='')
inn = lambda : int(input())
inl   = lambda: list(map(int, input().split()))
inm   = lambda:      map(int, input().split())
ins = lambda : input().strip()
DBG = True  and False
BIG = 10**18
R = 10**9 + 7

def ddprint(x):
  if DBG:
    print(x)

n = inn()
a = [0]
for i in range(1,n+1):
    a.append(inn())
ddprint(a)
sm = 0
while len(a)>0:
    sm += a[-1]//2
    if len(a)>1 and a[-1]%2==1 and a[-2]>0:
        sm += 1
        a[-2] -= 1
    a.pop()
print(sm)
```

### cluster 17: 0% of solutions | same approach? [ ]

`b:divmod b:min b:zip c:for c:maxmin c:slice`

```python
# s273767501
N,*A=map(int,open(0));p=f=0
for a,b in zip(A,A[1:]):d,m=divmod(a-f,2);f=min(m,b);p+=d+f
print(p+(A[-1]-f)//2)
```

### cluster 18: 1% of solutions | same approach? [ ]

`b:divmod c:comprehension c:for c:slice c:slice_step`

```python
# s866791528
# -*- coding: utf-8 -*-


def main():
    n = int(input())
    a = [int(input()) for _ in range(n)][::-1]
    ans = 0

    for i in range(n):
        p, q = divmod(a[i], 2)
        ans += p

        if q == 1:
            if (i + 1 <= n - 1) and (a[i + 1] >= 1):
                ans += 1
                a[i + 1] -= 1

    print(ans)


if __name__ == '__main__':
    main()
```

```python
# s582641454
import sys
read = sys.stdin.buffer.read
readline = sys.stdin.buffer.readline
readlines = sys.stdin.buffer.readlines
sys.setrecursionlimit(10 ** 7)

n = int(readline())
a = [int(readline()) for i in range(n)][::-1]
ans = 0
for i in range(n - 1):
    ans += a[i] // 2
    if a[i] % 2 == 1 and a[i + 1] != 0:
        a[i + 1] -= 1
        ans += 1
ans += a[-1] // 2
print(ans)
```

### cluster 19: 0% of solutions | same approach? [ ]

`b:divmod c:comprehension c:for f:numpy.array m:numpy`

```python
# s118614397
import numpy as np
N = int(input())
A = np.array([int(input()) for _ in range(N)])
ans = 0
for i in range(N-1):
    d,m = divmod(A[i],2)
    ans += d
    if m == 1:
        if A[i+1] > 0:
            A[i+1] -= 1
            ans += 1

ans += A[-1]//2
print(ans)
```

### cluster 20: 1% of solutions | same approach? [ ]

`b:enumerate c:comprehension c:for m:bisect m:collections m:fractions m:heapq m:itertools m:math m:pprint`

```python
# s041520545
import sys
from collections import defaultdict, deque
import bisect
from heapq import *
from math import factorial, ceil, floor
from collections import defaultdict
import itertools
sys.setrecursionlimit(200000)
input = sys.stdin.readline

# N, M, = map(int, input().split())
# N = int(input())
# L = [int(v) for v in input().split()]
# L = [[int(v) for v in input().split()] for _ in range(N)]
# L = [int(input()) for _ in range(N)]
# L = [list(input().strip())  for _ in range(N)]
# S = input().strip()

N, = map(int, input().split())
L = [int(input()) for _ in range(N)]

ans = 0
for i in range(N):
    ans += L[i] //2
    L[i] = L[i] % 2

    if i < N - 1:
        if L[i] == 1 and L[i + 1] >= 1:
            L[i] = 0
            L[i + 1] -= 1
            ans += 1

print(ans)
```

```python
# s833368004
from collections import Counter,defaultdict,deque
from heapq import heappop,heappush,heapify
import sys,bisect,math,itertools,fractions,pprint
sys.setrecursionlimit(10**8)
mod = 10**9+7
INF = float('inf')
def inp(): return int(sys.stdin.readline())
def inpl(): return list(map(int, sys.stdin.readline().split()))
def inpln(n): return list(int(sys.stdin.readline()) for i in range(n))

n = inp()
A = [inp() for i in range(n)]
rem = 0
res = 0
for i,a in enumerate(A):
    res += (a+rem)//2
    if a != 0:
        rem = (a+rem)%2
    else:
        rem = 0
print(res)
```

### cluster 21: 0% of solutions | same approach? [ ]

`b:max b:min c:comprehension c:for c:maxmin c:slice c:slice_step`

```python
# s963096814
N = int(input())
A = [int(input()) for _ in range(N)]


def counter(ar):
    count = 0
    for i in range(N):
        # print(i, ar, count)
        if i > 0:
            c = min(ar[i - 1], ar[i])
            ar[i - 1] -= c
            ar[i] -= c
            count += c
        c = ar[i] // 2
        ar[i] -= c * 2
        count += c
        if i < N - 1:
            c = min(ar[i], ar[i + 1])
            ar[i] -= c
            ar[i + 1] -= c
            count += c
    return count

# print(N)
# print(A)

# greedy left -> right, left <- right, take max
AA1 = A[:]
c1 = counter(AA1)
AA2 = A[::-1]
c2 = counter(AA2)
# print(c1)
# print(c2)
print(max(c1, c2))
```

### cluster 22: 0% of solutions | same approach? [ ]

`b:max c:comprehension c:lambda c:maxmin f:functools.reduce m:functools`

```python
# s355933428
from functools import reduce

# 入力
N = int(input())
A = [int(input()) for _ in range(N)]

# 貪欲法に基づき、小さい整数から順にペアを作成
ans = reduce(
    lambda acc, a: (acc[0] + (a + acc[1]) // 2, max(0, a - acc[1]) % 2),
    A,
    (0, 0)
)[0]

# 出力
print(ans)
```

### cluster 23: 0% of solutions | same approach? [ ]

`b:max c:for c:lambda c:maxmin m:itertools`

```python
# s884458772
import sys
stdin = sys.stdin
import itertools

mod = 10**9 + 7

ns = lambda: stdin.readline().rstrip()
ni = lambda: int(ns())
na = lambda: list(map(int, stdin.readline().split()))

N = ni()
A = list()
for _ in range(N):
    A.append(ni())
cnt = 0
if N==1:
    print(A[0]//2)
    quit()
for i in range(N-1):
    ccnt = (A[i] + A[i+1]) //2
    A[i+1] -= max(0, ccnt*2 - A[i])
    A[i] = max(0, A[i]-ccnt*2)
    cnt += ccnt
print(cnt)
```

### cluster 24: 0% of solutions | same approach? [ ]

`b:max c:for c:maxmin`

```python
# s020080037
n=int(input())
b=int(input())
a=b//2;b%=2
for i in range(n-1):
  c=int(input())
  t=(b+c)//2
  a+=t
  b=c-max(0,t*2-b)
print(a)
```

### cluster 25: 0% of solutions | same approach? [ ]

`b:next c:comprehension c:for c:generator c:nested_loop`

```python
# s876643774
#!/usr/bin/env python3
import sys

def solve(N: int, A: "List[int]"):
    A.append(0)
    answer = 0
    for i in range(N):
        answer += A[i]//2
        A[i] %= 2
        if A[i] > 0 and A[i+1] > 0:
            A[i+1] -= 1
            answer += 1

    print(answer)
    return


def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    A = [int(next(tokens)) for _ in range(N)]  # type: "List[int]"
    solve(N, A)

if __name__ == '__main__':
    main()
```

### cluster 26: 0% of solutions | same approach? [ ]

`b:zip c:comprehension c:for m:bisect m:collections m:copy m:decimal m:functools m:heapq m:itertools m:math m:operator m:re m:string`

```python
# s826254236
import sys, re
from collections import deque, defaultdict, Counter
from math import ceil, sqrt, hypot, factorial, pi, sin, cos, tan, asin, acos, atan, radians, degrees, log2, gcd
from itertools import accumulate, permutations, combinations, combinations_with_replacement, product, groupby
from operator import itemgetter, mul
from copy import deepcopy
from string import ascii_lowercase, ascii_uppercase, digits
from bisect import bisect, bisect_left, insort, insort_left
from heapq import heappush, heappop
from functools import reduce
def input(): return sys.stdin.readline().strip()
def INT(): return int(input())
def MAP(): return map(int, input().split())
def LIST(): return list(map(int, input().split()))
def TUPLE(): return tuple(map(int, input().split()))
def ZIP(n): return zip(*(MAP() for _ in range(n)))
sys.setrecursionlimit(10 ** 9)
INF = float('inf')
mod = 10 ** 9 + 7 
#mod = 998244353
from decimal import *
#import numpy as np
#decimal.getcontext().prec = 10

N = INT()
A = [INT() for _ in range(N)]

ans = 0
cnt = 0
for x in A:
	if x != 0:
		cnt += x
	else:
		ans += cnt//2
		cnt = 0
ans += cnt//2

print(ans)
```

### cluster 27: 0% of solutions | same approach? [ ]

`b:zip c:for`

```python
# s069678697
n = int(input())
cnt = [0]*n
for i in range(n):
    a = int(input())
    cnt[i] += a

ans = 0
for i, j in zip(range(n-1), range(1, n)):
    x, y = cnt[i], cnt[j]
    z = x//2
    cnt[i] -= 2*z
    ans += z
    if cnt[i] == 0:
        continue
    if 0 < y:
        ans += 1
        cnt[i] -= 1
        cnt[j] -= 1
else:
    ans += cnt[-1]//2

print(ans)
```

### cluster 28: 1% of solutions | same approach? [ ]

`c:bitwise c:comprehension c:for c:lambda m:bisect m:collections m:heapq m:itertools m:math m:random`

```python
# s744629110
#!usr/bin/env python3
from collections import defaultdict,deque
from heapq import heappush, heappop
import sys
import math
import bisect
import random
def LI(): return [int(x) for x in sys.stdin.readline().split()]
def I(): return int(sys.stdin.readline())
def LS():return [list(x) for x in sys.stdin.readline().split()]
def S():
    res = list(sys.stdin.readline())
    if res[-1] == "\n":
        return res[:-1]
    return res
def IR(n):
    return [I() for i in range(n)]
def LIR(n):
    return [LI() for i in range(n)]
def SR(n):
    return [S() for i in range(n)]
def LSR(n):
    return [LS() for i in range(n)]

sys.setrecursionlimit(1000000)
mod = 1000000007

#A
def A():

    return

#B
def B():
    n = I()
    a = IR(n)
    ans = 0
    b = [0]*(n+1)
    for i in range(n):
        ans += (a[i]+b[i])>>1
        if (a[i]%2)^(b[i]%2) and a[i]:
            b[i+1] += 1
    print(ans)
    return

#C
def C():

    return

#D
def D():

    return

#E
def E():

    return

#F
def F():

    return

#Solve
if __name__ == "__main__":
    B()
```

```python
# s606268438
#!/usr/bin/env python3
from collections import defaultdict,deque
from heapq import heappush, heappop
from bisect import bisect_left, bisect_right
import sys, random, itertools, math
sys.setrecursionlimit(10**5)
input = sys.stdin.readline
sqrt = math.sqrt
def LI(): return list(map(int, input().split()))
def LF(): return list(map(float, input().split()))
def LI_(): return list(map(lambda x: int(x)-1, input().split()))
def II(): return int(input())
def IF(): return float(input())
def S(): return input().rstrip()
def LS(): return S().split()
def IR(n): return [II() for _ in range(n)]
def LIR(n): return [LI() for _ in range(n)]
def FR(n): return [IF() for _ in range(n)]
def LFR(n): return [LI() for _ in range(n)]
def LIR_(n): return [LI_() for _ in range(n)]
def SR(n): return [S() for _ in range(n)]
def LSR(n): return [LS() for _ in range(n)]
mod = 1000000007
inf = 1e10

#solve
def solve():
    n = II()
    a = IR(n)
    ans = 0
    for i in range(n - 1):
        if a[i] & 1 and a[i + 1]:
            ans += 1
            a[i + 1] -= 1
        ans += a[i] >> 1
    ans += a[-1] >> 1
    print(ans)
    return


#main
if __name__ == '__main__':
    solve()
```

### cluster 29: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:lambda m:bisect m:collections m:copy m:heapq m:itertools m:math m:string`

```python
# s790293721
import bisect, collections, copy, heapq, itertools, math, string, sys
input = lambda: sys.stdin.readline().rstrip() 
sys.setrecursionlimit(10**7)
INF = float('inf')
def I(): return int(input())
def F(): return float(input())
def SS(): return input()
def LI(): return [int(x) for x in input().split()]
def LI_(): return [int(x)-1 for x in input().split()]
def LF(): return [float(x) for x in input().split()]
def LSS(): return input().split()

def resolve():
    N = I()
    A = [I() for _ in range(N)]

    # 奇数個の山同士を相殺して偶数個の山にした後同数字ペアを作る
    # 奇数個の山の間に0個の山が無ければ全て取れる
    # 言い換えれば0個の山の間は0,1個残しで取り切れる
    A_cum = [0] * (N + 1)
    zero = [0]
    for i in range(N):
        A_cum[i+1] = A_cum[i] + A[i]
        if A[i] == 0:
            zero.append(i)
    zero.append(N)

    ans = 0
    for i in range(len(zero) - 1):
        ans += (A_cum[zero[i+1]] - A_cum[zero[i]]) // 2

    print(ans)

if __name__ == '__main__':
    resolve()
```

### cluster 30: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:ternary m:copy m:math`

```python
# s724814522
#!/usr/bin/env python3

import sys, math, copy
# import fractions, itertools
# import numpy as np
# import scipy
# sys.setrecursionlimit(1000000)

HUGE = 2147483647
HUGEL = 9223372036854775807
ABC = "abcdefghijklmnopqrstuvwxyz"

def main():
    n = int(input())
    an = [int(input()) for i in range(n)]
    assert len(an) == n

    res = 0
    prev = 0
    for i in range(n):
        avail = prev + an[i]
        res += avail // 2
        prev = avail % 2 if an[i] > 1 else 0
    print(res)

main()
```

### cluster 31: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:while m:bisect m:heapq`

```python
# s208237266
import sys,bisect,heapq

mod = 10**9+7
dd = ((-1, 0), (0, -1), (1, 0), (0, 1))

def I(): return(int(sys.stdin.readline()))
def LI(): return([int(x) for x in sys.stdin.readline().split()])
def IR(n): return([I() for _ in range(n)])
def S(): return(input())

def GCD(a,b):
    while(a%b != 0):
        a,b = b,a%b
    return b

def LCM(a,b):
    return a*b//GCD(a,b)

def main():
    N = I()
    A = IR(N)
    r = 0
    o = 0
    for a in A:
        if o==0:
            r += a//2
            o = a%2
        else:
            if a%2 == 1:
                r += (a+1)//2
                o = 0
            elif a>=2:
                r += a//2
                o = 1
            else:
                o = 0
    return r

if __name__ == "__main__":
    print(main())
```

### cluster 32: 1% of solutions | same approach? [ ]

`c:comprehension c:for m:bisect m:collections m:datetime m:heapq m:itertools m:math m:queue m:string`

```python
# s753020457
from collections import defaultdict,deque
import sys,heapq,bisect,math,itertools,string,queue,datetime
sys.setrecursionlimit(10**8)
INF = float('inf')
mod = 10**9+7
eps = 10**-7
def inpl(): return list(map(int, input().split()))
def inpls(): return list(input().split())

N = int(input())
aa = [int(input()) for i in range(N)]

ans = aa[0]//2
aa[0] %= 2
for i in range(1,N):
    if aa[i-1] > 0 and aa[i] > 0:
        aa[i-1] -= 1
        aa[i] -= 1
        ans += 1
    ans += aa[i]//2
    aa[i] %= 2
    
print(ans)
```

```python
# s599786952
from collections import Counter, defaultdict
import sys
sys.setrecursionlimit(10 ** 5 + 10)
# input = sys.stdin.readline
from math import factorial
import heapq, bisect
import math
import itertools
# from copy import deepcopy, copy

import queue
from collections import deque



def main():
    num = int(input())
    data = [int(input()) for i in range(num)]

    ans = 0
    for i in range(num):
        if i == 0:
            ans += data[i] // 2
            data[i] = data[i] % 2
        else:
            ans += (data[i] + data[i - 1]) // 2
            if data[i] != 0:
                data[i] = (data[i] + data[i - 1]) % 2
    print(ans)



if __name__ == '__main__':
    main()
```

### cluster 33: 1% of solutions | same approach? [ ]

`c:comprehension c:for m:bisect m:collections m:functools m:heapq m:itertools m:math m:operator m:random m:string`

```python
# s945423202
from collections import defaultdict, deque, Counter
from heapq import heappush, heappop, heapify
import math
import bisect
import random
from itertools import permutations, accumulate, combinations, product
import sys
import string
from bisect import bisect_left, bisect_right
from math import factorial, ceil, floor
from operator import mul
from functools import reduce


INF = float('inf')
def LI(): return list(map(int, sys.stdin.readline().split()))
def I(): return int(sys.stdin.readline())
def LS(): return sys.stdin.readline().split()
def S(): return sys.stdin.readline().strip()
def IR(n): return [I() for i in range(n)]
def LIR(n): return [LI() for i in range(n)]
def SR(n): return [S() for i in range(n)]
def LSR(n): return [LS() for i in range(n)]
def SRL(n): return [list(S()) for i in range(n)]
def MSRL(n): return [[int(j) for j in list(S())] for i in range(n)]
mod = 1000000007


n = I()
A = IR(n)
ans = 0
cur = 0
for i in range(n):
    if not A[i]:
        cur = 0
    else:
        if cur % 2:
            ans += 1
            A[i] -= 1
        ans += A[i] // 2
        cur = A[i] % 2


print(ans)
```

```python
# s217164109
#!/usr/bin/env python3

import sys
import math
from bisect import bisect_right as br
from bisect import bisect_left as bl
sys.setrecursionlimit(2147483647)
from heapq import heappush, heappop,heappushpop
from collections import defaultdict
from itertools import accumulate
from collections import Counter
from collections import deque
from operator import itemgetter
from itertools import permutations
mod = 10**9 + 7
inf = float('inf')
def I(): return int(sys.stdin.readline())
def LI(): return list(map(int,sys.stdin.readline().split()))

n = I()
a = [I() for _ in range(n)]
ans = 0
for i in range(n):
    ans += a[i] // 2
    a[i] = a[i] % 2
    if i < n-1:
        if a[i+1] and a[i]:
            ans += 1
            a[i+1] -= 1
print(ans)
```

### cluster 34: 0% of solutions | same approach? [ ]

`c:comprehension c:for m:collections`

```python
# s966731452
import sys
sys.setrecursionlimit(10**7)
INF = 10 ** 18
MOD = 10 ** 9 + 7
def LI(): return [int(x) for x in sys.stdin.readline().split()]
def LI_(): return [int(x) - 1 for x in sys.stdin.readline().split()]
def LF(): return [float(x) for x in sys.stdin.readline().split()]
def LS(): return sys.stdin.readline().split()
def II(): return int(sys.stdin.readline())
def SI(): return input()

from collections import Counter

def main():
    N = II()
    A = []
    for _ in range(N):
        A.append(II())
    ans = 0
    tmp = 0
    for a in A:
        if a > 0:
            tmp += a
        else:
            ans += tmp // 2
            tmp = 0
    ans += tmp // 2

    return ans

print(main())
```

### cluster 35: 0% of solutions | same approach? [ ]

`c:comprehension c:for m:copy`

```python
# s049029731
from copy import copy
n=int(input())
a=[0]+[int(input()) for _ in range(n)]
ans=0
for i in range(n):
  ans+=(a[i+1]+a[i])//2
  if a[i+1]:a[i+1]=(a[i+1]+a[i])%2
print(ans)
```

### cluster 36: 0% of solutions | same approach? [ ]

`c:comprehension c:for m:fractions m:numpy`

```python
# s911978926
import numpy as np
import fractions
N = int(input())
a = [int(input()) for i in range(N)]
res = 0
flg = 0
for i in range(N):
    if flg == 1 and a[i] >= 1:
        res += 1
        flg = 0
        a[i] -= 1
    if flg == 1:
        flg = 0
    res += a[i]//2
    a[i] -= (a[i]//2)*2
    if a[i] == 1:
        flg = 1
print(res)
```

### cluster 37: 0% of solutions | same approach? [ ]

`c:comprehension c:for m:functools`

```python
# s056731805
import sys
INF = 10 ** 10
MOD = 10 ** 9 + 7
from functools import lru_cache
sys.setrecursionlimit(100000000)

def main():
    n = int(input())
    a = [int(input()) for _ in range(n)]
    ans = 0
    for i in range(n):
        ans += a[i]//2
        if i != n - 1:
            if a[i]%2 == 1 and a[i + 1] > 0:
                ans += 1
                a[i + 1] -= 1
    
    print(ans)
if __name__ =='__main__':
    main()
```

### cluster 38: 0% of solutions | same approach? [ ]

`c:comprehension c:nested_loop c:while`

```python
# s685344049
n = int(input())
a = [int(input()) for _ in range(n)]
ans = 0
l = r = 0
while l < n:
    s = 0
    while r < n and a[r] > 0:
        s += a[r]
        r += 1
    ans += s // 2
    l = r + 1
    r = l
print(ans)
```

### cluster 39: 0% of solutions | same approach? [ ]

`c:for c:lambda`

```python
# s314934982
import sys

read = sys.stdin.buffer.read
readline = sys.stdin.buffer.readline

in_n = lambda: int(readline())
in_nn = lambda: map(int, readline().split())
in_nl = lambda: list(map(int, readline().split()))
in_na = lambda: map(int, read().split())
in_s = lambda: readline().rstrip().decode('utf-8')


def main():

    N = in_n()
    A = list(in_na())

    if N == 1:
        print(A[0] // 2)
        exit()

    ans = 0
    for i in range(N):
        if A[i] >= 3:
            if A[i] % 2 == 0:
                ans += (A[i] - 2) // 2
                A[i] = 2
            else:
                ans += (A[i] - 1) // 2
                A[i] = 1

    for i in range(N - 1):
        if A[i] == 2 and A[i + 1] == 0:
            A[i] = 0
            ans += 1
        elif A[i] == 2 and A[i + 1] == 1:
            A[i], A[i + 1] = 0, 1
            ans += 1
        elif A[i] == 2 and A[i + 1] == 2:
            A[i], A[i + 1] = 0, 0
            ans += 2
        elif A[i] == 1 and A[i + 1] == 1:
            A[i], A[i + 1] = 0, 0
            ans += 1
        elif A[i] == 1 and A[i + 1] == 2:
            A[i], A[i + 1] = 0, 1
            ans += 1
        elif A[i] == 0 and A[i + 1] == 2:
            A[i], A[i + 1] = 0, 0
            ans += 1

    print(ans)


if __name__ == '__main__':
    main()
```

### cluster 40: 0% of solutions | same approach? [ ]

`c:for c:lambda c:ternary m:collections m:heapq m:itertools m:math`

```python
# s464718353
ma = lambda :map(int,input().split())
lma = lambda :list(map(int,input().split()))
tma = lambda :tuple(map(int,input().split()))
ni = lambda:int(input())
yn = lambda fl:print("Yes") if fl else print("No")
import collections
import math
import itertools
import heapq as hq

n = ni()
A = []
ans = 0
tmp=0
for i in range(n):
    a = ni()
    if a==0:
        ans+=tmp//2
        tmp=0
    else:
        tmp+=a
ans+=tmp//2
print(ans)
```

### cluster 41: 0% of solutions | same approach? [ ]

`c:for c:lambda m:bisect m:collections m:copy m:decimal m:fractions m:heapq m:itertools m:math m:numpy m:queue`

```python
# s904821012
import sys

# import re
import math
import collections
# import decimal
import bisect
import itertools
import fractions
# import functools
import copy
import heapq
import decimal
# import statistics
import queue
import numpy as np

sys.setrecursionlimit(10000001)
INF = 10 ** 16
MOD = 10 ** 9 + 7

ni = lambda: int(sys.stdin.readline())
ns = lambda: map(int, sys.stdin.readline().split())
na = lambda: list(map(int, sys.stdin.readline().split()))


# ===CODE===


def main():
    n = ni()
    ans = 0
    cnt = 0
    for _ in range(n):
        ai = ni()
        if ai == 0:
            ans += cnt // 2
            cnt = 0
        else:
            cnt += ai
    ans += cnt // 2

    print(ans)


if __name__ == '__main__':
    main()
```

### cluster 42: 0% of solutions | same approach? [ ]

`c:for m:array m:bisect m:collections m:fractions m:heapq m:itertools m:math m:random m:re m:string m:time`

```python
# s740867729
import math,string,itertools,fractions,heapq,collections,re,array,bisect,sys,random,time

sys.setrecursionlimit(10**7)
inf = 10**9

n = int(input())
c = r = 0
for _ in range(n):
    a = int(input())
    if a == 0:
        c = 0
        continue
    r += c
    a -= c
    r += a // 2
    c = a % 2
print(r)
```

### cluster 43: 0% of solutions | same approach? [ ]

`c:for m:bisect m:collections m:copy m:heapq m:itertools m:math m:operator m:queue m:string m:time`

```python
# s745889856
from math import ceil,floor,factorial,gcd,sqrt,log2,cos,sin,tan,acos,asin,atan,degrees,radians,pi,inf
from itertools import accumulate,groupby,permutations,combinations,product,combinations_with_replacement
from collections import deque,defaultdict,Counter
from bisect import bisect_left,bisect_right
from operator import itemgetter
from heapq import heapify,heappop,heappush
from queue import Queue,LifoQueue,PriorityQueue
from copy import deepcopy
from time import time
import string
import sys
sys.setrecursionlimit(10 ** 7)
def input() : return sys.stdin.readline().strip()
def INT()   : return int(input())
def MAP()   : return map(int,input().split())
def LIST()  : return list(MAP())

n = INT()
a = [0]*n
for i in range(n):
    a[i] = INT()

ans = 0
for i in range(n-1):
    ans += a[i]//2
    a[i] %= 2
    if a[i] == 1 and a[i+1] >= 1:
        ans += 1
        a[i] -= 1
        a[i+1] -= 1
ans += a[n-1]//2
print(ans)
```

### cluster 44: 0% of solutions | same approach? [ ]

`c:for m:bisect m:collections m:math m:string`

```python
# s996934373
# -*- coding: utf-8 -*-
import sys
from collections import deque, defaultdict
from math import sqrt, factorial, gcd, ceil, atan, pi
# def input(): return sys.stdin.readline()[:-1] # warning not \n
# def input(): return sys.stdin.buffer.readline().strip() # warning bytes
# def input(): return sys.stdin.buffer.readline().decode('utf-8')
import string
# string.ascii_lowercase
from bisect import bisect_left
MOD = int(1e9)+7
INF = float('inf')


def solve():
    # n, m = [int(x) for x in input().split()]
    # n, m = [int(x) for x in input().split()]
    n = int(input())
    a = []
    for i in range(n):
        a.append(int(input()))
    ans = 0
    
    x = 0
    for e in a:
        if e:
            x += e
        else:
            ans += x // 2
            x = 0
    ans += x // 2
    print(ans)




t = 1
# t = int(input())
for case in range(1,t+1):
    ans = solve()


"""

"""
```

### cluster 45: 0% of solutions | same approach? [ ]

`c:for m:collections`

```python
# s093470341
from collections import Counter
n = int(input())
count=0
res = 0
for _ in range(n):
  a = int(input())
  if res < a:
    tmp = (a-res)%2
    count += res+(a-tmp-res)//2
    res = tmp
  else:
    count += a
    res = 0
    
print(count)
```

### cluster 46: 0% of solutions | same approach? [ ]

`c:for m:collections m:heapq m:math m:queue`

```python
# s205937157
import math
#import numpy as np
import queue
from collections import deque,defaultdict
import heapq as hpq
from sys import stdin,setrecursionlimit
#from scipy.sparse.csgraph import dijkstra
#from scipy.sparse import csr_matrix
ipt = stdin.readline
setrecursionlimit(10**7)

def main():
    n = int(ipt())
    ans = 0
    pi = 0
    for _ in range(n):
        a = int(ipt())
        if a == 0:
            pi = 0
        else:
            ans += (pi+a)//2
            pi = (pi+a)%2
    print(ans)

    return

if __name__ == '__main__':
    main()
```

### cluster 47: 0% of solutions | same approach? [ ]

`c:for m:math`

```python
# s250010576
import math
N=int(input())
ans=0
cnt=0
for i in range(N):
  a=int(input())
  if a!=0:
    cnt+=a
  else:
    ans+=cnt//2
    cnt=0

print(ans+cnt//2)
```

### cluster 48: 0% of solutions | same approach? [ ]

`c:while`

```python
# s339061719
N = int(input())
ans = 0
tmp = 0
i = 0
while i < N:
  a = int(input())
  if a == 0:
    ans += tmp //2
    tmp = 0
  else:
    tmp += a
  i += 1
ans += tmp // 2
print(ans)
```

## p02556 (296 solutions, 64 clusters)

### cluster 0: 45% of solutions | same approach? [ ]

`b:max b:min c:for c:maxmin`

```python
# s981938926
n = int(input())
maxx, minx, maxy, miny = -10**10, 10**10, -10**10, 10**10
for _ in range(n):
	x, y = map(int, input().split())
	x, y = x+y, x-y
	maxx = max(maxx, x)
	minx = min(minx, x)
	maxy = max(maxy, y)
	miny = min(miny, y)
print(max(maxx - minx, maxy - miny))
```

```python
# s210657363
n=int(input())
a=[]
b=[]
for c in range(n):
    x,y=map(int,input().split())
    a.append(x+y)
    b.append(x-y)
s1=max(a)-min(a)
s2=max(b)-min(b)
print(max(s1,s2))
```

### cluster 1: 15% of solutions | same approach? [ ]

`a:sort b:max c:for c:maxmin c:sort`

```python
# s820087275
l = []
z = []
w = []
n = int(input())
for i in range(n):
    x,y = map(int,input().split())
    l.append([x+y,x,y])
    z.append(x+y)
    w.append(x-y)

l.sort()
z.sort()
w.sort()

ans = max(z[-1]-z[0],w[-1]-w[0])

print(ans)
```

```python
# s811355062
import sys
input = sys.stdin.readline

N = int(input())
xy = [[int(i) for i in input().split()] for _ in range(N)]

d1 = []
d2 = []
for x, y in xy :
  d1.append(x + y)
  d2.append(x - y)

d1.sort(reverse=True)
d2.sort(reverse=True)

print(max(
  d1[0] - d1[-1],
  d2[0] - d2[-1],
))
```

### cluster 2: 5% of solutions | same approach? [ ]

`b:max b:min b:zip c:comprehension c:for c:maxmin`

```python
# s949928848
N = int(input())
XY = [list(map(int,input().split())) for _ in range(N)]

ans = 0

def measure(originX,originY):
    dist = []
    for X,Y in XY:
        dist.append(abs(X-originX)+abs(Y-originY))
    return max(dist)-min(dist)

originX = 0
originY = 0
ans = max(ans,measure(originX,originY))

originX = 10**9
originY = 0
ans = max(ans,measure(originX,originY))

originX = 0
originY = 10**9
ans = max(ans,measure(originX,originY))

originX = 10**9
originY = 10**9
ans = max(ans,measure(originX,originY))

print(ans)
```

```python
# s443622419
#!/usr/bin/env python3


def get_points_and_convert(pts):
    x, y = pts
    return x + y, x - y


def main():
    n = int(input())
    points = [
        get_points_and_convert(map(int, input().split()))
        for _ in range(n)
    ]
    plus_coords, minus_coords = list(zip(*points))
    plus_dist = max(plus_coords) - min(plus_coords)
    minus_dist = max(minus_coords) - min(minus_coords)
    print(max(plus_dist, minus_dist))


if __name__ == '__main__':
    main()
```

### cluster 3: 2% of solutions | same approach? [ ]

`b:max b:min c:comprehension c:maxmin`

```python
# s626979447
n = int(input())
xy = [list(map(int, input().split())) for i in range(n)]
a = [x+y for x,y in xy]
b = [x-y for x,y in xy]
ans = max(max(a)-min(a), max(b)-min(b))
print(ans)
```

```python
# s395148806
n = int(input())
xy = [list(map(int,input().split())) for _ in range(n)]

L1 = [i[0] + i[1] for i in xy]
L2 = [i[0] - i[1] for i in xy]

m1 = max(L1) - min(L1)
m2 = max(L2) - min(L2)

print( max(m1, m2) )
```

### cluster 4: 1% of solutions | same approach? [ ]

`a:sort b:max c:comprehension c:maxmin c:sort`

```python
# s708942406
N = int(input())
xy = [list(map(int, input().split())) for _ in range(N)]
z = [x + y for x, y in xy]
w = [x - y for x, y in xy]
z.sort()
w.sort()

ans = max(z[-1] - z[0], w[-1] - w[0])
print(ans)
```

```python
# s569639603
#n,m=map(int,input().split())
#a=list(map(int,input()))
#s=input()
def main(n,xy):
  d=[x+y for x,y in xy]
  d.sort()
  ans=d[-1]-d[0]
  maxx=max([x for x,y in xy])
  dr=[(maxx-x)+y for x,y in xy]
  dr.sort()
  ans=max(ans,dr[-1]-dr[0])
  return ans
n=int(input())
xy=[list(map(int,input().split())) for _ in range(n)]
print(main(n,xy))
```

### cluster 5: 1% of solutions | same approach? [ ]

`b:max b:min b:zip c:comprehension c:maxmin c:slice c:slice_step`

```python
# s291484590
def main():
    n, *xy = map(int, open(0).read().split())
    f = [(i - j, i + j) for i, j in zip(xy[::2], xy[1::2])]
 
    a = max(x[0] for x in f)
    b = min(x[0] for x in f)
 
    c = max(x[1] for x in f)
    d = min(x[1] for x in f)
 
    ans = max(a - b, c - d)
    print(ans)
 
 
if __name__ == '__main__':
    main()
```

```python
# s293783219
def main():
    n, *xy = map(int, open(0).read().split())
    f = [(i - j, i + j) for i, j in zip(xy[::2], xy[1::2])]

    a = max(x[0] for x in f)
    b = min(x[0] for x in f)

    c = max(x[1] for x in f)
    d = min(x[1] for x in f)

    ans = max(a - b, c - d)
    print(ans)


if __name__ == '__main__':
    main()
```

### cluster 6: 3% of solutions | same approach? [ ]

`b:abs b:max b:sorted c:for c:lambda c:maxmin c:sort`

```python
# s348922661
n = int(input())

l1 = []
l2 = []

for i in range(n):
    x1,y1 = map(int,input().split())
    l1.append(x1-y1)
    l2.append(x1+y1)

l1 = sorted(l1)
l2 = sorted(l2)
a = l1[-1]
b = l1[0]
c = l2[-1]
d = l2[0]
ans = max(a-b, c-d)
print(ans)
```

```python
# s368012977
#Python Template

from sys import stdin, stdout

def d(a, b):
	return abs(a[0]-b[0]) + abs(a[1]-b[1])

def v1(l):
	return l[0] + l[1]

def v2(l):
	return l[0] - l[1]

def main():
	n = int(stdin.readline())
	pts = []
	for _ in range(n):
		x, y = [int(i) for i in stdin.readline().split()]
		pts.append([x,y])
	s1 = sorted(pts, key=v1)
	s2 = sorted(pts, key=v2)
	#print(s1)
	#print(s2)

	d1 = d(s1[0], s1[-1])
	d2 = d(s2[0], s2[-1])
	dist = max(d1, d2)
	print(dist)


	

main()
```

### cluster 7: 2% of solutions | same approach? [ ]

`b:abs b:max c:comprehension c:for c:maxmin`

```python
# s314631926
N = int(input())
table = [[int(i) for i in input().split()] for N in range(N)]

a = -1
b = 10**10
c = -10**10
d = 10**10
for i in range(N):
    p = table[i][0]
    q = table[i][1]
    if a < p+q:
        a = p+q
    if b > p+q:
        b = p+q
    if c < p-q:
        c = p-q
    if d > p-q:
        d = p-q

print(max(a-b,c-d))
```

```python
# s286372617
n=int(input())
a=[[0 for j in range(2)] for i in range(n)]

hu=[-1,-10**9]
hs=[-1,2*(10**9)]
mu=[-1,0]
ms=[-1,10**9]

for i in range(n):
    x,y=map(int,input().split())
    a[i][0]=x
    a[i][1]=y
    z1=y-x
    z2=x+y
    if z1>hu[1]:
        hu[0]=i
        hu[1]=z1
    if z1<ms[1]:
        ms[0]=i
        ms[1]=z1
    if z2<hs[1]:
        hs[0]=i
        hs[1]=z2
    if z2>mu[1]:
        mu[0]=i
        mu[1]=z2

m=abs(a[mu[0]][0]-a[hs[0]][0]) + abs(a[mu[0]][1]-a[hs[0]][1])
h=abs(a[hu[0]][0]-a[ms[0]][0]) + abs(a[hu[0]][1]-a[ms[0]][1])

print(max(m, h))
```

### cluster 8: 1% of solutions | same approach? [ ]

`b:abs c:for`

```python
# s772384805
n = int(input())
l = float("inf")
r = -float("inf")
b = float("inf")
a = -float("inf")
lis = []
for i in range(n):
  j,k=map(int, input().split())
  if j>r:
    r=j
  if j<l:
    l=j
  if k>a:
    a=k
  if k<b:
    b=k
  lis.append([j, k])
  
lb = -1
lbd = float("inf")

rb = -1
rbd = float("inf")

for i in range(n):
  j, k = lis[i]
  if abs(j-l)+abs(k-b)<lbd:
    lbd =  abs(j-l)+abs(k-b)
    lb=i
  if abs(r-j)+abs(k-b)<rbd:
    rbd =  abs(r-j)+abs(k-b)
    rb=i
  
ans = 0
for i in range(n):
  a, b = lis[lb]
  j, k = lis[i]
  if abs(a-j)+abs(b-k)>ans:
    ans=abs(a-j)+abs(b-k)

for i in range(n):
  a, b = lis[rb]
  j, k = lis[i]
  if abs(a-j)+abs(b-k)>ans:
    ans=abs(a-j)+abs(b-k)
print(ans)
```

```python
# s612295320
N = int(input())
x = [] * N
y = [] * N
for i in range(N):
    a, b = list(map(int, input().split()))
    x.append(a)
    y.append(b)
d = 0
ma = x[0] + y[0]
ima = 0
mi = x[0] + y[0]
imi = 0
for i in range(N):
    if x[i] + y[i] < mi:
        mi = x[i] + y[i]
        imi = i
    if x[i] + y[i] > ma:
        ma = x[i] + y[i]
        ima = i
d1 = abs(x[ima] - x[imi]) + abs(y[ima] - y[imi])
ma = - x[0] + y[0]
ima2 = 0
mi = - x[0] + y[0]
imi2 = 0
for i in range(N):
    if -x[i] + y[i] < mi:
        mi = -x[i] + y[i]
        imi2 = i
    if -x[i] + y[i] > ma:
        ma = -x[i] + y[i]
        ima2 = i
d2 = abs(x[ima2] - x[imi2]) + abs(y[ima2] - y[imi2])
if d1 > d2:
    print(d1)
else:
    print(d2)
```

### cluster 9: 1% of solutions | same approach? [ ]

`b:max b:min c:maxmin c:while`

```python
# s055680604
def main():
    N = int(input())
    x, y = map(int, input().split())
    a1 = x + y
    a2 = x + y
    b1 = y - x
    b2 = y - x
    N -= 1
    while N != 0:
        x, y = map(int, input().split())
        a1 = max(a1, x + y)
        a2 = min(a2, x + y)
        b1 = max(b1, y - x)
        b2 = min(b2, y - x)
        N = N - 1
    print(max(a1 - a2, b1 - b2))

main()
```

```python
# s983683647
n = int(input())
zm = -2e10
zn = 30000000000
wm = -2e10
wn = 30000000000
while(n):
  x,y = map(int,input().split())
  zm = max(zm,x+y)
  zn = min(zn,x+y)
  wm = max(wm,x-y)
  wn = min(wn,x-y)
  n-=1
  
print(max(zm-zn,wm-wn))
```

### cluster 10: 2% of solutions | same approach? [ ]

`b:max b:sorted c:comprehension c:for c:maxmin c:sort`

```python
# s142305191
n = int(input())
arr = []
for i in range(n):
    x,y = list(map(int,input().split()))
    arr.append((x,y))
arr = sorted(arr)
ans = 0
pre = 1e10
for i in range(n):
    ans = max(ans, arr[i][0] + arr[i][1] - pre)
    pre = min(pre, arr[i][0] + arr[i][1])
pre = 1e10
for i in range(n):
    ans = max(ans, arr[i][0] - arr[i][1] - pre)
    pre = min(pre, arr[i][0] - arr[i][1])
print(ans)
```

```python
# s080683619
# -*- coding: utf-8 -*-
def solve():
    N = int(input())
    Z = list(tuple(map(int,input().split())) for _ in range(N))
    L = []

    L1 = sorted(z[0]+z[1] for z in Z)
    L.append(L1[-1]-L1[0])

    L1 = sorted(z[0]-z[1] for z in Z)
    L.append(L1[-1]-L1[0])

    L1 = sorted(-z[0]+z[1] for z in Z)
    L.append(L1[-1]-L1[0])

    L1 = sorted(-z[0]-z[1] for z in Z)
    L.append(L1[-1]-L1[0])
    return str(max(L))

if __name__ == '__main__':
    print(solve())
```

### cluster 11: 0% of solutions | same approach? [ ]

`a:__init__ a:add a:bit_length a:extend a:setdefault b:chr b:max b:min b:ord b:pow b:set b:sorted b:super c:class c:for c:maxmin c:nested_loop c:set c:sort c:ternary c:while f:copy.deepcopy f:functools.reduce f:math.gcd m:bisect m:collections m:copy m:functools m:heapq m:itertools m:math`

```python
# s053011397
import sys
from sys import exit
from collections import deque
from copy import deepcopy
from bisect import bisect_left, bisect_right, insort_left, insort_right
from heapq import heapify, heappop, heappush
from itertools import product, permutations, combinations, combinations_with_replacement
from functools import reduce
from math import gcd, sin, cos, tan, asin, acos, atan, degrees, radians

sys.setrecursionlimit(10**6)
INF = 10**20
eps = 1.0e-20
MOD = 10**9+7

def lcm(x,y):
    return x*y//gcd(x,y)
def lgcd(l):
    return reduce(gcd,l)
def llcm(l):
    return reduce(lcm,l)
def powmod(n,i,mod):
    return pow(n,mod-1+i,mod) if i<0 else pow(n,i,mod)
def div2(x):
    return x.bit_length()
def div10(x):
    return len(str(x))-(x==0)
def intput():
    return int(input())
def mint():
    return map(int,input().split())
def lint():
    return list(map(int,input().split()))
def ilint():
    return int(input()), list(map(int,input().split()))
def judge(x, l=['Yes', 'No']):
    print(l[0] if x else l[1])
def lprint(l, sep='\n'):
    for x in l:
        print(x, end=sep)
def ston(c, c0='a'):
    return ord(c)-ord(c0)
def ntos(x, c0='a'):
    return chr(x+ord(c0))
class counter(dict):
    def __init__(self, *args):
        super().__init__(args)
    def add(self,x,d=1):
        self.setdefault(x,0)
        self[x] += d
    def list(self):
        l = []
        for k in self:
            l.extend([k]*self[k])
        return l
class comb():
    def __init__(self, n, mod=None):
        self.l = [1]
        self.n = n
        self.mod = mod
    def get(self,k):
        l,n,mod = self.l, self.n, self.mod
        k = n-k if k>n//2 else k
        while len(l)<=k:
            i = len(l)
            l.append(l[i-1]*(n+1-i)//i if mod==None else (l[i-1]*(n+1-i)*powmod(i,-1,mod))%mod)
        return l[k]
def pf(x,mode='counter'):
    C = counter()
    p = 2
    while x>1:
        k = 0
        while x%p==0:
            x //= p
            k += 1
        if k>0:
            C.add(p,k)
        p = p+2-(p==2) if p*p<x else x
    if mode=='counter':
        return C
    S = set([1])
    for k in C:
        T = deepcopy(S)
        for x in T:
            for i in range(1,C[k]+1):
                S.add(x*(k**i))
    if mode=='set':
        return S
    if mode=='list':
        return sorted(list(S))

N=intput()
xy=[]
wa=[]
sa=[]
for i in range(N):
    x,y=mint()
    wa.append(x+y)
    sa.append(x-y)
print(max(max(wa)-min(wa), max(sa)-min(sa)))
```

### cluster 12: 0% of solutions | same approach? [ ]

`a:__next__ b:max b:min c:for c:generator c:lambda c:maxmin f:clipboard.get m:clipboard`

```python
# s829423304
import sys

input_methods=['clipboard','file','key']
using_method=0
input_method=input_methods[using_method]

tin=lambda : map(int, input().split())
lin=lambda : list(tin())
mod=1000000007

#+++++

def main():
	n = int(input())
	#b , c = tin()
	#s = input()	
	pp_min=mod*mod
	pp_max=0
	pm_max=-mod*mod
	mp_max=-mod*mod
	for _ in range(n):
		a, b = tin()
		pp_min = min(pp_min, a+b)
		pp_max = max(pp_max, a+b)
		pm_max = max(pm_max, a-b)
		mp_max = max(mp_max, -a + b)
	return max((pp_max - pp_min), (mp_max + pm_max))
	
	
	
#+++++
isTest=False

def pa(v):
	if isTest:
		print(v)
		
def input_clipboard():
	import clipboard
	input_text=clipboard.get()
	input_l=input_text.splitlines()
	for l in input_l:
		yield l

if __name__ == "__main__":
	if sys.platform =='ios':
		if input_method==input_methods[0]:
			ic=input_clipboard()
			input = lambda : ic.__next__()
		elif input_method==input_methods[1]:
			sys.stdin=open('inputFile.txt')
		else:
			pass
		isTest=True
	else:
		pass
		#input = sys.stdin.readline
			
	ret = main()
	if ret is not None:
		print(ret)
```

### cluster 13: 0% of solutions | same approach? [ ]

`a:add a:sort b:max b:set c:for c:maxmin c:set c:sort`

```python
# s638982852
n=int(input())
arr=[]
arr2=[]
s=set()
for _ in range(n):
	x,y=map(int,input().split())
	if((x,y) not in s):
		arr.append(x+y)
		arr2.append(x-y)
		s.add((x,y))
arr.sort()
arr2.sort()
if(len(arr)==1):
	print(0)
else:
	ans=arr[-1]-arr[0]
	ans=max(ans,arr2[-1]-arr2[0])
	print(ans)
```

### cluster 14: 1% of solutions | same approach? [ ]

`a:add b:max b:min b:set b:sorted c:dict c:for c:maxmin c:set c:sort`

```python
# s304929917
mod = 1000000007
eps = 10**-9


def main():
    import sys
    input = sys.stdin.buffer.readline

    N = int(input())
    X = set()
    Y = {}
    for _ in range(N):
        x, y = map(int, input().split())
        X.add(x)
        if x not in Y:
            Y[x] = {y}
        else:
            Y[x].add(y)
    X = sorted(list(X))
    NX = len(X)
    for x in X:
        Y[x] = sorted(list(Y[x]))

    ymin = Y[X[0]][0]
    ymax = Y[X[0]][-1]
    ans = 0
    for i in range(1, NX):
        x = X[i]
        dx = X[i] - X[i-1]
        ymin_new = Y[x][0]
        ymax_new = Y[x][-1]
        ans = max(ans, ymax - ymin_new + dx, ymax_new - ymin + dx)
        ymax = max(ymax + dx, ymax_new)
        ymin = min(ymin - dx, ymin_new)
    print(ans)


if __name__ == '__main__':
    main()
```

```python
# s024852051
#!/usr/bin/python3
# -*- coding: utf-8 -*-
n = int(input())
point_set = set()
point_dict1 = {}
point_dict2 = {}
for i in range(n):
    x, y = map(int, input().split())
    point_set.add((x, y))
    point_dict1[x + y] = (x, y)
    point_dict2[y - x] = (x, y)
if len(point_set) == 1:
    print(0)
else:
    min_point1 = min(point_dict1)
    max_point1 = max(point_dict1)
    min_point2 = min(point_dict2)
    max_point2 = max(point_dict2)
    print(max(max_point1 - min_point1, max_point2 - min_point2))
```

### cluster 15: 0% of solutions | same approach? [ ]

`a:assertEqual a:assertIO b:max b:min c:class c:for c:maxmin c:slice f:io.StringIO f:sys.stdout.read f:sys.stdout.seek m:io m:unittest`

```python
# s315395739
import sys
from io import StringIO
import unittest

def resolve():
    N, = map(int, input().split())

    kmin=100000000000
    kmax = 0
    lmin = 100000000000
    lmax = 0
    for i in range(N):
        x,y = map(int, input().split())
        k = y-x
        l = y+x
        kmin = min(kmin,k)
        lmin = min(lmin, l)
        kmax = max(kmax, k)
        lmax = max(lmax, l)


    print(max(kmax-kmin,lmax-lmin))
class TestClass(unittest.TestCase):
    def assertIO(self, input, output):
        stdout, stdin = sys.stdout, sys.stdin
        sys.stdout, sys.stdin = StringIO(), StringIO(input)
        resolve()
        sys.stdout.seek(0)
        out = sys.stdout.read()[:-1]
        sys.stdout, sys.stdin = stdout, stdin
        self.assertEqual(out, output)

    def test_入力例_1(self):
        input = """3
1 1
2 4
3 2"""
        output = """4"""
        self.assertIO(input, output)

    def test_入力例_2(self):
        input = """2
1 1
1 1"""
        output = """0"""
        self.assertIO(input, output)


if __name__ == "__main__":
    resolve()
```

### cluster 16: 0% of solutions | same approach? [ ]

`a:bit_length a:calc a:query a:sort a:update b:max c:bitwise c:class c:dict c:for c:maxmin c:sort c:while`

```python
# s307614987
"""

xを小さい順に見ていく
あるY以下で-x-yが最大のものと, -x+yが最大の物を保持
Yを座圧しておく
→セグ木

"""

#0-indexed , 半開区間[a,b)
#calc変更で演算変更
class SegTree:

    def __init__(self,N,first):
        self.NO = 2**(N-1).bit_length()
        self.First = first
        self.data = [first] * (2*self.NO)

    def calc(self,l,r):
        return max(l,r)

    def update(self,ind,x):
        ind += self.NO - 1
        self.data[ind] = max( x , self.data[ind] )
        while ind >= 0:
            ind = (ind - 1)//2
            self.data[ind] = self.calc(self.data[2*ind+1],self.data[2*ind+2])

    def query(self,l,r):
        L = l + self.NO
        R = r + self.NO
        s = self.First
        while L < R:
            if R & 1:
                R -= 1
                s = self.calc(s , self.data[R-1])
            if L & 1:
                s = self.calc(s , self.data[L-1])
                L += 1
            L >>= 1
            R >>= 1
        return s

from sys import stdin
N = int(stdin.readline())

xy = []
dic = {}
lis = []
for i in range(N):

    x,y = map(int,stdin.readline().split())
    xy.append((x,y))

    if y not in dic:
        dic[y] = 0
        lis.append(y)

xy.sort()
lis.sort()
for i in range(len(lis)):
    dic[lis[i]] = i

LT = SegTree(len(lis),float("-inf"))
RT = SegTree(len(lis),float("-inf"))
ans = 0

for X,Y in xy:

    ans = max(ans , X+Y+LT.query(0,dic[Y]+1))
    ans = max(ans , X-Y+RT.query(dic[Y],len(lis)))

    LT.update(dic[Y] , -X-Y )
    RT.update(dic[Y] , -X+Y )

print (ans)
```

### cluster 17: 0% of solutions | same approach? [ ]

`a:bit_length a:query a:segfunc a:sort a:update b:enumerate b:max b:set c:bitwise c:class c:comprehension c:dict c:for c:maxmin c:set c:sort c:while`

```python
# s069124411
class SegmentTree:
    def __init__(self, init_val, segfunc, ide_ele):
        n = len(init_val)
        self.segfunc = segfunc
        self.ide_ele = ide_ele
        self.num = 1 << (n - 1).bit_length()
        self.tree = [ide_ele] * 2 * self.num
        self.range = [(-1,n)] * 2 * self.num
        # 配列の値を葉にセット
        for i in range(n):
            self.tree[self.num + i] = init_val[i]
            self.range[self.num + i] = (i,i)
        # 構築していく
        for i in range(self.num - 1, 0, -1):
            self.tree[i] = self.segfunc(self.tree[2 * i], self.tree[2 * i + 1])
            self.range[i] = (self.range[2 * i][0],self.range[2 * i + 1][1])

    def update(self, k, x):
        k += self.num
        self.tree[k] += x
        while k > 1:
            self.tree[k >> 1] = self.segfunc(self.tree[k], self.tree[k ^ 1])
            k >>= 1

    def query(self, l, r):
        res = self.ide_ele

        l += self.num
        r += self.num
        while l < r:
            if l & 1:
                res = self.segfunc(res, self.tree[l])
                l += 1
            if r & 1:
                res = self.segfunc(res, self.tree[r - 1])
            l >>= 1
            r >>= 1
        return res

import sys

N = int(input())

p = [tuple(map(int,input().split())) for i in range(N)]
p.sort()

y_val = set([p[i][1] for i in range(N)])
y_val = list(y_val)
y_val.sort()
comp = {i:e for e,i in enumerate(y_val)}
n = len(y_val)

seg_low = SegmentTree([-10**18 for i in range(n)],max,-10**18)
seg_high = SegmentTree([-10**18 for i in range(n)],max,-10**18)

xmin = [-10**18 for i in range(n)]

ans = -10**18
for x,y in p:
    idx = comp[y]
    tmp1 = x+y+seg_low.query(0,idx)
    tmp2 = x-y+seg_high.query(idx,n)
    ans = max(ans,tmp1,tmp2)
    if xmin[idx]!=-10**18:
        if xmin[idx]>x:
            seg_low.update(idx,xmin[idx]-x)
            seg_high.update(idx,xmin[idx]-x)
            xmin[idx] = x
    else:
        seg_low.update(idx,-y-x+10**18)
        seg_high.update(idx,y-x+10**18)
        xmin[idx] = x

print(ans)
```

### cluster 18: 0% of solutions | same approach? [ ]

`a:copy a:max a:min a:reshape b:max c:maxmin f:numpy.fromstring m:numpy`

```python
# s539625141
import numpy as np

f = open(0)
N = int(f.readline())
xy = np.fromstring(f.read(), dtype=np.int64, sep=' ').reshape((-1, 2)).T.copy()
x = xy[0]
y = xy[1]
c1 = x + y
c2 = x - y
ans = max(c1.max() - c1.min(), c2.max() - c2.min())
print(ans)
```

### cluster 19: 1% of solutions | same approach? [ ]

`a:count a:encode a:fileno a:getvalue a:seek a:tell a:truncate b:abs b:max b:min c:class c:for c:lambda c:maxmin c:ternary c:while f:io.BytesIO f:os.fstat f:os.read f:os.write m:io m:os`

```python
# s507066297
import os
from io import BytesIO, IOBase
import sys
def main():
    n = int(input())
    a = []
    for i in range(n):
        a.append(list(map(int, input().split())))
    b=max(a,key=lambda x:x[0]+x[1])
    c=min(a,key=lambda x:x[0]+x[1])
    ma=abs(b[0]+b[1]-(c[0]+c[1]))
    b=max(a,key=lambda x:x[0]-x[1])
    c=max(a,key=lambda x:x[1]-x[0])
    ma=max(ma,abs(b[0]+c[1]-(c[0]+b[1])))
    print(ma)
# region fastio
BUFSIZE = 8192

class FastIO(IOBase):
    newlines = 0

    def __init__(self, file):
        self._fd = file.fileno()
        self.buffer = BytesIO()
        self.writable = "x" in file.mode or "r" not in file.mode
        self.write = self.buffer.write if self.writable else None

    def read(self):
        while True:
            b = os.read(self._fd, max(os.fstat(self._fd).st_size, BUFSIZE))
            if not b:
                break
            ptr = self.buffer.tell()
            self.buffer.seek(0, 2), self.buffer.write(b), self.buffer.seek(ptr)
        self.newlines = 0
        return self.buffer.read()

    def readline(self):
        while self.newlines == 0:
            b = os.read(self._fd, max(os.fstat(self._fd).st_size, BUFSIZE))
            self.newlines = b.count(b"\n") + (not b)
            ptr = self.buffer.tell()
            self.buffer.seek(0, 2), self.buffer.write(b), self.buffer.seek(ptr)
        self.newlines -= 1
        return self.buffer.readline()

    def flush(self):
        if self.writable:
            os.write(self._fd, self.buffer.getvalue())
            self.buffer.truncate(0), self.buffer.seek(0)


class IOWrapper(IOBase):
    def __init__(self, file):
        self.buffer = FastIO(file)
        self.flush = self.buffer.flush
        self.writable = self.buffer.writable
        self.write = lambda s: self.buffer.write(s.encode("ascii"))
        self.read = lambda: self.buffer.read().decode("ascii")
        self.readline = lambda: self.buffer.readline().decode("ascii")


sys.stdin, sys.stdout = IOWrapper(sys.stdin), IOWrapper(sys.stdout)
input = lambda: sys.stdin.readline().rstrip("\r\n")

if __name__ == "__main__":
    main()
```

```python
# s570342226
import os
import heapq
import sys,threading
import math as mt
import operator
from copy import copy
from collections import defaultdict,deque
from io import BytesIO, IOBase

sys.setrecursionlimit(2*10 ** 5)
#threading.stack_size(2**27)


def gcd(a, b):
    if b == 0:
        return a
    else:
        return gcd(b, a % b)


def pw(a,b,md):
    result=1
    while(b>0):
        if(b%2==1):
            result*=a
            result%=md
        a*=a
        a%=md
        b//=2
    return result%md


def inpt():
    return [int(k) for k in input().split()]


n=int(input())
ar=[]
br=[]
for _ in range(n):
    a,b=inpt()
    ar.append((a+b))
    br.append((a-b))

print(max(max(ar)-min(ar), max(br)-min(br)))


BUFSIZE = 8192

class FastIO(IOBase):
    newlines = 0

    def __init__(self, file):
        self._fd = file.fileno()
        self.buffer = BytesIO()
        self.writable = "x" in file.mode or "r" not in file.mode
        self.write = self.buffer.write if self.writable else None

    def read(self):
        while True:
            b = os.read(self._fd, max(os.fstat(self._fd).st_size, BUFSIZE))
            if not b:
                break
            ptr = self.buffer.tell()
            self.buffer.seek(0, 2), self.buffer.write(b), self.buffer.seek(ptr)
        self.newlines = 0
        return self.buffer.read()

    def readline(self):
        while self.newlines == 0:
            b = os.read(self._fd, max(os.fstat(self._fd).st_size, BUFSIZE))
            self.newlines = b.count(b"\n") + (not b)
            ptr = self.buffer.tell()
            self.buffer.seek(0, 2), self.buffer.write(b), self.buffer.seek(ptr)
        self.newlines -= 1
        return self.buffer.readline()

    def flush(self):
        if self.writable:
            os.write(self._fd, self.buffer.getvalue())
            self.buffer.truncate(0), self.buffer.seek(0)


class IOWrapper(IOBase):
    def __init__(self, file):
        self.buffer = FastIO(file)
        self.flush = self.buffer.flush
        self.writable = self.buffer.writable
        self.write = lambda s: self.buffer.write(s.encode("ascii"))
        self.read = lambda: self.buffer.read().decode("ascii")
        self.readline = lambda: self.buffer.readline().decode("ascii")


sys.stdin, sys.stdout = IOWrapper(sys.stdin), IOWrapper(sys.stdout)
input = lambda: sys.stdin.readline().rstrip("\r\n")
```

### cluster 20: 0% of solutions | same approach? [ ]

`a:count a:encode a:fileno a:getvalue a:seek a:tell a:truncate b:bin b:max b:sorted c:class c:for c:lambda c:maxmin c:nested_loop c:slice c:sort c:ternary c:while f:io.BytesIO f:math.gcd f:os.fstat f:os.read f:os.write m:io m:math m:os`

```python
# s467001571
# ------------------- fast io --------------------
import os
import sys
from io import BytesIO, IOBase

BUFSIZE = 8192


class FastIO(IOBase):
    newlines = 0

    def __init__(self, file):
        self._fd = file.fileno()
        self.buffer = BytesIO()
        self.writable = "x" in file.mode or "r" not in file.mode
        self.write = self.buffer.write if self.writable else None

    def read(self):
        while True:
            b = os.read(self._fd, max(os.fstat(self._fd).st_size, BUFSIZE))
            if not b:
                break
            ptr = self.buffer.tell()
            self.buffer.seek(0, 2), self.buffer.write(b), self.buffer.seek(ptr)
        self.newlines = 0
        return self.buffer.read()

    def readline(self):
        while self.newlines == 0:
            b = os.read(self._fd, max(os.fstat(self._fd).st_size, BUFSIZE))
            self.newlines = b.count(b"\n") + (not b)
            ptr = self.buffer.tell()
            self.buffer.seek(0, 2), self.buffer.write(b), self.buffer.seek(ptr)
        self.newlines -= 1
        return self.buffer.readline()

    def flush(self):
        if self.writable:
            os.write(self._fd, self.buffer.getvalue())
            self.buffer.truncate(0), self.buffer.seek(0)


class IOWrapper(IOBase):
    def __init__(self, file):
        self.buffer = FastIO(file)
        self.flush = self.buffer.flush
        self.writable = self.buffer.writable
        self.write = lambda s: self.buffer.write(s.encode("ascii"))
        self.read = lambda: self.buffer.read().decode("ascii")
        self.readline = lambda: self.buffer.readline().decode("ascii")


sys.stdin, sys.stdout = IOWrapper(sys.stdin), IOWrapper(sys.stdout)
input = lambda: sys.stdin.readline().rstrip("\r\n")

# ------------------- fast io --------------------
from math import gcd, ceil

def pre(s):
    n = len(s)
    pi = [0] * n
    for i in range(1, n):
        j = pi[i - 1]
        while j and s[i] != s[j]:
            j = pi[j - 1]
        if s[i] == s[j]:
            j += 1
        pi[i] = j
    return pi


def prod(a):
    ans = 1
    for each in a:
        ans = (ans * each)
    return ans

def lcm(a, b): return a * b // gcd(a, b)


def binary(x, length=16):
    y = bin(x)[2:]
    return y if len(y) >= length else "0" * (length - len(y)) + y


for _ in range(int(input()) if not True else 1):
    n = int(input())
    #n, k = map(int, input().split())
    #c, d = map(int, input().split())
    #a = list(map(int, input().split()))
    #b = list(map(int, input().split()))
    #s = input()
    a=[]
    b=[]
    for i in range(n):
        x, y = map(int, input().split())
        a+=[x+y]
        b+=[x-y]
    a=sorted(a)
    b=sorted(b)
    print(max(a[-1]-a[0], b[-1]-b[0]))
```

### cluster 21: 0% of solutions | same approach? [ ]

`a:count b:bin b:max b:min b:pow c:for c:lambda c:maxmin c:try c:while f:math.ceil f:math.gcd f:math.sqrt m:collections m:math m:statistics`

```python
# s401366334
# cook your dish here
import sys,math
try:sys.stdin,sys.stdout=open('input.txt','r'),open('out.txt','w')
except:pass
from sys import stdin,stdout;mod=int(1e9 + 7);from statistics import mode
from collections import *;from math import ceil,floor,inf,factorial,gcd,log2,sqrt,log
ii1=lambda:int(stdin.readline().strip())
is1=lambda:stdin.readline().strip()
iia=lambda:list(map(int,stdin.readline().strip().split()))
isa=lambda:stdin.readline().strip().split()
# print('{:.3f}'.format(1),round(1.123456789,4))
# sys.setrecursionlimit(500000)
def lcm(a,b): return (a*b)//gcd(a,b)
def setbits(n):return bin(n).count('1')
def resetbits(n):return bin(n).count('0')
def modinv(n,p):return pow(n,p-2,p)
def ncr(n,r):
    num,den=1,1;r=min(n,n-r)
    for i in range(r):num*=(n-i);den*=(i+1)
    return num//den
def ncr_p(n, r, p):
    num,den=1,1;r=min(r,n-r)
    for i in range(r):num = (num * (n - i)) % p ;den = (den * (i + 1)) % p
    return (num * modinv(den,p)) % p
def isPrime(num) :
    if num<=1:return False
    if num==2 or n==3:return True
    if (num % 2 == 0 or num % 3 == 0) :return False
    m = int(num**0.5)+1
    for i in range(5,m,6):
        if (num % i == 0 or num % (i + 2) == 0) :return False
    return True
def bin_search(s, low, high, val):
    while low <= high:
        mid = low + (high - low) // 2;
        if s[mid] == val:return mid
        elif s[mid] < val:low = mid + 1
        else:high = mid - 1
    return -1
def sumofdigit(num):
    count=0;
    while num : count+=num % 10;num //= 10;
    return count;
def inputmatrix():
    r,c=iia();mat=[0]*r;
    for i in range(r):mat[i]=iia();
    return r,c,mat;
def prefix_sum(n,s):
    for i in range(1,n):s[i]+=s[i-1]
    return s;
def binomial(n, k):
    if 0 <= k <= n:
        ntok = 1;ktok = 1
        for t in range(1, min(k, n - k) + 1):ntok *= n;ktok *= t;n -= 1
        return ntok // ktok
    else:return 0
def divisors(n):
    res = [];
    for i in range(1,ceil(sqrt(n))+1):
        if n%i == 0:
            if i==n//i:res.append(i)
            else:res.append(i);res.append(n//i)
    return res;
#code here
n = int(input())
points=[]
D,d,S,s=-inf,inf,-inf,inf
for i in range(n):
    a,b=iia()
    D=max(D,a-b);d=min(d,a-b);S=max(S,a+b);s=min(s,a+b)
print(max(D-d,S-s))
```

### cluster 22: 0% of solutions | same approach? [ ]

`a:find a:format a:join a:members a:roots a:sort b:enumerate b:max b:min c:bitwise c:class c:comprehension c:dict c:for c:lambda c:maxmin c:nested_loop c:sort c:while m:bisect m:collections m:fractions m:heapq m:itertools m:math m:pprint`

```python
# s004403043
# input()
# int(input())
# map(int, input().split())
# list(map(int, input().split()))
# list(map(int, list(input()))) # スペースがない数字リストを読み込み
import math
import fractions
import sys
import bisect
import heapq  # 優先度付きキュー(最小値取り出し)
import collections
from collections import Counter
from collections import deque
import pprint
import itertools

sr = lambda: input()
ir = lambda: int(sr())
lr = lambda: list(map(int, sr().split()))

"""nを素因数分解"""
"""2以上の整数n => [[素因数, 指数], ...]の2次元リスト"""


def factorization(n):
    arr = []
    temp = n
    if n == 1:
        return arr

    for i in range(2, int(-(-n ** 0.5 // 1)) + 1):
        if temp % i == 0:
            cnt = 0
            while temp % i == 0:
                cnt += 1
                temp //= i
            arr.append([i, cnt])

    if temp != 1:
        arr.append([temp, 1])

    if arr == []:
        arr.append([n, 1])

    return arr


# a^n
def power(a, n, mod):
    x = 1
    while n:
        if n & 1:
            x *= a % mod
        n >>= 1
        a *= a % mod
    return x % mod


# n*(n-1)*...*(l+1)*l
def kaijo(n, l, mod):
    if n == 0:
        return 1
    a = n
    tmp = n - 1
    while (tmp >= l):
        a = a * tmp % mod
        tmp -= 1
    return a

# Union Find
class UnionFind():
    def __init__(self, n):
        self.n = n
        self.parents = [-1] * n

    def find(self, x):
        if self.parents[x] < 0:
            return x
        else:
            self.parents[x] = self.find(self.parents[x])
            return self.parents[x]

    def union(self, x, y):
        x = self.find(x)
        y = self.find(y)

        if x == y:
            return

        if self.parents[x] > self.parents[y]:
            x, y = y, x

        self.parents[x] += self.parents[y]
        self.parents[y] = x

    def size(self, x):
        return -self.parents[self.find(x)]

    def same(self, x, y):
        return self.find(x) == self.find(y)

    def members(self, x):
        root = self.find(x)
        return [i for i in range(self.n) if self.find(i) == root]

    def roots(self):
        return [i for i, x in enumerate(self.parents) if x < 0]

    def group_count(self):
        return len(self.roots())

    def all_group_members(self):
        return {r: self.members(r) for r in self.roots()}

    def __str__(self):
        return '\n'.join('{}: {}'.format(r, self.members(r)) for r in self.roots())

# 約数生成
def make_divisors(n):
    divisors = []
    for i in range(1, int(n**0.5)+1):
        if n % i == 0:
            divisors.append(i)
            if i != n // i:
                divisors.append(n//i)

    divisors.sort()
    return divisors

inf = 10 ** 18
mod = 10 ** 9 + 7

n = ir()
f0 = []
f1 = []
for i in range(n):
    x,y = lr()
    f0.append(x-y)
    f1.append(x+y)
print(max(max(f0)-min(f0), max(f1)-min(f1)))
```

### cluster 23: 0% of solutions | same approach? [ ]

`a:format b:max c:comprehension c:for c:maxmin`

```python
# s246572133
# coding:UTF-8
import sys


def resultSur97(x):
    return x % (1000000000 + 7)


if __name__ == '__main__':
    # ------ 入力 ------#
    # 1行入力
    n = int(input())    # 数字
    # a = input()     # 文字列
    # aList = list(map(int, input().split()))     # スペース区切り連続数字
    # aList = input().split()     # スペース区切り連続文字列
    # aList = [int(c) for c in input()]   # 数字→単数字リスト変換

    # 定数行入力
    x = n
    # aList = [int(input()) for _ in range(x)] # 数字
    # aList = [input() for _ in range(x)] # 文字
    aList = [list(map(int, input().split())) for _ in range(x)]     # スペース区切り連続数字(行列)
    # aList = [input().split() for _ in range(x)]     # スペース区切り連続文字
    # aList = [[int(c) for c in input()] for _ in range(x)]   # 数字→単数字リスト変換(行列)

    # スペース区切り連続 数字、文字列複合
    # aList = []
    # for _ in range(x):
    #     aa, bb = input().split()
    #     a.append((int(aa), bb))

    # ------ 処理 ------#
    zmin = aList[0][0] + aList[0][1]
    zmax = aList[0][0] + aList[0][1]
    wmin = aList[0][0] - aList[0][1]
    wmax = aList[0][0] - aList[0][1]

    for i in range(len(aList)):
        x = aList[i][0]
        y = aList[i][1]

        z = x + y
        w = x - y

        if z < zmin:
            zmin = z
        if z > zmax:
            zmax = z
        if w < wmin:
            wmin = w
        if w > wmax:
            wmax = w

    disMax = max(zmax-zmin, wmax-wmin)
    # ------ 出力 ------#
    print("{}".format(disMax))
    # if flg == 0:
    #     print("YES")
    # else:
    #     print("NO")
```

### cluster 24: 0% of solutions | same approach? [ ]

`a:get a:sort b:max b:min c:comprehension c:dict c:for c:maxmin c:sort`

```python
# s109947960
N = int(input())
p = [[None] for i in range(N)]

for i in range(N):
    p[i] = list(map(int, input().split()))

p.sort()
#print(p)

INFINITE = 5 * 10**9
maxUp = {}
minDown = {}

for i in range(1, N):
    maxUp[i] = max(maxUp.get(i-1, -INFINITE), p[i-1][1] - p[i-1][0])
for i in range(1, N):
    minDown[i] = min(minDown.get(i-1, INFINITE), p[i-1][0] + p[i-1][1])

#print(maxUp)
#print(minDown)

ans = -INFINITE
for i in range(1, N):
    ans = max(ans, 
        p[i][0] - p[i][1] + maxUp.get(i, -INFINITE)
    )
    ans = max(ans, 
        p[i][0] + p[i][1] - minDown.get(i, INFINITE)
    )
print(ans)
```

### cluster 25: 1% of solutions | same approach? [ ]

`a:index b:abs b:max b:min c:for c:maxmin`

```python
# s025052083
N = int(input())
P = []
M = []
A = []

def dist(p1, p2):
  return abs(p1[0]-p2[0]) + abs(p1[1]-p2[1])

for i in range(N):
  x, y = map(int, input().split())
  P.append(x+y)
  M.append(x-y)
  A.append((x, y))

ans1 = dist(A[P.index(max(P))], A[P.index(min(P))])
ans2 = dist(A[M.index(max(M))], A[M.index(min(M))])

print(max(ans1, ans2))
```

```python
# s978429929
import math
n = int(input())

def get_ans2(tpl1, tpl2):
    ans2 = abs(tpl1[0]-tpl2[0])+abs(tpl1[1]-tpl2[1])
    return ans2

lst=[]
mx_dis1, mn_dis1 = 0, 10**9
mx_y = 0
mn_y = 10**9
mx_y_idx = -1
mn_y_idx = -1
mx_x = 0
mn_x = 10**9
mx_x_idx = -1
mn_x_idx = -1
for i in range(n):
    x, y = map(int, input().split())
    lst.append((x,y))
    dis1 = x + y
    dis2 = abs(x-y)
    mx_dis1 = max(dis1, mx_dis1)
    mn_dis1 = min(dis1, mn_dis1)
    if x>=y:
        if dis2 > mx_x:
            mx_x = dis2
            mx_x_idx = i
        if dis2 < mn_x:
            mn_x = dis2
            mn_x_idx=i
    else:
        if dis2 > mx_y:
            mx_y = dis2
            mx_y_idx = i
        if dis2 < mn_y:
            mn_y = dis2
            mn_y_idx = i
    

ans1 = mx_dis1-mn_dis1

if mx_x_idx<0:
    ans2 = get_ans2(lst[mx_y_idx], lst[mn_y_idx])
elif mn_y_idx<0:
    ans2 = get_ans2(lst[mx_x_idx], lst[mn_x_idx])
else:
    ans2 = get_ans2(lst[mx_x_idx], lst[mx_y_idx])

print(max(ans2, ans1))
```

### cluster 26: 0% of solutions | same approach? [ ]

`a:items a:keys a:values b:abs b:enumerate b:max c:comprehension c:dict c:for c:maxmin c:nested_loop c:slice`

```python
# s409318589
"""AtCoder Beginner Contest 178.

E
"""

import sys


def input() -> str:  # noqa: A001
    """Input."""
    return sys.stdin.readline()[:-1]


def calc(p1: list, p2: list) -> int:
    """Calc Manhattan Distance."""
    return abs(p2[1] - p1[1]) + abs(p2[0] - p1[0])


def main():
    """Run."""
    n = int(input())

    patterns = {
        'lt': (1, 1),
        'rt': (-1, 1),
        'lb': (-1, -1),
        'rb': (1, -1),
    }

    points: dict = {k: None for k in patterns.keys()}

    for _ in range(n):
        p = list(map(int, input().split(' ')))

        for k, (x, y) in patterns.items():
            max_p = points[k]

            if max_p:
                max_p_pos = (max_p[0] * x) + (max_p[1] * y)
                p_pos = (p[0] * x) + (p[1] * y)
                if max_p_pos < p_pos:
                    points[k] = p
            else:
                points[k] = p

    ans = 0
    for i, p1 in enumerate(points.values()):
        for p2 in list(points.values())[i + 1:]:
            ans = max(ans, calc(p1, p2))

    print(ans)


main()
```

### cluster 27: 1% of solutions | same approach? [ ]

`a:join b:max b:min c:comprehension c:for c:maxmin m:bisect m:collections m:heapq m:itertools m:math m:operator`

```python
# s269035264
# -*- coding: utf-8 -*-
import sys
from collections import deque
from collections import defaultdict
import heapq
import collections
import itertools
import bisect
import copy
import math
from itertools import accumulate
sys.setrecursionlimit(10**6)

# lis_of_lis = [[] for _ in range(N)]


def floor(a, b): return -(-a // b)


def zz(): return list(map(int, sys.stdin.readline().split()))


def z(): return int(sys.stdin.readline())


def S(): return sys.stdin.readline()[:-1]


def C(line): return [sys.stdin.readline() for _ in range(line)]


N = z()
X, Y = [], []
dist = [0]*(N)  # 原点からの距離
for i in range(N):
    x, y = zz()
    x, y = x-y, x+y

    X.append(x)
    Y.append(y)

a = max(X) - min(X)
b = max(Y)-min(Y)
print(max(a, b))
```

```python
# s779417639
def main():
    import sys
    input = sys.stdin.readline
    sys.setrecursionlimit(10**7)
    from collections import Counter, deque
    from collections import defaultdict
    from itertools import combinations, permutations, accumulate, groupby, product
    from bisect import bisect_left,bisect_right
    from heapq import heapify, heappop, heappush
    from math import floor, ceil,pi,factorial
    from operator import itemgetter
    def I(): return int(input())
    def MI(): return map(int, input().split())
    def LI(): return list(map(int, input().split()))
    def LI2(): return [int(input()) for i in range(n)]
    def MXI(): return [[LI()]for i in range(n)]
    def SI(): return input().rstrip()
    def printns(x): print('\n'.join(x))
    def printni(x): print('\n'.join(list(map(str,x))))
    inf = 10**17
    mod = 10**9 + 7
#main code here!
    n=I()
    newx=[0 for i in range(n)]
    newy=[0 for i in range(n)]
    for i in range(n):
        x,y=MI()
        newx[i]=x-y
        newy[i]=x+y
    print(max(max(newx)-min(newx),max(newy)-min(newy)))

        
        
        
        
    
if __name__=="__main__":
    main()
```

### cluster 28: 0% of solutions | same approach? [ ]

`a:keys b:max b:min c:comprehension c:dict c:for c:lambda c:maxmin f:collections.Counter m:bisect m:collections m:copy m:heapq m:itertools m:math m:string`

```python
# s771953643
import bisect, collections, copy, heapq, itertools, math, string, sys
input = lambda: sys.stdin.readline().rstrip() 
sys.setrecursionlimit(10**7)
INF = float('inf')
def I(): return int(input())
def F(): return float(input())
def SS(): return input()
def LI(): return [int(x) for x in input().split()]
def LI_(): return [int(x)-1 for x in input().split()]
def LF(): return [float(x) for x in input().split()]
def LSS(): return input().split()

def resolve():
    N = I()
    xy = [LI() for _ in range(N)]

    cnt0 = collections.Counter()
    for x, y in xy:
        cnt0[x+y] += 1
    ans0 = max(cnt0.keys()) - min(cnt0.keys())

    cnt1 = collections.Counter()
    for x, y in xy:
        cnt1[x-y] += 1
    ans1 = max(cnt1.keys()) - min(cnt1.keys())

    print(max(ans0, ans1))

if __name__ == '__main__':
    resolve()
```

### cluster 29: 0% of solutions | same approach? [ ]

`a:randint a:sort b:abs b:max b:sorted c:comprehension c:for c:maxmin c:sort c:while m:bisect m:collections m:copy m:decimal m:functools m:heapq m:itertools m:math m:operator m:random m:string`

```python
# s442829150
def getN():
    return int(input())
def getNM():
    return map(int, input().split())
def getList():
    return list(map(int, input().split()))
def getArray(intn):
    return [int(input()) for i in range(intn)]
def input():
    return sys.stdin.readline().rstrip()
def rand_N(ran1, ran2):
    return random.randint(ran1, ran2)
def rand_List(ran1, ran2, rantime):
    return [random.randint(ran1, ran2) for i in range(rantime)]
def rand_ints_nodup(ran1, ran2, rantime):
  ns = []
  while len(ns) < rantime:
    n = random.randint(ran1, ran2)
    if not n in ns:
      ns.append(n)
  return sorted(ns)

def rand_query(ran1, ran2, rantime):
  r_query = []
  while len(r_query) < rantime:
    n_q = rand_ints_nodup(ran1, ran2, 2)
    if not n_q in r_query:
      r_query.append(n_q)
  return sorted(r_query)

from collections import defaultdict, deque, Counter
from sys import exit
from decimal import *
from heapq import heapify, heappop, heappush
import math
import random
import string
from copy import deepcopy
from itertools import combinations, permutations, product
from operator import mul, itemgetter
from functools import reduce
from bisect import bisect_left, bisect_right

import sys
sys.setrecursionlimit(1000000000)
mod = 10 ** 9 + 7

#############
# Main Code #
#############

N = getN()
que = [getList() for i in range(N)]

# マンハッタン距離
# 分けて考える?
# NlogNまでいけそう

# 愚直?
# ソートして考える?

# リストして各点についてO(1)で答える
# xが小さい順にソート

minus = []
plus = []
for x, y in que:
    minus.append(x - y)
    plus.append(x + y)
minus.sort()
plus.sort()
m = minus[-1] - minus[0]
p = plus[-1] - plus[0]
print(max(abs(m), abs(p)))
```

### cluster 30: 0% of solutions | same approach? [ ]

`a:sort b:abs b:max b:zip c:comprehension c:lambda c:maxmin c:sort m:bisect m:collections m:copy m:decimal m:functools m:heapq m:itertools m:math m:operator m:re m:string`

```python
# s241140800
import sys, re
from collections import deque, defaultdict, Counter
from math import ceil, sqrt, hypot, factorial, pi, sin, cos, tan, asin, acos, atan, radians, degrees, log2, gcd
from itertools import accumulate, permutations, combinations, combinations_with_replacement, product, groupby
from operator import itemgetter, mul
from copy import deepcopy
from string import ascii_lowercase, ascii_uppercase, digits
from bisect import bisect, bisect_left, insort, insort_left
from heapq import heappush, heappop
from functools import reduce, lru_cache
def input(): return sys.stdin.readline().strip()
def INT(): return int(input())
def MAP(): return map(int, input().split())
def LIST(): return list(map(int, input().split()))
def TUPLE(): return tuple(map(int, input().split()))
def ZIP(n): return zip(*(MAP() for _ in range(n)))
sys.setrecursionlimit(10 ** 9)
INF = float('inf')
mod = 10 ** 9 + 7 
#mod = 998244353
from decimal import *
#import numpy as np
#decimal.getcontext().prec = 10

def dist(A, B):
	return abs(A[0]-B[0]) + abs(A[1]-B[1])

N = INT()
xy = [LIST()+[i] for i in range(N)]

xy1 = [[xy[i][0]+xy[i][1], i] for i in range(N)]
xy1.sort(key=lambda x:x[0])
idx_a = xy1[0][1]
idx_b = xy1[-1][1]
a = xy[idx_a]
b = xy[idx_b]

xy2 = [[-xy[i][0]+xy[i][1], i] for i in range(N)]
xy2.sort(key=lambda x:x[0])
idx_c = xy2[0][1]
idx_d = xy2[-1][1]
c = xy[idx_c]
d = xy[idx_d]

print(max(dist(a, b), dist(a, c), dist(a, d), dist(b, c), dist(b, d), dist(c, d)))
```

### cluster 31: 1% of solutions | same approach? [ ]

`a:sort b:abs b:max c:comprehension c:for c:lambda c:maxmin c:nested_loop c:sort`

```python
# s316135730
n = int(input())
xy = [list(map(int, input().split())) for _ in range(n)]

xy.sort(key=lambda x: x[0] + x[1])
mn1, mx1 = xy[0], xy[-1]
xy.sort(key=lambda x: x[0] - x[1])
mn2, mx2 = xy[0], xy[-1]

li = [mn1, mx1, mn2, mx2]
ans = 0
for x1, y1 in li:
    for x2, y2 in li:
        dist = abs(x1 - x2) + abs(y1 - y2)
        ans = max(ans, dist)

print(ans)
```

```python
# s325170196
#from collections import deque
#from math import gcd
#MOD = 10**9 + 7
N = int(input())
#N, K = map(int, input().split())
#A = list(map(int, input().split()))
ans = 0
#print(ans)
r = []
for k in range(N):
  r.append(tuple(map(int, input().split())))
r.sort(key = lambda x:x[0])
#print(r)
nowx = -1
lastx_min = r[0][0]
lastx_max = r[0][0]

miny = r[0][1]
maxy = r[0][1]
k = 0
while k < N:
  if nowx != r[k][0]:
    nowx = r[k][0]
    while r[k][0] == nowx:
      ans = max(ans, abs(miny - r[k][1]) + nowx - lastx_min, abs(maxy-r[k][1])+ nowx -lastx_max)
      if miny - (nowx - lastx_min) > r[k][1]:
        miny = r[k][1]
        lastx_min = nowx
      if maxy + (nowx - lastx_max) < r[k][1]:
        maxy = r[k][1]
        lastx_max = nowx
      k += 1
      if k == N:
        break

print(ans)
```

### cluster 32: 1% of solutions | same approach? [ ]

`a:sort b:abs b:max c:for c:lambda c:maxmin c:sort c:ternary m:collections m:heapq m:itertools m:math`

```python
# s554839640
ma = lambda :map(int,input().split())
lma = lambda :list(map(int,input().split()))
tma = lambda :tuple(map(int,input().split()))
ni = lambda:int(input())
yn = lambda fl:print("Yes") if fl else print("No")
import collections
import math
import itertools
import heapq as hq
import sys
gcd = math.gcd

n = ni()
xpy = []
xmy = []
for i in range(n):
    x,y = ma()
    xpy.append(x+y)
    xmy.append(x-y)
xpy.sort()
xmy.sort()
a1=abs(xpy[0]-xpy[-1])
a2 = abs(xmy[0]-xmy[-1])
print(max(a1,a2))
```

```python
# s816923723
from collections import defaultdict
from collections import deque
from collections import Counter
import math
import itertools

def readInt():
	return int(input())
def readInts():
	return list(map(int, input().split()))
def readChar():
	return input()
def readChars():
	return input().split()

n = readInt()
data = []
for i in range(n):
	x,y = readInts()
	data.append([x+y,x,y,x-y])
ans = 0
data.sort(key=lambda x:x[0])
ans = max(ans,abs(data[-1][1]-data[0][1])+abs(data[-1][2]-data[0][2]))
data.sort(key=lambda x:x[1])
ans = max(ans,abs(data[-1][1]-data[0][1])+abs(data[-1][2]-data[0][2]))
data.sort(key=lambda x:x[2])
ans = max(ans,abs(data[-1][1]-data[0][1])+abs(data[-1][2]-data[0][2]))
data.sort(key=lambda x:x[3])
ans = max(ans,abs(data[-1][1]-data[0][1])+abs(data[-1][2]-data[0][2]))
print(ans)
```

### cluster 33: 0% of solutions | same approach? [ ]

`a:sort b:max c:bitwise c:comprehension c:for c:maxmin c:sort f:time.perf_counter m:bisect m:collections m:decimal m:fractions m:functools m:heapq m:itertools m:math m:operator m:random m:time`

```python
# s091616700
# -*- coding: utf-8 -*-
import bisect
import heapq
import math
import random
from collections import Counter, defaultdict, deque
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal
from fractions import Fraction
from functools import lru_cache, reduce
from itertools import combinations, combinations_with_replacement, product, permutations, accumulate
from operator import add, mul, sub, itemgetter, attrgetter


import sys
# sys.setrecursionlimit(10**6)
# readline = sys.stdin.buffer.readline
readline = sys.stdin.readline

INF = 1 << 60


def read_int():
    return int(readline())


def read_int_n():
    return list(map(int, readline().split()))


def read_float():
    return float(readline())


def read_float_n():
    return list(map(float, readline().split()))


def read_str():
    return readline().strip()


def read_str_n():
    return readline().strip().split()


def ep(*args):
    print(*args, file=sys.stderr)


def mt(f):
    import time

    def wrap(*args, **kwargs):
        s = time.perf_counter()
        ret = f(*args, **kwargs)
        e = time.perf_counter()

        ep(e - s, 'sec')
        return ret

    return wrap


@mt
def slv(N, XY):
    X, Y = [], []
    for x, y in XY:
        X.append(x+y)
        Y.append(x-y)
    X.sort()
    Y.sort()

    return max(X[-1]-X[0], Y[-1]-Y[0])


def main():
    N = read_int()
    XY = [read_int_n() for _ in range(N)]
    print(slv(N, XY))


if __name__ == '__main__':
    main()
```

### cluster 34: 0% of solutions | same approach? [ ]

`a:sort b:max c:for c:lambda c:maxmin c:sort m:bisect m:collections m:heapq m:itertools m:numpy`

```python
# s596299018
import sys
#import time
from collections import deque, Counter, defaultdict
#from fractions import gcd
import bisect
import heapq
#import math
import itertools
import numpy as np
input = sys.stdin.readline
sys.setrecursionlimit(10**8)
inf = 10**18
MOD = 1000000007
ri = lambda : int(input())
rs = lambda : input().strip()
rl = lambda : list(map(int, input().split()))

n = ri()
a = []
b = []
for i in range(n):
    x,y = rl()
    a.append(x+y)
    b.append(x-y)
a.sort()
b.sort()
print(max(a[-1]-a[0], b[-1]-b[0]))
```

### cluster 35: 0% of solutions | same approach? [ ]

`b:abs b:enumerate b:iter b:max b:zip c:comprehension c:for c:maxmin c:nested_loop f:itertools.product m:itertools`

```python
# s073448218
from itertools import product


def dist(p1, p2):
    return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])


N, *xy = map(int, open(0).read().split())
points = [(x, y) for x, y in zip(*[iter(xy)] * 2)]
values = [-float("inf") for _ in range(4)]
outrims = [points[0], points[0], points[0], points[0]]
for x, y in points:
    for i, (opx, opy) in enumerate(product([1, -1], repeat=2)):
        v = opx * x + opy * y
        if v > values[i]:
            values[i] = v
            outrims[i] = (x, y)

ans = 0
for p in points:
    for o in outrims:
        ans = max(ans, dist(p, o))
print(ans)
```

### cluster 36: 0% of solutions | same approach? [ ]

`b:abs b:enumerate b:max c:comprehension c:for c:maxmin f:heapq.heapify f:heapq.heappush m:heapq`

```python
# s576789393
import heapq
N = int(input())
xy_s = [list(map(int,input().split())) for _ in range(N)]
XPYMAX = []
XPYMIN = []
XMYMAX = []
XMYMIN = []
heapq.heapify(XPYMAX)
heapq.heapify(XPYMIN)
heapq.heapify(XMYMAX)
heapq.heapify(XMYMIN)
answer = 0
for i, xy in enumerate(xy_s):
    x = xy[0]
    y = xy[1]
    heapq.heappush(XPYMAX,-(x+y))
    heapq.heappush(XMYMAX,-(x-y))
    heapq.heappush(XPYMIN,(x+y))
    heapq.heappush(XMYMIN,(x-y))

    if i == 0:
        continue

    xpy = x+y
    xmy = x-y
    xpymax = -XPYMAX[0]
    xpymin = XPYMIN[0]
    xmymax = -XMYMAX[0]
    xmymin = XMYMIN[0]
    dist = max(abs(xpymax-xpy), abs(xpymin-xpy), abs(xmymax-xmy), abs(xmymin-xmy))
    answer = max(dist, answer)
print(answer)
```

### cluster 37: 1% of solutions | same approach? [ ]

`b:abs b:max b:min b:set c:comprehension c:for c:maxmin c:set`

```python
# s365631886
from sys import stdin
nii=lambda:map(int,stdin.readline().split())
lnii=lambda:tuple(map(int,stdin.readline().split()))

n=int(input())

l=set(tuple([lnii() for i in range(n)]))

if len(l)==1:
  print(0)
  exit()

x_max=0
x_min=10**10
y_max=0
y_min=10**10

for x,y in l:
#  s=abs(x-y)
  s=x-y
  x_max=max(x_max,s)
  x_min=min(x_min,s)

#  t=abs(x+y)
  t=x+y
  y_max=max(y_max,t)
  y_min=min(y_min,t)

x_ans=x_max-x_min
y_ans=y_max-y_min
print(max(x_ans,y_ans))
```

```python
# s325396162
N = int(input())
xys = set([tuple(map(int, input().split())) for _ in range(N)])

z = []
w = []

for xy in xys:
    z.append(xy[0]+xy[1])
    w.append(xy[0]-xy[1])

#print(z)
#print(w)

print(max(abs(max(z) - min(z)), abs(max(w) - min(w))))
```

### cluster 38: 0% of solutions | same approach? [ ]

`b:abs b:max b:min b:sum c:comprehension c:for c:maxmin c:ternary`

```python
# s600097217
N = int(input())
A = [list(map(int, input().split())) for _ in range(N)]
tail = 0
head = float('inf')
for i in range(N):
    tail = max(tail, sum(A[i]))
    head = min(head, sum(A[i]))
ans_1 = tail - head

tmp_h, tmp_t = 0, 0
tail = A[i]
head = A[i]
for i in range(N):
    tail = A[i] if tmp_t < A[i][0]-A[i][1] else tail
    head = A[i] if tmp_h < A[i][1]-A[i][0] else head
    tmp_t = A[i][0]-A[i][1] if tmp_t < A[i][0]-A[i][1] else tmp_t
    tmp_h = A[i][1]-A[i][0] if tmp_h < A[i][1]-A[i][0] else tmp_h

ans_2 = abs(tail[0]-head[0]) + abs(tail[1]-head[1])
ans = max(ans_1, ans_2)
print(ans)
```

### cluster 39: 0% of solutions | same approach? [ ]

`b:abs b:max b:min b:zip c:for c:maxmin f:sys.stdin.buffer.readlines`

```python
# s326315530
import sys

n = int(sys.stdin.buffer.readline())
z, w = [0]*n, [0]*n
for a, i in zip(sys.stdin.buffer.readlines(), range(n)):
    x, y = map(int, a.split())
    z[i] = x+y
    w[i] = x-y
print(max(abs(max(z)-min(z)), abs(max(w)-min(w))))
```

### cluster 40: 0% of solutions | same approach? [ ]

`b:abs b:max b:min c:comprehension c:lambda c:maxmin`

```python
# s845525301
n = int(input())
XY = [tuple(map(int, input().split())) for _ in range(n)]

# 左下右上
mi = min(XY, key=lambda x: x[0] + x[1])
ma = max(XY, key=lambda x: x[0] + x[1])
ans1 = ma[0]-mi[0] + ma[1]-mi[1]

# 左上右下
mi = min(XY, key=lambda x: x[0] + (10**9)-x[1])
ma = min(XY, key=lambda x: (10**9)-x[0] + x[1])
ans2 = abs(ma[0]-mi[0]) + abs(ma[1]-mi[1])
print(max(ans1, ans2))
```

### cluster 41: 0% of solutions | same approach? [ ]

`b:abs b:max b:min c:for c:maxmin m:__future__ m:functools`

```python
# s461986657
from __future__ import print_function

import sys
from functools import reduce

input = sys.stdin.readline


def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)
    return


def solve02():
    n = int(input().strip())
    L = []
    Xmin, Ymin, Xmax, Ymax = (sys.maxsize, sys.maxsize, -100, -100)

    for i in range(n):
        a, b = map(int, input().strip().split())
        L.append((a, b))
        Xmin, Ymin, Xmax, Ymax = (min(Xmin, a), min(Ymin, b), max(Xmax, a), max(Ymax, b))
    A, B, C, D = ((Xmin, Ymax), (Xmin, Ymin), (Xmax, Ymin), (Xmax, Ymax))

    # 対角線ACについて
    d_MinDistFromA = sys.maxsize    # 点Aからの距離が最小であるような，その最小の距離の値を求める
    d_MinDistFromC = sys.maxsize    # 点Cからの距離が最小であるような，その最小の距離の値を求める
    # 対角線BDについて
    d_MinDistFromB = sys.maxsize    # 点Bからの距離が最小であるような，その最小の距離の値を求める
    d_MinDistFromD = sys.maxsize    # 点Dからの距離が最小であるような，その最小の距離の値を求める

    for a, b in L:
        d_MinDistFromA = min(d_MinDistFromA, abs(a - Xmin) + abs(b - Ymax))
        d_MinDistFromC = min(d_MinDistFromC, abs(a - Xmax) + abs(b - Ymin))
        d_MinDistFromB = min(d_MinDistFromB, abs(a - Xmin) + abs(b - Ymin))
        d_MinDistFromD = min(d_MinDistFromD, abs(a - Xmax) + abs(b - Ymax))

    # 出力
    ans1 = abs(A[0] - C[0]) + abs(A[1] - C[1]) - (d_MinDistFromA + d_MinDistFromC)
    ans2 = abs(B[0] - D[0]) + abs(B[1] - D[1]) - (d_MinDistFromB + d_MinDistFromD)
    print(max(ans1, ans2))


def main():
    solve02()


if __name__ == '__main__':
    main()
```

### cluster 42: 0% of solutions | same approach? [ ]

`b:abs b:max b:sorted c:for c:maxmin c:sort m:collections m:heapq m:itertools m:math m:time`

```python
# s793685522
import sys
import itertools
# import numpy as np
import time
import math
from heapq import heappop, heappush
from collections import defaultdict
from collections import Counter
from collections import deque
from itertools import permutations
sys.setrecursionlimit(10 ** 7)
 
INF = 10 ** 18
MOD = 10 ** 9 + 7
read = sys.stdin.buffer.read
readline = sys.stdin.buffer.readline
readlines = sys.stdin.buffer.readlines

# map(int, input().split())
N = int(input())
C = [0] * N
D = [0] * N
for i in range(N):
    x, y = map(int, input().split())
    C[i] = (x + y, x, y)
    D[i] = (x - y, x, y)
C = sorted(C)
D = sorted(D)
# a1, x1, y2 = C[-1]
# print(C)
ans = -INF
now = abs(C[-1][1] - C[0][1]) + abs(C[-1][2] - C[0][2])
ans = max(ans, now)
now = abs(D[-1][0] - D[0][0])
ans = max(ans, now)
print(ans)
```

### cluster 43: 0% of solutions | same approach? [ ]

`b:abs b:max b:sum b:zip c:for c:maxmin f:numpy.argmax f:numpy.argmin f:numpy.array m:numpy`

```python
# s370231075
import numpy as np

N = int(input())
X = []
Y = []
for _ in range(N):
    x, y = map(int, input().split())
    X.append(x)
    Y.append(y)
cx = sum(X)/N
cy = sum(Y)/N
dist1 = []
dist2 = []

for x, y in zip(X, Y):
    dist1_ = x-cx + y-cy
    dist1.append(dist1_)
    dist2_ = (x-cx) - (y-cy)
    dist2.append(dist2_)

p1_max = np.argmax(np.array(dist1))
p1_min = np.argmin(np.array(dist1))
p2_max = np.argmax(np.array(dist2))
p2_min = np.argmin(np.array(dist2))

ans1 = abs(X[p1_max] - X[p1_min]) + abs(Y[p1_max] - Y[p1_min])
ans2 = abs(X[p2_max] - X[p2_min]) + abs(Y[p2_max] - Y[p2_min]) 

print(max(ans1, ans2))
```

### cluster 44: 0% of solutions | same approach? [ ]

`b:abs b:max c:for c:maxmin c:nested_loop`

```python
# s503856357
N = int(input())
p1, p2, p3, p4 = [[10**9, 10**9], [0, 0], [0, 10**9], [10**9, 0]]
ans = 0
for i in range(N):
    x, y = map(int, input().split())
    if p1[0] + p1[1] >= x + y:
        p1 = [x, y]
    if p2[0] + p2[1] <= x + y:
        p2 = [x, y]
    if p3[0] - p3[1] <= x - y:
        p3 = [x, y]
    if p4[0] - p4[1] >= x - y:
        p4 = [x, y]
P = [p1, p2, p3, p4]
for x1, y1 in P:
    for x2, y2 in P:
        ans = max(ans, abs(x1-x2)+abs(y1-y2))
print(ans)
```

### cluster 45: 0% of solutions | same approach? [ ]

`b:abs b:max c:for c:maxmin f:itertools.combinations m:itertools`

```python
# s339456527
from itertools import combinations


def main():
    N = int(input())

    max_x = (float("-inf"), 0)
    min_x = (float("inf"), 0)

    max_y = (0, float("-inf"))
    min_y = (0, float("inf"))

    max_xy = (float("-inf"), 0)
    min_xy = (float("inf"), 0)

    max_yx = (0, float("-inf"))
    min_yx = (0, float("inf"))

    for _ in range(N):
        x, y = map(int, input().split())

        if x > max_x[0]:
            max_x = (x, y)
        if x < min_x[0]:
            min_x = (x, y)
        if y > max_y[1]:
            max_y = (x, y)
        if y < min_y[1]:
            min_y = (x, y)
        if x + y > max_xy[0] + max_xy[1]:
            max_xy = (x, y)
        if x + y < min_xy[0] + min_xy[1]:
            min_xy = (x, y)
        if y - x > max_yx[1] - max_yx[0]:
            max_yx = (x, y)
        if y - x < min_yx[1] - min_yx[0]:
            min_yx = (x, y)

    ans = 0
    for a, b in combinations(
        (max_x, min_x, max_y, min_y, max_xy, min_xy, max_yx, min_yx), 2):
        ans = max(ans, abs(a[0] - b[0]) + abs(a[1] - b[1]))

    print(ans)


main()
```

### cluster 46: 0% of solutions | same approach? [ ]

`b:iter b:max b:min b:next c:for c:maxmin m:math`

```python
# s040681942
import sys
def input(itr=iter(sys.stdin.readlines())):  # pylint: disable= redefined-builtin
    return next(itr).rstrip('\n\r')
###############################################################################

import math

N = int(input())

max_sum = -math.inf
min_sum = math.inf
max_diff = -math.inf
min_diff = math.inf
for _ in range(N):
    x, y = map(int, input().split())
    max_sum = max(max_sum, x+y)
    min_sum = min(min_sum, x+y)
    max_diff = max(max_diff, x-y)
    min_diff = min(min_diff, x-y)

answer = max(max_sum - min_sum, max_diff - min_diff)
print(answer)
```

### cluster 47: 0% of solutions | same approach? [ ]

`b:max b:min b:sum c:comprehension c:maxmin c:slice`

```python
# s938955005
N,*f = map(int, open(0).read().split())
xy = [f[i*2:i*2+2] for i in range(N)]
s = [sum(z) for z in xy]
a = max(s) - min(s)
t = [z[0]-z[1] for z in xy]
b = max(t) - min(t)
print(max(a,b))
```

### cluster 48: 1% of solutions | same approach? [ ]

`b:max b:min b:zip c:comprehension c:maxmin f:numpy.array m:numpy`

```python
# s754487299
import numpy as np

N = int(input())
xy = [list(map(int, input().split())) for _ in range(N)]

xy45 = [[xy[i][0] - xy[i][1], xy[i][0] + xy[i][1]] for i in range(N)]
xy45 = np.array(xy45)

print(max(max(xy45[:, 0]) - min(xy45[:, 0]), max(xy45[:, 1]) - min(xy45[:, 1])))
```

```python
# s853563652
import numpy as np
a = input()
N = int(a)

xy = [map(int, input().split()) for _ in range(N)]
x, y = np.array([list(i) for i in zip(*xy)])

z = x + y
w = x - y

ans = max((max(z)-min(z)),(max(w)-min(w)))
print(ans)
```

### cluster 49: 1% of solutions | same approach? [ ]

`b:max b:min c:comprehension c:for c:lambda c:maxmin f:sys.stdout.flush m:bisect m:collections m:copy m:decimal m:heapq m:itertools m:math`

```python
# s606319068
from math import gcd

from math import factorial as f

from math import ceil, floor, sqrt
import math

import bisect
import re
import heapq

from copy import deepcopy
import itertools
from itertools import permutations

from sys import exit

ii = lambda: int(input())
mi = lambda: map(int, input().split())
li = lambda: list(map(int, input().split()))

yes = "Yes"
no = "No"


def main():
    f = [[0,0] for i in range(200005)]
    n = ii()
    for i in range(n):
        x,y = mi()
        f[i][0] = x+y
        f[i][1] = x-y
    xmax,ymax,xmin,ymin = 0,-1000000000000000,100000000000000000,10000000000000000
    for i in range(n):
        xmax = max(xmax,f[i][0])
        xmin = min(xmin,f[i][0])
        ymax = max(ymax,f[i][1])
        ymin = min(ymin,f[i][1])

    xmax = max(xmax-xmin,ymax-ymin)

    print(xmax)





main()
```

```python
# s406534997
import sys
import math
import collections
import bisect
import itertools
import decimal
import copy
import heapq

# import numpy as np

# sys.setrecursionlimit(10 ** 6)
INF = 10 ** 20
MOD = 10 ** 9 + 7
# MOD = 998244353

ni = lambda: int(sys.stdin.readline().rstrip())
ns = lambda: map(int, sys.stdin.readline().rstrip().split())
na = lambda: list(map(int, sys.stdin.readline().rstrip().split()))
na1 = lambda: list(map(lambda x: int(x) - 1, sys.stdin.readline().rstrip().split()))
flush = lambda: sys.stdout.flush()


# ===CODE===
def main():
    n = ni()
    d = [na() for _ in range(n)]

    tINF = 10 ** 15

    max_numR = -INF
    min_numR = INF
    max_numL = -INF
    min_numL = INF

    for x, y in d:
        max_numR = max(max_numR, x + y)
        min_numR = min(min_numR, x + y)

        max_numL = max(max_numL, tINF - x + y)
        min_numL = min(min_numL, tINF - x + y)

    ans = max(max_numR - min_numR, max_numL - min_numL)
    print(ans)


if __name__ == '__main__':
    main()
```

### cluster 50: 0% of solutions | same approach? [ ]

`b:max b:min c:comprehension c:for c:maxmin c:nested_loop m:collections m:functools m:heapq m:math m:random`

```python
# s663546782
import sys
import heapq, functools, collections
import math, random
from collections import Counter, defaultdict

# available on Google, not available on Codeforces
# import numpy as np
# import scipy


def solve(grid):  # fix inputs here
    console("----- solving ------")

    # return a string (i.e. not a list or matrix)
    return max(max([(x+y) for x,y in grid]) - min([(x+y) for x,y in grid]), 
               max([(x-y) for x,y in grid]) - min([(x-y) for x,y in grid]))


def console(*args):  # the judge will not read these print statement
    print('\033[36m', *args, '\033[0m', file=sys.stderr)
    return

# fast read all
inp = sys.stdin.readlines()

for case_num in [1]:
    # read line as a string
    # strr = input()

    # read line as an integer
    nrows = int(inp[0])
    
    # read one line and parse each word as a string
    # lst = input().split()

    # read one line and parse each word as an integer
    # lst = list(map(int,input().split()))

    # read matrix and parse as integers (after reading read nrows)
    # lst = list(map(int,input().split()))
    # nrows = lst[0]  # index containing information, please change
    grid = []
    for row in range(1,nrows+1):
        grid.append(list(map(int,inp[row].split())))

    res = solve(grid)  # please change
    
    # Google - case number required
    # print("Case #{}: {}".format(case_num+1, res))

    # Codeforces - no case number required
    print(res)
```

### cluster 51: 0% of solutions | same approach? [ ]

`b:max b:min c:comprehension c:for c:maxmin f:builtins.int f:builtins.map m:bisect m:builtins m:collections m:itertools m:math m:random`

```python
# s387361425
from sys import stdin, setrecursionlimit
from collections import Counter, deque, defaultdict
from math import floor, ceil
from bisect import bisect_left
from random import randint
from itertools import combinations
setrecursionlimit(100000)

INF = int(1e10)
MOD = int(1e9 + 7)

def solve(N, X, Y):
    # xi + yiのmax, minとxi - yiのmax, minを使う
    xyp = [X[i] + Y[i] for i in range(N)]
    xym = [X[i] - Y[i] for i in range(N)]
    ans1 = max(xyp) - min(xyp)
    ans2 = max(xym) - min(xym)
    ans = max(ans1, ans2)
    return ans

def main():
    from builtins import int, map
    N = int(input())
    X, Y = [], []
    for _ in range(N):
        xi, yi = map(int, input().split())
        X.append(xi)
        Y.append(yi)
    print(solve(N, X, Y))

if __name__ == '__main__':
    main()
```

### cluster 52: 0% of solutions | same approach? [ ]

`b:max b:min c:comprehension c:lambda c:maxmin c:recursion c:ternary`

```python
# s675094934
# Date [ 2020-09-13 23:02:13 ]
# Problem [ e.py ]
# Author Koki_tkg

import sys
# import math
# import bisect
# import numpy as np
# from decimal import Decimal
# from numba import njit, i8, u1, b1 #JIT compiler
# from itertools import combinations, product
# from collections import Counter, deque, defaultdict

# sys.setrecursionlimit(10 ** 6)
MOD = 10 ** 9 + 7
INF = 10 ** 9
PI = 3.14159265358979323846

def read_str():      return sys.stdin.readline().strip()
def read_int():      return int(sys.stdin.readline().strip())
def read_ints():     return map(int, sys.stdin.readline().strip().split())
def read_ints2(x):   return map(lambda num: int(num) - x, sys.stdin.readline().strip().split())
def read_str_list(): return list(sys.stdin.readline().strip().split())
def read_int_list(): return list(map(int, sys.stdin.readline().strip().split()))
def GCD(a: int, b: int) -> int: return b if a%b==0 else GCD(b, a%b)
def LCM(a: int, b: int) -> int: return (a * b) // GCD(a, b)

def Main():
    n = read_int()
    xy = [tuple(read_ints()) for _ in range(n)]
    diff = [x - y for x, y in xy]
    sum_ = [x + y for x, y in xy]
    print(max(max(sum_) - min(sum_), max(diff) - min(diff)))

if __name__ == '__main__':
    Main()
```

### cluster 53: 0% of solutions | same approach? [ ]

`b:max b:min c:comprehension c:lambda c:maxmin m:collections m:math`

```python
# s345252846
import sys
import math
from collections import deque

sys.setrecursionlimit(1000000)
MOD = 10 ** 9 + 7
input = lambda: sys.stdin.readline().strip()
NI = lambda: int(input())
NMI = lambda: map(int, input().split())
NLI = lambda: list(NMI())
SI = lambda: input()


def make_grid(h, w, num): return [[int(num)] * w for _ in range(h)]


def main():
    N = NI()
    Ps = [NLI() for _ in range(N)]
    Px = [x+y for x, y in Ps]
    Py = [x-y for x, y in Ps]
    print(max(max(Px) - min(Px), max(Py) - min(Py)))


if __name__ == "__main__":
    main()
```

### cluster 54: 0% of solutions | same approach? [ ]

`b:max b:min c:comprehension c:maxmin m:bisect m:collections m:copy m:functools m:heapq m:itertools m:math`

```python
# s509985016
import sys
from collections import defaultdict, Counter, namedtuple, deque
import itertools
import functools
import bisect
import heapq
import math
import copy
# from fractions import gcd

MOD = 10 ** 9 + 7
# MOD = 998244353
# sys.setrecursionlimit(10**8)


n = int(input())
A = [list(map(int, input().split())) for i in range(n)]
d1 = [A[i][0] - A[i][1] for i in range(n)]
d2 = [A[i][0] + A[i][1] for i in range(n)]

print(max(max(d1) - min(d1), max(d2)-min(d2)))
```

### cluster 55: 0% of solutions | same approach? [ ]

`b:max b:min c:for c:maxmin m:bisect m:collections m:fractions m:heapq m:itertools m:math m:pprint`

```python
# s038198706
from collections import Counter,defaultdict,deque
from heapq import heappop,heappush
from bisect import bisect_left,bisect_right 
import sys,math,itertools,fractions,pprint
sys.setrecursionlimit(10**8)
mod = 10**9+7
INF = float('inf')
def inp(): return int(sys.stdin.readline())
def inpl(): return list(map(int, sys.stdin.readline().split()))

n = inp()
a = []
b = []
for _ in range(n):
    x,y = inpl()
    a.append(x+y)
    b.append(x-y)
print(max(max(a)-min(a), max(b)-min(b)))
```

### cluster 56: 0% of solutions | same approach? [ ]

`b:max b:min c:for c:maxmin m:collections m:itertools m:math`

```python
# s642353789
import sys,math,collections,itertools
input = sys.stdin.readline

N=int(input())
zmax=-float('inf')
zmin = float('inf')
wmax = -float('inf')
wmin = float('inf')

for _ in range(N):
    x,y=map(int,input().split())
    z=x+y
    w=x-y
    zmax = max(z,zmax)
    zmin = min(z,zmin)
    wmax = max(w,wmax)
    wmin = min(w,wmin)
print(max(zmax-zmin,wmax-wmin))
```

### cluster 57: 0% of solutions | same approach? [ ]

`b:max b:pow c:comprehension c:for c:maxmin`

```python
# s080626806
n = int(input())
dist = []
max1 = -pow(10, 11)
min1 = pow(10, 11)
max2 = -pow(10, 11)
min2 = pow(10, 11) 
for i in range(n):
    x, y = (int(x) for x in input().split())
    if max1 < x + y:
        max1 = x + y
    if min1 > x + y:
        min1 = x + y
    if max2 < x - y:
        max2 = x - y
    if min2 > x - y:
        min2 = x - y
print(max(max1-min1, max2-min2))
```

### cluster 58: 0% of solutions | same approach? [ ]

`b:max c:class c:comprehension c:for c:maxmin`

```python
# s803472441
n=int(input())

class Point:
    def __init__(self,x,y):
        self.x=x
        self.y=y


points=[]

for i in range(n):
    x,y=[int(i) for i in input().split()]
    points.append(Point(x+y,x-y))

min_x=100000000000
max_x=-100000000000
min_y=100000000000
max_y=-100000000000

for point in points:
    if point.x<min_x:
        min_x=point.x
    if point.x>max_x:
        max_x=point.x
    if point.y<min_y:
        min_y=point.y
    if point.y>max_y:
        max_y=point.y

x_abs=max_x-min_x
y_abs=max_y-min_y
print(max(x_abs,y_abs))
```

### cluster 59: 0% of solutions | same approach? [ ]

`b:max c:comprehension c:for c:maxmin c:nested_loop`

```python
# s232019477
n = int(input())
fx = [[0 for i in range(4)] for j in range(n)]

for i in range(n):
  x, y = map(int, input().split())
  fx[i][0] = x + y
  fx[i][1] = x - y
  fx[i][2] = - x + y
  fx[i][3] = - x - y

ans = 0
for j in range(4):
  saidai = -(10 ** 10)
  saisho = 10 ** 10
  for i in range(n):
    if saidai < fx[i][j]:
      saidai = fx[i][j]
    if saisho > fx[i][j]:
      saisho = fx[i][j]
  ans = max(ans, saidai - saisho)

print(ans)
```

### cluster 60: 0% of solutions | same approach? [ ]

`b:max c:for c:maxmin f:copy.copy m:copy`

```python
# s583814442
import copy
n = int(input())

p1 = list(map(int,input().split()))
p2 = copy.copy(p1)
p3 = copy.copy(p1)
p4 = copy.copy(p1)

for i in range(n-1):

    p = list(map(int,input().split()))
    if p1[0]+p1[1] > p[0]+p[1]:
        p1 = copy.copy(p)

    if p4[0]+p4[1] < p[0]+p[1]:
        p4 = copy.copy(p)

    if p2[0]-p2[1] < p[0]-p[1]:
        p2 = copy.copy(p)

    if -p3[0]+p3[1] < -p[0]+p[1]:
        p3 = copy.copy(p)

print(max(p4[0]-p1[0]+p4[1]-p1[1], p2[0]-p3[0]+p3[1]-p2[1]))
```

### cluster 61: 0% of solutions | same approach? [ ]

`b:min c:for c:maxmin c:slice`

```python
# s791327421
m,*p=[],
for i in [*open(0)][1:]:x,y=map(int,i.split());m+=x-y,;p+=x+y,
a=max;print(a(a(m)-min(m),a(p)-min(p)))
```

### cluster 62: 0% of solutions | same approach? [ ]

`c:for`

```python
# s345659677
N = int (input())
x = []*N
y = []*N
for i in range (N):
    a,b = list(map(int,input().split()))
    x.append(a)
    y.append(b)
syou = x[0]+y[0]
dai = x[0]+y[0]
for i in range (N):
    if x[i]+y[i]>dai:
        dai = x[i]+y[i]
    if x[i]+y[i]<syou:
        syou = x[i]+y[i]
ans = dai - syou
gyakusyou = 10**9 -x[i] +y[i]
gyakudai = 10**9 -x[i] + y[i]
for i in range (N):
    if 10**9 -x[i] +y[i]>gyakudai:
        gyakudai = 10**9 -x[i] +y[i]
    if 10**9 -x[i] +y[i]<gyakusyou:
        gyakusyou = 10**9 -x[i] +y[i]
if gyakudai - gyakusyou > ans:
    ans = gyakudai - gyakusyou
print (ans)
```

### cluster 63: 0% of solutions | same approach? [ ]

`c:for c:ternary`

```python
# s371976997
n = int(input())

xy = []
for index in range(n):
  x, y = map(int, input().split())
  xy.append([x, y])

pos_max = xy[0][0]+xy[0][1]
pos_min = xy[0][0]+xy[0][1]
neg_max = xy[0][0]-xy[0][1]
neg_min = xy[0][0]-xy[0][1]
for item in xy:
  pos_v = item[0] + item[1]
  neg_v = item[0] - item[1]
  pos_max = pos_v if pos_v > pos_max else pos_max
  pos_min = pos_v if pos_v < pos_min else pos_min
  neg_max = neg_v if neg_v > neg_max else neg_max
  neg_min = neg_v if neg_v < neg_min else neg_min

pos_result = pos_max - pos_min
neg_result = neg_max - neg_min
print(pos_result if pos_result >= neg_result else neg_result)
```

## p02318 (137 solutions, 13 clusters)

### cluster 0: 88% of solutions | same approach? [ ]

`b:min c:comprehension c:for c:maxmin c:nested_loop`

```python
# s677665684
s = input().strip()
t = input().strip()

dist = [[0]*(len(t)+1) for _ in range(len(s)+1)]
for i in range(1, len(s)+1):
    dist[i][0] = i

for i in range(1, len(t)+1):
    dist[0][i] = i

for i in range(1, len(s)+1):
    for j in range(1, len(t)+1):
        if s[i-1] == t[j-1]:
            dist[i][j] = dist[i-1][j-1]
        else:
            dist[i][j] = min(dist[i-1][j-1], dist[i][j-1], dist[i-1][j]) + 1

print(dist[len(s)][len(t)])
```

```python
# s517676136
def levenshtein(X,Y):
    f=[[0 for i in range(len(Y)+1)]for j in range(len(X)+1)]
    for i in range(len(X)+1):
        f[i][0]=i
    for j in range(len(Y)+1):
        f[0][j]=j
    for i in range(1,len(X)+1):
        for j in range(1,len(Y)+1):
            if X[i-1]==Y[j-1]:
                f[i][j]=min(f[i-1][j]+1,f[i][j-1]+1,f[i-1][j-1])
            else:
                f[i][j]=min(f[i-1][j]+1,f[i][j-1]+1,f[i-1][j-1]+1)
    return f[len(X)][len(Y)]

X=input()
Y=input()

print(levenshtein(X,Y))
```

### cluster 1: 4% of solutions | same approach? [ ]

`b:enumerate b:min c:for c:maxmin c:nested_loop`

```python
# s798283071
s1 = input()
s2 = input()
def distance(s1, s2):
    l1 = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        l2 = [i+1]
        for j, c2 in enumerate(s2):
            l2.append(min(l1[j +1] + 1, l2[j] + 1, l1[j] + (c1 != c2)))
        l1 = l2
    return l1[-1]
print(distance(s1, s2))
```

```python
# s075480679
def levenshtein(str1, str2):
    prev_dp = list(range(len(str2) + 1))

    for i1, c1 in enumerate(str1):
        current_dp = [i1 + 1]
        for i2, c2 in enumerate(str2):
            current_dp.append(min(prev_dp[i2 + 1] + 1, current_dp[i2] + 1, prev_dp[i2] + int(c1 != c2)))
        prev_dp = current_dp

    return prev_dp[-1]


print(levenshtein(input(), input()))
```

### cluster 2: 1% of solutions | same approach? [ ]

`a:editDist a:initArray b:min c:class c:for c:maxmin c:nested_loop c:ternary`

```python
# s091894881
class Levenshtein:
    def initArray(self,str1,str2):
        distance = []
        for i in range(len(str1)+1):
            distance.append([0]*(len(str2)+1))
            distance[i][0] = i
        for j in range(len(str2)+1):
            distance[0][j] = j
        return distance
    def editDist(self,str1,str2,distance):
        dist = [0]*3
        for i in range(1,len(str1)+1):
            for j in range(1,len(str2)+1):
                dist[0] = distance[i-1][j-1] if str1[i-1]==str2[j-1] else distance[i-1][j-1]+1
                dist[1] = distance[i][j-1]+1
                dist[2] = distance[i-1][j]+1
                distance[i][j]=min(dist)
        return distance[i][j]

    def __init__(self,str1,str2):
        self.str1 = str1
        self.str2 = str2
        Levenshtein.distance = self.initArray(str1,str2)
        Levenshtein.dist = self.editDist(str1,str2,Levenshtein.distance)

    
str1 = input()
str2 = input()
leven = Levenshtein(str1,str2)
print(leven.dist)
```

```python
# s097996945
class Levenshtein:
#ここで配列を立ち上げて、初期値を入れる
    def initArray(self,str1,str2):
        distance = []
        for i in range(len(str1)+1):
            distance.append([0]*(len(str2)+1))
            distance[i][0] = i
        for j in range(len(str2)+1):
            distance[0][j] = j
        return distance
#セルに値を入れる
    def editDist(self,str1,str2,distance):
        dist = [0]*3
        for i in range(1,len(str1)+1):
            for j in range(1,len(str2)+1):
                dist[0] = distance[i-1][j-1] if str1[i-1]==str2[j-1] else distance[i-1][j-1]+1
                dist[1] = distance[i][j-1]+1
                dist[2] = distance[i-1][j]+1
                distance[i][j]=min(dist)
        return distance[i][j]

    def __init__(self,str1,str2):
        self.str1 = str1
        self.str2 = str2
        Levenshtein.distance = self.initArray(str1,str2)
        Levenshtein.dist = self.editDist(str1,str2,Levenshtein.distance)

if __name__ == '__main__':
    str1 = input()
    str2 = input()
    leven = Levenshtein(str1,str2)
    print(leven.dist)
```

### cluster 3: 1% of solutions | same approach? [ ]

`a:copy b:max b:min c:for c:maxmin c:nested_loop c:ternary`

```python
# s176839982
s=list(input())
t=list(input())
l=[0]*(len(s)+1)
for i in range(len(t)+1):
    old=l.copy()
    for j in range(len(s)+1):
        if i==0 or j==0:
            l[j]=max(i,j)
        else:
            c=0 if s[j-1]==t[i-1] else 1
            l[j]=min(l[j-1]+1,old[j]+1,old[j-1]+c)
print(l[len(s)])
```

### cluster 4: 1% of solutions | same approach? [ ]

`a:edit_dist a:init_array b:min c:class c:for c:lambda c:maxmin c:nested_loop c:ternary m:bisect m:collections m:copy m:functools m:heapq m:itertools m:math m:operator m:os m:re m:string`

```python
# s259952882
import sys, re, os
from collections import deque, defaultdict, Counter
from math import ceil, sqrt, hypot, factorial, pi, sin, cos, radians
# from fractions import gcd
from itertools import permutations, combinations, product, accumulate
from operator import itemgetter, mul
from copy import deepcopy
from string import ascii_lowercase, ascii_uppercase, digits
from functools import reduce
from bisect import bisect_left, insort_left
from heapq import heapify, heappush, heappop

INPUT = lambda: sys.stdin.readline().rstrip()
INT = lambda: int(INPUT())
MAP = lambda: map(int, INPUT().split())
S_MAP = lambda: map(str, INPUT().split())
LIST = lambda: list(map(int, INPUT().split()))
S_LIST = lambda: list(map(str, INPUT().split()))

sys.setrecursionlimit(10 ** 9)
INF = float('inf')
mod = 10 ** 9 + 7


class Levenshtein:
    def init_array(self, str1, str2):
        distance = []
        for i in range(len(str1)+1):
            distance.append([0] * (len(str2) + 1))
            distance[i][0] = i
        for j in range(len(str2)+1):
            distance[0][j] = j
        return distance

    def edit_dist(self, str1, str2, distance):
        dist = [0] * 3
        for i in range(1, len(str1)+1):
            for j in range(1, len(str2)+1):
                dist[0] = distance[i-1][j-1] if str1[i-1] == str2[j-1] else distance[i-1][j-1] + 1
                dist[1] = distance[i][j-1] + 1
                dist[2] = distance[i-1][j] + 1
                distance[i][j] = min(dist)
        return distance[i][j]

    def __init__(self, str1, str2):
        self.str1 = str1
        self.str2 = str2
        Levenshtein.distance = self.init_array(str1, str2)
        Levenshtein.dist = self.edit_dist(str1, str2, Levenshtein.distance)


def main():
    s1 = INPUT()
    s2 = INPUT()

    leven = Levenshtein(s1, s2)
    print(leven.dist)


if __name__ == '__main__':
    main()
```

### cluster 5: 1% of solutions | same approach? [ ]

`a:keys b:min c:dict c:global c:maxmin c:recursion c:ternary`

```python
# s043112422
import sys
sys.setrecursionlimit(10000)

def my_ed(s,t):
    #print('call',s,t)
    mem = {}
    def dp(i,j):
        nonlocal mem,s,t
        if (i,j) in mem.keys():
            return mem[(i,j)]
        if i<0:
            res = j+1
        elif j<0:
            res = i+1
        else:
            res = min(dp(i-1,j)+1,dp(i,j-1)+1,dp(i-1,j-1) + (0 if s[i]==t[j] else 1))
        mem[(i,j)] = res
        #print(i,j,s[:i+1],t[:j+1],res)
        return res
     
    return dp(len(s)-1,len(t)-1)
 
 
print(my_ed(input(),input()))
```

### cluster 6: 1% of solutions | same approach? [ ]

`b:enumerate b:min c:comprehension c:for c:lambda c:maxmin c:nested_loop c:slice m:bisect m:collections m:heapq`

```python
# s766766677
import sys

sys.setrecursionlimit(10 ** 6)
from bisect import *
from collections import *
from heapq import *

int1 = lambda x: int(x) - 1
p2D = lambda x: print(*x, sep="\n")
def II(): return int(sys.stdin.readline())
def SI(): return sys.stdin.readline()[:-1]
def MI(): return map(int, sys.stdin.readline().split())
def MI1(): return map(int1, sys.stdin.readline().split())
def MF(): return map(float, sys.stdin.readline().split())
def LI(): return list(map(int, sys.stdin.readline().split()))
def LI1(): return list(map(int1, sys.stdin.readline().split()))
def LF(): return list(map(float, sys.stdin.readline().split()))
def LLI(rows_number): return [LI() for _ in range(rows_number)]
dij = [(0, 1), (1, 0), (0, -1), (-1, 0)]

def main():
    s=SI()
    t=SI()
    n=len(s)
    m=len(t)
    dp=[[0]*(m+1) for _ in range(n+1)]
    for i in range(n+1):dp[i][0]=i
    for j in range(m+1):dp[0][j]=j
    for i,c0 in enumerate(s):
        for j,c1 in enumerate(t):
            dp[i+1][j+1]=min(dp[i][j+1]+1,dp[i+1][j]+1,dp[i][j]+(c0!=c1))
    print(dp[n][m])

main()
```

### cluster 7: 1% of solutions | same approach? [ ]

`b:max b:min c:dict c:for c:lambda c:maxmin c:nested_loop f:collections.defaultdict m:collections`

```python
# s963948723
s1 = " "+input()
s2 = " "+input()
from collections import defaultdict
dp = defaultdict(lambda: defaultdict(lambda: max(len(s1), len(s2))))
dp[0][0] = 0
for i in range(len(s1)-1):
    for j in range(len(s2)-1):
        if s1[i]!=s2[j+1]:
            dp[i][j+1]=min(dp[i][j+1], dp[i][j]+1)

        if s1[i+1]!=s2[j]:
            dp[i+1][j]=min(dp[i+1][j], dp[i][j]+1)

        if s1[i+1]!=s2[j+1]:
            dp[i+1][j+1]=min(dp[i][j]+1, dp[i+1][j]+1, dp[i][j+1]+1)
        else:
            dp[i+1][j+1]=min(dp[i][j], dp[i+1][j]+1, dp[i][j+1]+1)
print(dp[len(s1)-1][len(s2)-1])
```

### cluster 8: 1% of solutions | same approach? [ ]

`b:min c:comprehension c:for c:lambda c:maxmin c:nested_loop c:ternary m:bisect m:collections m:copy m:decimal m:fractions m:itertools m:math m:queue`

```python
# s947579442
import sys
# import re
import math
import collections
# import decimal
import bisect
import itertools
import fractions
# import functools
import copy
# import heapq
import decimal
# import statistics
import queue

# import numpy as np

sys.setrecursionlimit(10000001)
INF = 10 ** 16
MOD = 10 ** 9 + 7
# MOD = 998244353

ni = lambda: int(sys.stdin.readline())
ns = lambda: map(int, sys.stdin.readline().split())
na = lambda: list(map(int, sys.stdin.readline().split()))


# ===CODE===


def main():
    s1 = list(input())
    s2 = list(input())

    s1_l = len(s1)
    s2_l = len(s2)

    dp = [[0 for _ in range(s1_l + 1)] for _ in range(s2_l + 1)]
    for i in range(s1_l + 1):
        dp[0][i] = i
    for i in range(s2_l + 1):
        dp[i][0] = i

    for i in range(1, s2_l+1):
        for j in range(1, s1_l+1):
            cost = 0 if s1[j-1] == s2[i-1] else 1
            dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + cost)

    print(dp[s2_l][s1_l])


if __name__ == '__main__':
    main()
```

### cluster 9: 1% of solutions | same approach? [ ]

`b:min c:comprehension c:for c:maxmin c:nested_loop c:ternary f:os.getenv m:os`

```python
# s337527988
import os
import sys

if os.getenv("LOCAL"):
    sys.stdin = open("_in.txt", "r")

sys.setrecursionlimit(10 ** 9)
INF = float("inf")
IINF = 10 ** 18
MOD = 10 ** 9 + 7
# MOD = 998244353


word = sys.stdin.buffer.readline().decode().rstrip()
input = sys.stdin.buffer.readline().decode().rstrip()
# dist[v][w]: input を v 文字、word を w 文字見たときの、それ以前の編集距離
dist = [[INF] * (len(word) + 1) for _ in range(len(input) + 1)]
dist[0] = list(range((len(word) + 1)))
for v in range(1, len(input) + 1):
    vc = input[v - 1]
    dist[v][0] = v
    for w in range(1, len(word) + 1):
        wc = word[w - 1]
        dist[v][w] = min(dist[v][w], dist[v - 1][w - 1] + (0 if vc == wc else 1))
        dist[v][w] = min(dist[v][w], dist[v][w - 1] + 1)
        dist[v][w] = min(dist[v][w], dist[v - 1][w] + 1)
print(dist[-1][-1])
```

### cluster 10: 1% of solutions | same approach? [ ]

`b:min c:comprehension c:maxmin c:recursion c:ternary`

```python
# s964387717
import sys

sys.setrecursionlimit(2003)
s1 = input()
s2 = input()
len1 = len(s1) + 1
len2 = len(s2) + 1
_dp = [[None for _ in range(len2)] for _ in range(len1)]
def dp(i, j):
    if i == 0:
        return j
    if j == 0:
        return i
    if _dp[i][j] == None:
        _dp[i][j] = min(dp(i - 1, j) + 1,         # deletion
                        dp(i, j - 1) + 1,         # insertion
                        dp(i - 1, j - 1) + (0 if s1[i - 1] == s2[j - 1] else 1))  # replacement / no op
    return _dp[i][j]
print(dp(len1 - 1, len2 - 1))
```

### cluster 11: 1% of solutions | same approach? [ ]

`b:zip c:comprehension c:for c:nested_loop c:slice`

```python
# s841862908
def main():
    S = input()
    T = input()
    ns = len(S)
    nt = len(T)

    dp = [[0]*(nt+1) for _ in [0]*(ns+1)]
    for i in range(ns+1):
        dp[i][0] = i
    for j in range(nt+1):
        dp[0][j] = j
    
    di_1 = dp[0]
    for s, di in zip(S, dp[1:]):
        j = 0
        di_1j_1 = di_1[0]
        dij_1 = di[0]
        for t in T:
            j += 1
            if s == t:
                dmin = di_1j_1
                di_1j = di_1[j]
            else:
                dmin = di_1j = di_1[j]
                if dij_1 < dmin:
                    dmin = dij_1
                if di_1j_1 < dmin:
                    dmin = di_1j_1
                dmin += 1
            di[j] = dij_1 = dmin
            di_1j_1 = di_1j
        di_1 = di
    
    print(dp[-1][-1])

if __name__ == '__main__':
    main()
```

### cluster 12: 1% of solutions | same approach? [ ]

`c:comprehension c:for c:nested_loop`

```python
# s080445137
s=input()
t=input()
n=len(s)
m=len(t)
dp=[[100000]*(m+1) for i in range(n+1)]
dp[0][0]=0
for i in range(n+1):
    for j in range (m+1):
        if i+1<=n:
            if dp[i+1][j]>dp[i][j]:
                dp[i+1][j]=dp[i][j]+1
        if j+1<=m:
            if dp[i][j+1]>dp[i][j]:
                dp[i][j+1]=dp[i][j]+1
        if i+1<=n and j+1<=m:
            if s[i]==t[j]:
                if dp[i+1][j+1]>dp[i][j]:
                    dp[i+1][j+1]=dp[i][j]
            else:
                if dp[i+1][j+1]>dp[i][j]:
                    dp[i+1][j+1]=dp[i][j]+1
print(dp[n][m])
```

## p02796 (299 solutions, 56 clusters)

### cluster 0: 33% of solutions | same approach? [ ]

`a:sort c:for c:sort`

```python
# s058255841
# coding: utf-8
N = int(input())
cnt = 0
L = []
for i in range(N):
    x, l = map(int, input().split())
    L.append([x, l])

L.sort(key=lambda x: x[0])

for i in range(N):
    x, l = L[i]
    if i == 0:
        px, pl = x, l
    else:
        if px + pl >  x - l:
            cnt += 1
            if px + pl > x + l:
                px, pl = x, l
        else:
            px, pl = x, l
print(N - cnt)
```

```python
# s978107704
n = int(input())
s = [[]]*n
for i in range(n):
    x, l = map(int,input().split())
    s[i] = [x-l, x+l]
s.sort(key = lambda x : x[1])

n = len(s)
cnt = 1

for i in range(1,n):
    if s[i-1][1] > s[i][0]:
        s[i][1] = s[i-1][1]
    else:
        cnt += 1

print(cnt)
```

### cluster 1: 14% of solutions | same approach? [ ]

`b:sorted c:for c:lambda c:sort`

```python
# s193021990
n = int(input())
xl = [list(map(int, input().split())) for i in range(n)]
xl = sorted([[x-l,x+l] for x,l in xl], key = lambda x: x[1])
now = - 10 ** 10
ans = 0
for s,e in xl:
  if s >= now:
    ans += 1
    now = e
print(ans)
```

```python
# s399640023
N = int(input())

robo = []
for _ in range(N):
    X, L = map(int, input().split())
    robo.append([X-L, X+L])

robo = sorted(robo, key=lambda x:x[1])

last = robo[0][1]
cnt = 1
for r in robo[1:]:
    if r[0] >= last:
        cnt += 1
        last = r[1]

print(cnt)
```

### cluster 2: 14% of solutions | same approach? [ ]

`a:sort c:comprehension c:for c:lambda c:sort`

```python
# s858524787
N=int(input())
XL=[list(map(int,input().split())) for i in range(N)]
XL.sort(key=lambda x:x[0]+x[1])
ans=1
left=XL[0][0]+XL[0][1]
for i in range(1,N):
  if XL[i][0]-XL[i][1] >= left:
    ans+=1
    left=XL[i][0]+XL[i][1]
  else:
    pass
print(ans)
```

```python
# s505591366
n=int(input())
rng = [[] for _ in range(n)]
for i in range(n):
  x,l=map(int,input().split())
  rng[i] = [x-l,x+l]
rng.sort(key=lambda y:y[1])
cnt=0
t_mx=-(10**10)
for i in range(n):
  if t_mx > rng[i][0]:
    cnt += 1
  else:
    t_mx = rng[i][1]
print(n-cnt)
```

### cluster 3: 3% of solutions | same approach? [ ]

`b:sorted c:comprehension c:for c:sort`

```python
# s375907452
n=int(input())
xls=[list(map(int,input().split())) for _ in range(n)]
lrs=sorted((x-l,x+l) for x,l in xls)
res=0
most_r=lrs[0][0]
for l,r in lrs:
  if l>=most_r:
    res+=1
    most_r=r
  elif most_r>r:
    most_r=r
print(res)
```

```python
# s900764077
n = int(input())
xl = [list(map(int,input().split())) for i in range(n)]
xl = sorted(xl)

pre = 0
cnt = 0
for x, l in xl:
    if pre == 0:
        pre = x + l
        continue

    if x - l < pre <= x + l:
        cnt += 1
    elif x + l < pre:
        cnt += 1
        pre = x + l
    else:
        pre = x + l

print(n - cnt)
```

### cluster 4: 2% of solutions | same approach? [ ]

`a:sort b:min c:for c:maxmin c:sort`

```python
# s939925343
n = int(input())
p = []
for i in range(n):
  x, l = map(int, input().split())
  p.append((x-l, x+l))


p.sort()
mr = -10**10
for l, r in p:
  if l >= mr:
    mr = r
    continue
  n -= 1
  mr = min(mr, r)

print(n)
```

```python
# s260933665
n = int(input())
rob = []
for i in range(n):
    x,l = map(int,input().split())
    rob.append([x-l,x+l])
rob.sort()
ans  = n
right = rob[0][1]
for i,[l,r] in enumerate(rob):
    if i == 0:
        continue
    if l < right:
        ans -= 1
        right = min(right,r)
    else:
        right = r
print(ans)
```

### cluster 5: 3% of solutions | same approach? [ ]

`a:sort c:for c:sort f:operator.itemgetter m:operator`

```python
# s382467687
N=int(input())
import sys
l=[i.rstrip().split() for i in sys.stdin.readlines()]
l=[list(map(int,i)) for i in l]
l=[[i-j,i+j] for i,j in l]
from operator import itemgetter
l.sort(key=itemgetter(1))
ans=N
end=l[0][1]
for i in range(N-1):
   if l[i+1][0] < end:
      ans-=1
   else:
      end=l[i+1][1]
print(ans)
```

```python
# s549899378
from operator import itemgetter

n = int(input())
data = [()]*n
for i in range(n):
    x, l = map(int, input().split())
    data[i] = (x-l,x+l)
data.sort(key = itemgetter(1))
ans = 0
prev_r = -10**18
for l, r in data:
    if prev_r >  l:
      continue
    ans += 1
    prev_r = r

print(ans)
```

### cluster 6: 4% of solutions | same approach? [ ]

`a:sort b:max c:for c:lambda c:maxmin c:sort`

```python
# s310650043
n = int(input())

ranges = []

for i in range(n):
    x, l = map(int, input().split())
    ranges.append([max(x-l, 0), x+l])

ranges.sort(key=lambda x: x[1])

start = 0
ans = 0
for range in ranges:
    if range[0] >= start:
        start = range[1]
        ans += 1

print(ans)
```

```python
# s664410274
import numpy as np
n = int(input())

sg = []

for i in range(n):
    x, l = map(int, input().split())
    sg.append([max(x - l, 0), x + l])

sg.sort(key=lambda x: x[1])

prev = sg[0][1]

ans = 0
for i in range(1, n):
    if prev > sg[i][0]:
        ans += 1
    else:
        prev = sg[i][1]

print(n - ans)
```

### cluster 7: 1% of solutions | same approach? [ ]

`a:sort c:for c:lambda c:slice c:sort`

```python
# s469299392
N = int(input())
R = []

for _ in range(N):
    x, l = map(int, input().split())
    s = x - l
    t = x + l
    R.append((s, t))
    
R.sort(key=lambda r:r[1])

cnt = 1
t0 = R[0][1]

for s, t in R[1:]:
    if t0 <= s:
        cnt += 1
        t0 = t

print(cnt)
```

```python
# s595096052
n = int(input())

arr=[]

for i in range(n):
    x,l = map(int,input().split())
    arr.append([x,l,x-l,x+l])
arr.sort(key=lambda x: x[3])

#print(arr)

ans = 0
start=-100000
fin=-1000

start = arr[0][2]
fin=arr[0][3]

for a,b,c,d in arr[1:]:
    if c < fin:
        ans+=1
        pass
    elif c >= fin:
        start=c
        fin = d

print(n-ans)
```

### cluster 8: 1% of solutions | same approach? [ ]

`a:sort c:comprehension c:for c:sort c:while`

```python
# s259453692
N = int(input())

robots = []

for i in range(N):
    x, l = [int(v) for v in input().split()]

    robots.append((x - l, x + l))

robots.sort()


def opt(robots):
    l = len(robots)
    count = 0
    i = 1
    robot1 = robots[0]
    while i < l:
        robot2 = robots[i]
        if robot1[1] > robot2[0]:
            if robot1[1] < robot2[1]:
                robot2 = robot1
            count += 1
        robot1 = robot2
        i += 1
    return l - count

print(opt(robots))
```

```python
# s400015698
N = int(input())
r = [list(map(int, input().split())) for _ in range(N)]
r.sort()

l = r[0]
ri = 1
ans = N
while ri < N:
    x1, l1 = l
    x2, l2 = r[ri]
    if (x1+l1) > (x2-l2):
        if (x1+l1) > (x2+l2):
            l = r[ri]
            ri += 1
        else:
            ri += 1
        ans -= 1
    else:
        l = r[ri]
        ri += 1
print(ans)
```

### cluster 9: 3% of solutions | same approach? [ ]

`b:sorted c:comprehension c:for c:sort f:operator.itemgetter m:operator`

```python
# s883526611
from operator import itemgetter
X = []
L = []

n = int(input())
for i in range(n):
    x, l = map(int, input().split())
    X.append(x)
    L.append(l)

robo = sorted([(X[i]-L[i], X[i]+L[i]) for i in range(n)], key=itemgetter(1))

ans = 0
end = -float("inf")
for i in range(n):
    if end <= robo[i][0]:
        ans += 1
        end = robo[i][1]

print(ans)
```

```python
# s496715267
N = int(input())
D = []
for i in range(N):
    x, l = map(int, input().split())
    D.append([x-l, x+l])
from operator import itemgetter
D = sorted(D, key = itemgetter(1))
u = -10**10 #最小値:x = 0, l = 10**10の時
cnt = 0
for a, b in D:
    if u <= a:
       cnt += 1
       u = b #つぎのロボットの範囲の下限に置きかえる
print(cnt)
```

### cluster 10: 0% of solutions | same approach? [ ]

`a:add a:sort b:set c:for c:set c:sort`

```python
# s075797550
n = int(input())
rb = []

for i in range(n):
    rb.append(list(map(int, input().split())))

# print(rb)
rmSet = set()

# rb.sort(key=lambda x:x[0])
rb.sort()
r = rb[0][0] + rb[0][1]

# print(rb)
prevIdx = 0

for i in range(1, n):
    # print(i, r)
    l1 = rb[i][0] - rb[i][1]

    # Skip if not overlapped with previous one
    if l1 >= r:
        r = rb[i][0] + rb[i][1]
        continue

    r1 = rb[i][0] + rb[i][1]

    # Remove self if r is bigger than previous one
    if r1 > r:
        # print('(A) remove:', rb[i][0])
        rmSet.add(rb[i][0])
    else:
        # print('(B) remove:', rb[prevIdx][0])
        r = r1
        rmSet.add(rb[prevIdx][0])
        prevIdx = i
        # print('(B) remove:', rb[i - 1][0])
        # r = r1
        # rmSet.add(rb[i - 1][0])

# print('rmSet:', rmSet)
print(n - len(rmSet))
```

### cluster 11: 0% of solutions | same approach? [ ]

`a:assertEqual a:assertIO b:enumerate b:sorted c:class c:comprehension c:for c:lambda c:slice c:sort f:io.StringIO f:sys.stdout.read f:sys.stdout.seek m:io m:unittest`

```python
# s065842324
import sys
from io import StringIO
import unittest

def resolve():
    N = int(input())
    XL = [list(map(int, input().split())) for _ in range(N)]
    XL_re = [[xl[0] - xl[1], xl[0] + xl[1]] for xl in XL]
    XL_re = sorted(XL_re, key=lambda x: x[1])

    cnt = 0
    for i, xl in enumerate(XL_re):
        if i == 0:
            tmp = xl[1]
            cnt += 1
        else:
            if tmp <= xl[0]:
                tmp = xl[1]
                cnt += 1
    print(cnt)


class TestClass(unittest.TestCase):
    def assertIO(self, input, output):
        stdout, stdin = sys.stdout, sys.stdin
        sys.stdout, sys.stdin = StringIO(), StringIO(input)
        resolve()
        sys.stdout.seek(0)
        out = sys.stdout.read()[:-1]
        sys.stdout, sys.stdin = stdout, stdin
        self.assertEqual(out, output)
    def test_入力例_1(self):
        input = """4
2 4
4 3
9 3
100 5"""
        output = """3"""
        self.assertIO(input, output)
    def test_入力例_2(self):
        input = """2
8 20
1 10"""
        output = """1"""
        self.assertIO(input, output)
    def test_入力例_3(self):
        input = """5
10 1
2 1
4 1
6 1
8 1"""
        output = """5"""
        self.assertIO(input, output)

if __name__ == "__main__":
    # unittest.main()
    resolve()
```

### cluster 12: 0% of solutions | same approach? [ ]

`a:count a:encode a:fileno a:getvalue a:pop a:seek a:sort a:tell a:truncate b:max c:class c:for c:lambda c:maxmin c:sort c:ternary c:while f:__builtin__.xrange f:future_builtins.map f:io.BytesIO f:os.fstat f:os.read f:os.write m:__builtin__ m:__future__ m:future_builtins m:io m:os`

```python
# s098934027
#!/usr/bin/env python
from __future__ import division, print_function

import os
import sys
from io import BytesIO, IOBase

if sys.version_info[0] < 3:
    from __builtin__ import xrange as range
    from future_builtins import ascii, filter, hex, map, oct, zip


def main():
    n = int(input())
    r = []
    for i in range(n):
        x, l = map(int, input().split())
        r.append((x - l, x + l))

    # print(r)
    cnt, end = 0, float("-inf")
    r.sort(key=lambda x: x[1])
    for x, y in r:
        if x >= end:
            end = y
        else:
            cnt += 1

    print(n - cnt)


# region fastio

BUFSIZE = 8192


class FastIO(IOBase):
    newlines = 0

    def __init__(self, file):
        self._fd = file.fileno()
        self.buffer = BytesIO()
        self.writable = "x" in file.mode or "r" not in file.mode
        self.write = self.buffer.write if self.writable else None

    def read(self):
        while True:
            b = os.read(self._fd, max(os.fstat(self._fd).st_size, BUFSIZE))
            if not b:
                break
            ptr = self.buffer.tell()
            self.buffer.seek(0, 2), self.buffer.write(b), self.buffer.seek(ptr)
        self.newlines = 0
        return self.buffer.read()

    def readline(self):
        while self.newlines == 0:
            b = os.read(self._fd, max(os.fstat(self._fd).st_size, BUFSIZE))
            self.newlines = b.count(b"\n") + (not b)
            ptr = self.buffer.tell()
            self.buffer.seek(0, 2), self.buffer.write(b), self.buffer.seek(ptr)
        self.newlines -= 1
        return self.buffer.readline()

    def flush(self):
        if self.writable:
            os.write(self._fd, self.buffer.getvalue())
            self.buffer.truncate(0), self.buffer.seek(0)


class IOWrapper(IOBase):
    def __init__(self, file):
        self.buffer = FastIO(file)
        self.flush = self.buffer.flush
        self.writable = self.buffer.writable
        self.write = lambda s: self.buffer.write(s.encode("ascii"))
        self.read = lambda: self.buffer.read().decode("ascii")
        self.readline = lambda: self.buffer.readline().decode("ascii")


def print(*args, **kwargs):
    """Prints the values to a stream, or to sys.stdout by default."""
    sep, file = kwargs.pop("sep", " "), kwargs.pop("file", sys.stdout)
    at_start = True
    for x in args:
        if not at_start:
            file.write(sep)
        file.write(str(x))
        at_start = False
    file.write(kwargs.pop("end", "\n"))
    if kwargs.pop("flush", False):
        file.flush()


if sys.version_info[0] < 3:
    sys.stdin, sys.stdout = FastIO(sys.stdin), FastIO(sys.stdout)
else:
    sys.stdin, sys.stdout = IOWrapper(sys.stdin), IOWrapper(sys.stdout)

input = lambda: sys.stdin.readline().rstrip("\r\n")

# endregion

if __name__ == "__main__":
    main()
```

### cluster 13: 1% of solutions | same approach? [ ]

`a:count b:sorted c:comprehension c:for c:lambda c:sort`

```python
# s892873562
import sys
sys.setrecursionlimit(10 ** 9)
# input = sys.stdin.readline    ####
def int1(x): return int(x) - 1
def II(): return int(input())
def MI(): return map(int, input().split())
def MI1(): return map(int1, input().split())
def LI(): return list(map(int, input().split()))
def LI1(): return list(map(int1, input().split()))
def LLI(rows_number): return [LI() for _ in range(rows_number)]
def MS(): return input().split()
def LS(): return list(input())
def LLS(rows_number): return [LS() for _ in range(rows_number)]
def printlist(lst, k=' '): print(k.join(list(map(str, lst))))
INF = float('inf')
# from math import ceil, floor, log2
# from collections import deque
# from itertools import combinations as comb, combinations_with_replacement as comb_w, accumulate, product, permutations
# from heapq import heapify, heappop, heappush
# import numpy as np    # cumsum
# from bisect import bisect_left, bisect_right

def solve():
    N = II()
    R = []
    for i in range(N):
        x, l = MI()
        R.append((x - l, x + l))
    R = sorted(R, key=lambda x: x[1])
    # print(R)

    rc = -INF
    ans = 0
    for (l, r) in R:
        if rc <= l:
            rc = r
            ans += 1
    print(ans)



if __name__ == '__main__':
    solve()
```

```python
# s762830188
n=int(input())
a=[[int(i) for i in input().split()]for i in range(n)]
b=[]
for i in a:
    b.append([i[0]-i[1],i[0]+i[1]])

c=sorted(b,key=lambda x:(x[1]))

i=1
finish=c[0][1]
cnt=1
while i<n:
    if c[i][0]>=finish:
        finish=c[i][1]
        cnt+=1
    i+=1
print(cnt)
```

### cluster 14: 0% of solutions | same approach? [ ]

`a:join a:sort b:chr b:ord c:comprehension c:for c:lambda c:sort f:random.randint f:time.time m:bisect m:collections m:heapq m:itertools m:math m:random m:string m:time`

```python
# s847200203
from heapq import heappush,heappop,heapify
from collections import deque,defaultdict,Counter
import itertools
from itertools import permutations,combinations,groupby
import sys
import bisect
import string
import math
import time
import random
def S_():
    return input()
def LS():
    return [i for i in input().split()]
def I():
    return int(input())
def MI():
    return map(int,input().split())
def LI():
    return [int(i) for i in input().split()]
def LI_():
    return [int(i)-1 for i in input().split()]
def NI(n):
    return [int(input()) for i in range(n)]
def NI_(n):
    return [int(input())-1 for i in range(n)]
def StoI():
    return [ord(i)-97 for i in input()]
def ItoS(nn):
    return chr(nn+97)
def LtoS(ls):
    return ''.join([chr(i+97) for i in ls])
def GI(V,E,Directed=False,index=0):
    org_inp=[]
    g=[[] for i in range(n)]
    for i in range(E):
        inp=LI()
        org_inp.append(inp)
        if index==0:
            inp[0]-=1
            inp[1]-=1
        if len(inp)==2:
            a,b=inp
            g[a].append(b)
            if not Directed:
                g[b].append(a)
        elif len(inp)==3:
            a,b,c=inp
            aa=(inp[0],inp[2])
            bb=(inp[1],inp[2])
            g[a].append(bb)
            if not Directed:
                g[b].append(aa)
    return g,org_inp
def bit_combination(k,n=2):
    rt=[]
    for tb in range(n**k):
        s=[tb//(n**bt)%n for bt in range(k)]
        rt+=[s]
    return rt
def show(*inp,end='\n'):
    if show_flg:
        print(*inp,end=end)
YN=['Yes','No']
mo=10**9+7
inf=float('inf')
l_alp=string.ascii_lowercase
u_alp=string.ascii_uppercase
ts=time.time()
sys.setrecursionlimit(10**5)
input=lambda: sys.stdin.readline().rstrip()

def ran_input():
    import random
    n=random.randint(4,16)
    rmin,rmax=1,10
    a=[random.randint(rmin,rmax) for _ in range(n)]
    return n,a

show_flg=False
show_flg=True

ans=0

n=I()
a=[]
for i in range(n):
    x,l=LI()
    a.append((x,l,x+l))

a.sort(key=lambda x:x[2])

R=-inf
for i in range(n):
    x,l,r=a[i]
    if x-l>=R:
        ans+=1
        R=r
    
    
    
print(ans)
```

### cluster 15: 1% of solutions | same approach? [ ]

`a:join a:sort c:comprehension c:for c:lambda c:sort m:bisect m:collections m:heapq m:itertools m:math m:operator`

```python
# s588463282
from collections import Counter,defaultdict,deque
from heapq import heappop,heappush,heapify
import sys,bisect,math,itertools,fractions,pprint
sys.setrecursionlimit(10**8)
mod = 10**9+7
mod2 = 998244353
INF = float('inf')
def inp(): return int(sys.stdin.readline())
def inpl(): return list(map(int, sys.stdin.readline().split()))
def inpln(n): return list(int(sys.stdin.readline()) for i in range(n))

n = inp()
ab = []
for i in range(n):
    a,b = inpl()
    ab.append((a-b,a+b,b))
# ab.sort()
ab.sort(key=lambda x:x[1])
res = 1
r = ab[0][1]
for i in range(1,n):
    if ab[i][0] < r:
        continue
    r = ab[i][1]
    res += 1
print(res)
```

```python
# s118050982
def main():
    import sys
    input = sys.stdin.readline
    sys.setrecursionlimit(10**7)
    from collections import Counter, deque
    from collections import defaultdict
    from itertools import combinations, permutations, accumulate, groupby, product
    from bisect import bisect_left,bisect_right
    from heapq import heapify, heappop, heappush
    from math import floor, ceil,pi,factorial
    from operator import itemgetter
    def I(): return int(input())
    def MI(): return map(int, input().split())
    def LI(): return list(map(int, input().split()))
    def LI2(): return [int(input()) for i in range(n)]
    def MXI(): return [[LI()]for i in range(n)]
    def SI(): return input().rstrip()
    def printns(x): print('\n'.join(x))
    def printni(x): print('\n'.join(list(map(str,x))))
    inf = 10**17
    mod = 10**9 + 7
#main code here!
    n=I()
    lis=[[0,0] for i in range(n)]
    for i in range(n):
        x,l=LI()
        lis[i][0]=x-l
        lis[i][1]=x+l
    lis.sort(key=lambda x:x[1])
    now=-inf
    ans=0
    for i in range(n):
        if lis[i][0]>=now:
            now=lis[i][1]
            ans+=1
    print(ans)
        
        
        
        



        
        
        
        
        
    
if __name__=="__main__":
    main()
```

### cluster 16: 1% of solutions | same approach? [ ]

`a:join b:sorted b:sum c:comprehension c:for c:lambda c:sort m:array m:bisect m:collections m:copy m:fractions m:functools m:heapq m:itertools m:math m:random m:re m:string m:time`

```python
# s245679034
import math,string,itertools,fractions,heapq,collections,re,array,bisect,sys,copy,functools
import time,random

sys.setrecursionlimit(10**7)
inf = 10**20
eps = 1.0 / 10**10
mod = 10**9+7
mod2 = 998244353
dd = [(-1,0),(0,1),(1,0),(0,-1)]
ddn = [(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1)]

def LI(): return list(map(int, sys.stdin.readline().split()))
def LLI(): return [list(map(int, l.split())) for l in sys.stdin.readlines()]
def LI_(): return [int(x)-1 for x in sys.stdin.readline().split()]
def LF(): return [float(x) for x in sys.stdin.readline().split()]
def LS(): return sys.stdin.readline().split()
def I(): return int(sys.stdin.readline())
def F(): return float(sys.stdin.readline())
def S(): return input()
def pf(s): return print(s, flush=True)
def pe(s): return print(str(s), file=sys.stderr)
def JA(a, sep): return sep.join(map(str, a))
def JAA(a, s, t): return s.join(t.join(map(str, b)) for b in a)


def main():
    n = I()
    xl = sorted([LI() for _ in range(n)], key=lambda x: [sum(x), x])
    r = 0
    c = -inf
    for x,l in xl:
        if x-l >= c:
            r += 1
            c = x+l

    return r


print(main())
```

```python
# s960781093
import math,string,itertools,fractions,heapq,collections,re,array,bisect,sys,random,time,queue,copy

sys.setrecursionlimit(10**7)
inf=10**20
mod=10**9+7
dd=[(-1,0),(0,1),(1,0),(0,-1)]
ddn=[(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1)]

def LI(): return [int(x) for x in sys.stdin.readline().split()]
def LI_(): return [int(x)-1 for x in sys.stdin.readline().split()]
def I(): return int(sys.stdin.readline())
def LS(): return sys.stdin.readline().split()
def S(): return input()

def main():
  n=I()
  l=[]

  for _ in range(n):
    a,b=LI()
    l.append([a-b,a+b])

  l=sorted(l,key=lambda x:x[1])

  t=-inf
  ans=0
  for a,b in l:
    if t<=a:
      t=b
      ans+=1

  return ans

# main()
print(main())
```

### cluster 17: 1% of solutions | same approach? [ ]

`a:pop a:sort c:comprehension c:lambda c:nested_loop c:sort c:while`

```python
# s702142255
n = int(input())
XL = [[int(x) for x in input().split()] for _ in range(n)]
XL.sort(key=lambda xl: xl[0] + xl[1])
count = 0
while len(XL) > 0:
    count += 1
    limit = XL[0][0] + XL[0][1]
    while len(XL) > 0 and XL[0][0] - XL[0][1] < limit:
        XL.pop(0)
print(count)
```

```python
# s482155605
n=int(input())
xl=[list(map(int,input().split())) for i in range(n)]
xl=[i+[i[0]-i[1],i[0]+i[1]] for i in xl] # [point,arm,left,right]
xl.sort(key=lambda x: x[3])
i=0
ans=n
while i<len(xl)-1:
  if xl[i][-1]>xl[i+1][2]:
    del xl[i+1]
    ans-=1
  else:
    i+=1
print(ans)
```

### cluster 18: 0% of solutions | same approach? [ ]

`a:pop b:reversed b:sorted c:comprehension c:sort c:while`

```python
# s662260358
# -*- coding: utf-8 -*-

# 区間スケジューリング典型

### TESTCASE
test = ""
#test = \
"""
4
2 4
4 3
9 3
20 5
ans
3
"""

"""
5
10 1
2 1
4 1
6 1
8 1
ans
5
"""

"""
3
3 2
5 1
7 2
ans
"""
############
test = list(reversed(test.strip().splitlines()))
if test:
    def input2():
        return test.pop()
else:
    def input2():
        return input()
####### MAIN
        
n = int(input2())
XL = [tuple(map(int, input2().split())) for _ in range(n)]

arms = [(x[0]+x[1], x[0]-x[1]) for x in XL]
armsx = sorted(arms, reverse=True)

varmax = -1 * 10**15
ans = 0
while armsx:
    tmp = armsx.pop()
    
    if tmp[1]+1 > varmax:
        varmax = tmp[0]
        ans += 1

print(ans)
```

### cluster 19: 0% of solutions | same approach? [ ]

`a:pop b:sorted c:for c:lambda c:sort f:collections.deque m:collections m:copy m:itertools m:math`

```python
# s616179292
import math
import sys
from collections import deque
import copy
import itertools
from itertools import permutations
def mi() : return map(int,sys.stdin.readline().split())
def ii() : return int(sys.stdin.readline().rstrip())
def i() : return sys.stdin.readline().rstrip()
a=ii()
List=[]
for i in range(a):
  u,v=mi()
  List.append([u-v,u+v])
List=sorted(List , key=lambda x:x[1])
q=deque([List[0][1]])
ans=1
for i,j in List:
  u=q.pop()
  if u<=i:
    q.append(j)
    ans+=1
  else:
    q.append(u)
print(ans)
```

### cluster 20: 1% of solutions | same approach? [ ]

`a:pop b:sorted c:for c:nested_loop c:sort c:while`

```python
# s158078776
def main():
    n = int(input())
    rob = []
    for i in range(n):
        rob.append(list(map(int, input().split())))

    x = []
    for i in range(n):
        x.append([rob[i][0] - rob[i][1], rob[i][0] + rob[i][1]])

    x = sorted(x, key=lambda y:y[1])

    x_now = x[0][0]
    count = 0
    j = 0

    while j < n:
        for i in range(j, n):
            if x_now <= x[i][0]:
                x_now = x[i][1]
                count += 1
                j = i
                break
            else:
                j += 1

    print(count)


if __name__ == '__main__':
    main()
```

```python
# s799665636
n = int(input())
ll = []
for i in range(n):
  x, l = map(int, input().split())
  ll.append([x-l, x+l])
ll = sorted(ll)

ans = n
r = ll.pop()[0]

while ll:
  while ll and ll[-1][1] > r:
    ans -= 1
    ll.pop()
  if ll:
    r = ll.pop()[0]

print(ans)
```

### cluster 21: 0% of solutions | same approach? [ ]

`a:popleft a:sort c:comprehension c:nested_loop c:slice c:sort c:while f:collections.deque m:collections`

```python
# s602836683
import sys
def input():
    return sys.stdin.readline()[:-1]
mod=10**9+7
n=int(input())
xl=[list(map(int,input().split())) for i in range(n)]
from collections import deque
# for i in range(n):
#     right.append(xl[i][0]+xl[i][1])
#     left.append(xl[i][0]-xl[i][1])
ans=0
xl.sort()
# right.sort()
# left.sort()
d=deque(xl)
while d:
    tmp=d.popleft()
    while d:
        if tmp[0]+tmp[1]>d[0][0]-d[0][1]:
            ans+=1
            if tmp[0]+tmp[1]>d[0][0]+d[0][1]:
                # d.popleft()
                break
            elif tmp[0]-tmp[1]>d[0][0]-d[0][1]:
                d.popleft()
            else:
                d.popleft()
        else:
            break
if n==1:
    print(1)
    quit()

print(n-ans)
```

### cluster 22: 1% of solutions | same approach? [ ]

`a:popleft b:sorted c:comprehension c:for c:lambda c:sort f:collections.deque m:collections`

```python
# s636961665
import sys
from collections import deque
def input():return sys.stdin.readline().strip()

def main():
    N = int(input())
    info = [tuple(map(int, input().split())) for _ in range(N)]

    RL = sorted([(X+L, X-L) for X, L in info])
    RL = deque(RL)

    now, _ = RL.popleft()
    ans = 1
    for _ in range(N-1):
        R, L = RL.popleft()
        if now <= L:
            now = R
            ans += 1
    print(ans)

if __name__ == "__main__":
    main()
```

```python
# s746881188
from collections import deque

n = int(input())
list = [list(map(int,input().split())) for i in range(n)]

p = []
for i in list:
  p.append([i[0] - i[1],i[0] + i[1]])
  
p = sorted(p,key = lambda x: x[1])

p = deque(p)
ex = []
ex.append(p.popleft())




for i in range(len(p)):
  if(ex[-1][1] <= p[0][0]):
    ex.append(p.popleft())
  else:
    p.popleft()

print(len(ex))
```

### cluster 23: 0% of solutions | same approach? [ ]

`a:reshape c:for c:nested_loop c:slice c:while f:numpy.argsort f:numpy.fromstring m:numpy`

```python
# s397560378
import numpy as np

stdin = np.fromstring(open(0).read(), np.int64, sep=' ')
N = stdin[0]
XL = stdin[1:].reshape(-1, 2).T
x = XL[0]
l = XL[1]
arg = np.argsort(x)
x = x[arg]
l = l[arg]
xleft = x - l
xright = x + l

count = 0
i = 0
while i < N - 1:
    for j in range(i + 1, N):
        if xright[i] > xright[j]:
            count += 1
            i = j
            break
        if xright[i] > xleft[j]:
            count += 1
            j = j + 1
        else:
            i = j
            break
    else:
        i = N - 1

print(N - count)
```

### cluster 24: 0% of solutions | same approach? [ ]

`a:sort b:chr b:max b:ord c:comprehension c:for c:global c:maxmin c:sort m:bisect m:collections m:copy m:heapq m:itertools m:math`

```python
# s880686606
def examA():
    H = I()
    W = I()
    N = I()
    ans = (N-1)//max(H,W) + 1
    print(ans)
    return

def examB():
    N = I()
    XL = [LI()for _ in range(N)]
    for i in range(N):
        XL[i][0] += XL[i][1]
    XL.sort()
#    print(XL)
    ans = 0
    now = -inf
    for i in range(N):
        if XL[i][0]-XL[i][1]*2>=now:
            ans +=1
            now = XL[i][0]
    print(ans)
    return

def examC():
    return

def examD():
    return

def examE():
    return

import sys,copy,bisect,itertools,heapq,math
from heapq import heappop,heappush,heapify
from collections import Counter,defaultdict,deque
def I(): return int(sys.stdin.readline())
def LI(): return list(map(int,sys.stdin.readline().split()))
def LSI(): return list(map(str,sys.stdin.readline().split()))
def LS(): return sys.stdin.readline().split()
def SI(): return sys.stdin.readline().strip()
global mod,mod2,inf,alphabet
mod = 10**9 + 7
mod2 = 998244353
inf = 10**18
alphabet = [chr(ord('a') + i) for i in range(26)]

if __name__ == '__main__':
    examB()
```

### cluster 25: 0% of solutions | same approach? [ ]

`a:sort b:enumerate c:comprehension c:for c:sort`

```python
# s731190687
n = int(input())
robots = [list(map(int,input().split())) for _ in range(n)]

robots.sort()

max_point = 0
count = 0

for i,elem in enumerate(robots):
    if i == 0:
        max_point = elem[0]+elem[1]
        prev_elem = elem
    else:
        if max_point <= elem[0]-elem[1]:
            max_point = elem[0] + elem[1]
            prev_elem = elem
        else:
            count += 1
            if max_point >= elem[0] + elem[1]:
                max_point = elem[0] + elem[1]
                prev_elem = elem

print(n-count)
```

### cluster 26: 1% of solutions | same approach? [ ]

`a:sort b:enumerate c:for c:slice c:slice_step c:sort`

```python
# s109797790
N = int(input())
xs = []
r = 1
for i in range(N):
    x, l = map(int, input().split())
    a,b = x-l, x+l
    xs.append((a,b))
xs.sort()
xs = xs[::-1]
for i, (a, b) in enumerate(xs):
    if i == 0:
        ba, bb= a, b
        continue
    if ba<b:
        continue
    else:
         ba, bb = a, b
         r += 1
print(r)
```

```python
# s261199344
n = int(input())

l = []
for _ in range(n):
    tmp = list(map(int,input().split()))
    l.append([tmp[0] - tmp[1],tmp[0] + tmp[1]])

l.sort()
l = l[::-1]
now = l[0][0]
ans = 1
for i in range(1,n):
    if now >= l[i][1]:
        now = l[i][0]
        ans += 1

print(ans)
```

### cluster 27: 0% of solutions | same approach? [ ]

`a:sort b:iter b:zip c:comprehension c:for c:sort f:operator.itemgetter m:operator`

```python
# s593160943
from operator import itemgetter
N, *A = map(int, open(0).read().split())
X = [(x-l, x+l) for x, l in zip(*[iter(A)]*2)]
X.sort(key=itemgetter(1))
ans = 0
R = -float('inf')
for l, r in X:
    if R <= l:
        ans += 1
        R = r
print(ans)
```

### cluster 28: 0% of solutions | same approach? [ ]

`a:sort b:max c:bitwise c:comprehension c:for c:maxmin c:sort f:operator.itemgetter m:operator`

```python
# s577207523
import sys
input = sys.stdin.readline
from operator import itemgetter

N=int(input())
R=[tuple(map(int,input().split())) for i in range(N)]
R2=[(x-y,x+y) for x,y in R]
R2.sort(key=itemgetter(1))

ANS=0
MAX=-1<<31

for l,r in R2:
    if l<MAX:
        ANS+=1
    else:
        MAX=max(MAX,r)

print(N-ANS)
```

### cluster 29: 0% of solutions | same approach? [ ]

`a:sort b:max c:comprehension c:for c:maxmin c:sort f:bisect.bisect_right m:bisect`

```python
# s374746384
import bisect

n = int(input())
robots = []
for _ in range(n):
	x, l = list(map(int, input().split()))
	right_x = x + l
	robots.append([right_x, x, l])

robots.sort()
right_x_list = [x[0] for x in robots]
# 最も右翼がiのときの最大の残せる個数
dp = [0 for _  in range(n + 1)]

for i in range(0, n):
	j = bisect.bisect_right(right_x_list, robots[i][1] - robots[i][2])
	#print(i, j)
	dp[i + 1] = max(dp[j] + 1, dp[i])

print(dp[-1])
```

### cluster 30: 0% of solutions | same approach? [ ]

`a:sort b:pow c:for c:lambda c:sort`

```python
# s111345188
N = int(input())
robot_list = []
for i in range(N):
  X, L = map(int, input().split())
  left_edge = X - L
  right_edge = X + L
  robot_list.append([left_edge, right_edge])

robot_list.sort(key=lambda x: x[1])

res = 0
index = - pow(10, 10)
for i in range(N):
  if robot_list[i][0] >= index:
    index = robot_list[i][1]
    res += 1

print(res)
```

### cluster 31: 0% of solutions | same approach? [ ]

`a:sort c:bitwise c:for c:lambda c:sort`

```python
# s168072110
import sys
INF = 1 << 60
MOD = 10**9 + 7 # 998244353
sys.setrecursionlimit(2147483647)
input = lambda:sys.stdin.readline().rstrip()
def resolve():
    A = []
    for _ in range(int(input())):
        x, l = map(int, input().split())
        A.append((x - l, x + l))

    A.sort(key = lambda x : x[1])
    ans = 0
    now = -INF
    for l, r in A:
        if now <= l:
            now = r
            ans += 1
    print(ans)
resolve()
```

### cluster 32: 1% of solutions | same approach? [ ]

`a:sort c:comprehension c:for c:lambda c:slice c:sort m:collections m:itertools m:math`

```python
# s087903956
import sys
import math
import itertools
import numpy
import collections

rl = sys.stdin.readline

n = int(rl())
se = []
for _ in range(n):
    x, r = map(int, rl().split())
    start, end = x-r, x+r
    se.append([start, end])
se.sort(key=lambda x: x[1])

cur = se[0][0]
cnt = 0
for i in se:
    if cur <= i[0] <= i[1]:
        cur = i[1]
        cnt += 1
print(cnt)
```

```python
# s497769165
import sys, math
def input():
    return sys.stdin.readline()[:-1]
from itertools import permutations, combinations
from collections import defaultdict, Counter
from math import factorial

sys.setrecursionlimit(10**7)
N = int(input())
XL = [list(map(int, input().split())) for _ in range(N)]

itv = []
for xl in XL:
    itv.append([xl[0]-xl[1], xl[0]+xl[1]])
itv.sort(key=lambda x: x[1])

ans = 0
tt = -1 * (10**9 + 10)
for itvi in itv:
    if tt <= itvi[0]:
        ans += 1
        tt = itvi[1] 

print(ans)
```

### cluster 33: 0% of solutions | same approach? [ ]

`a:sort c:comprehension c:for c:lambda c:sort f:copy.copy m:collections m:copy m:itertools m:pprint`

```python
# s928202079
import sys
readline = sys.stdin.buffer.readline

from collections import deque
from copy import copy,deepcopy
from itertools import permutations,combinations
from pprint import pprint

def myinput():
    return map(int,input().split())

def mycol(data,col):
    return [ row[col] for row in data ]

def mysort(data,col):
    return data.sort(key=lambda x:x[col],reverse=True)

n = int(input())
xl = [ list(myinput()) for _ in range(n) ]
# print(xl)

ls = []
for i in range(n):
    x = xl[i][0]
    l = xl[i][1]
    s = x - l
    e = x + l
    d = [s,e]
    ls.append(d)
# print(ls)
ls.sort(key=lambda x:x[1],reverse=False)
# print(ls)

count = 0
e = -1*float("inf")
for i in range(n):
    ns,ne = ls[i]
    if ns>=e:
        count += 1
        e = copy(ne)
    else:
        pass

print(count)
```

### cluster 34: 0% of solutions | same approach? [ ]

`a:sort c:comprehension c:for c:nested_loop c:slice c:sort f:operator.itemgetter m:operator`

```python
# s182663081
# 入力が10**5とかになったときに100ms程度早い
import sys
read = sys.stdin.readline


def read_ints():
    return list(map(int, read().split()))


def read_a_int():
    return int(read())


def read_matrix(H):
    '''
    H is number of rows
    '''
    return [list(map(int, read().split())) for _ in range(H)]


def read_map(H):
    '''
    H is number of rows
    文字列で与えられた盤面を読み取る用
    '''
    return [read()[:-1] for _ in range(H)]


def read_col(H, n_cols):
    '''
    H is number of rows
    n_cols is number of cols

    A列、B列が与えられるようなとき
    '''
    ret = [[] for _ in range(n_cols)]
    for _ in range(H):
        tmp = list(map(int, read().split()))
        for col in range(n_cols):
            ret[col].append(tmp[col])

    return ret


# 区間スケジューリングか？
N = read_a_int()
ST = []
for _ in range(N):
    x, l = read_ints()
    ST.append((x - l, x + l))

from operator import itemgetter
ST.sort(key=itemgetter(1))

# 区間スケジューリングを適応していく
pret = ST[0][1]
ans = 0
for s, t in ST:
    if s < pret:
        continue
    ans += 1
    pret = t
print(ans + 1)
```

### cluster 35: 0% of solutions | same approach? [ ]

`a:sort c:comprehension c:for c:sort m:pprint`

```python
# s509374309
from pprint import pprint


n = int(input())

xl = [list(map(int,input().split())) for _ in range(n)]

#2次元配列リストのソートでは0番目の要素が比較されるとのこと。
#https://note.nkmk.me/python-list-2d-sort/
#xl.sort()

robot_area = []

for i in range(n):
    startpoint = xl[i][0] - xl[i][1]
    endpoint = xl[i][0] + xl[i][1]
    #この後のsortのことを考えて、endpointを0番目の要素とする。
    robot_area.append([endpoint,startpoint])

robot_area.sort()

counter = 0

#初期値は負の無限大とする。
before_point = -float('inf')

for j in range(n):
    #開始エリアが前回の終了エリアより大きければOK
    if robot_area[j][1] >= before_point:
        counter += 1
        before_point = robot_area[j][0]
    else:
        pass

print(counter)
```

### cluster 36: 0% of solutions | same approach? [ ]

`a:sort c:dict c:for c:lambda c:sort`

```python
# s271364063
n = int(input())
ans = 1
a = []
d = {}
for i in range(n):
  x,l = map(int, input().split())
  a.append((x+l,x-l))
if n == 1:
  print(ans)
else:
  a.sort(key=lambda x:(x[0],x[1]))
  gl = a[0][0]
  st = a[0][1]
  for i in range(1,n):
    if gl<=a[i][1]:
      ans += 1
      gl = a[i][0]
  print(ans)
```

### cluster 37: 1% of solutions | same approach? [ ]

`a:sort c:for c:lambda c:nested_loop c:sort c:while`

```python
# s002690753
def main():

    N = int(input())
    interval = []
    for _ in range(N):
        X, L = map(int, input().split())
        interval.append([X-L, X+L])
    interval.sort()
    cnt = 0
    i = 0
    while i < N:
        a, b = interval[i]
        cnt += 1
        i += 1
        while i < N and interval[i][0] < b:
            if interval[i][1] < b:
                a, b = interval[i]
            i += 1
    return cnt


if __name__ == '__main__':
    print(main())
```

```python
# s834648379
n=int(input())

selist=[]
for i in range(n):
    tmpx,tmpl = map(int,input().split())
    selist.append([tmpx-tmpl,tmpx+tmpl])

selist.sort(key=lambda x:x[1])


maeindex=0
maeza=selist[0][0]-1
robnum=0
finishflag=True



while finishflag:
	for i in range(maeindex,n):
		if selist[i][0] >= maeza:
			maeindex=i
			robnum+=1
			maeza=selist[i][1]
			break
		if i == n-1:
			finishflag=False


print(robnum)
```

### cluster 38: 0% of solutions | same approach? [ ]

`a:sort c:for c:lambda c:sort c:while f:collections.deque f:collections.deque.popleft m:collections`

```python
# s978671892
from collections import deque
N = int(input())
L = []
for _ in range(N):
  x, l = map(int, input().split())
  L.append([x-l, x+l])
L.sort(key=lambda x: x[1])
L = deque(L)
s, ans = -10**8, 0
while L:
  l = deque.popleft(L)
  if s<=l[0]:
    ans += 1
    s = l[1]
print(ans)
```

### cluster 39: 0% of solutions | same approach? [ ]

`a:sort c:for c:lambda c:sort m:bisect`

```python
# s965342305
#!python3

iim = lambda: map(int, input().rstrip().split())

from bisect import bisect_left

def resolve():
    N = int(input())
    #S = [list(iim()) for i in range(N)]
    MX = 10**9
    S = []
    for i in range(N):
        x, l = iim()
        i = x - l
        if i < 0:
            i = 0
        j = x + l
        if j > MX:
            j = MX

        a = [i, j]
        S.append(a)
    S.sort()

    ans = 0
    last = MX+1
    n = 1
    for x, y in S:
        if y < last:
            last = y
        elif last <= x:
            n += 1
            last = y

    print(n)






if __name__ == "__main__":
    resolve()
```

### cluster 40: 0% of solutions | same approach? [ ]

`a:sort c:for c:lambda c:sort m:collections m:math`

```python
# s679332753
import math,sys
from collections import Counter, defaultdict, deque
from sys import stdin, stdout
input = stdin.readline
lili=lambda:list(map(int,sys.stdin.readlines()))
li = lambda:list(map(int,input().split()))
#for deque append(),pop(),appendleft(),popleft(),count()
I=lambda:int(input())
S=lambda:input().strip()
mod = 1000000007

n=I()
a=[]
b=[]
for i in range(n):
    x,l=li()
    a.append([x-l,x+l])
a.sort()
l,r=a[0][0],a[0][1]
#print(a)
c=0
d=0
for i in range(1,n):
    k=a[i]
    p,q=k[0],k[1]
    if(l<=p and r>=q):
        l,r=p,q
        c+=1
    elif(r<p):
        l,r=p,q
    elif(r==p):
        l,r=p,q
    else:
        c+=1


print(n-c)
```

### cluster 41: 0% of solutions | same approach? [ ]

`b:enumerate b:iter b:max b:sorted c:dict c:for c:lambda c:maxmin c:nested_loop c:sort m:bisect m:collections`

```python
# s229972872
''' Hey stalker :) '''
INF = 10**10
def main():
    #print = out.append
    ''' Cook your dish here! '''
    n = get_int()
    points = defaultdict(list)
    dp = [0]
    for _ in range(n):
        x, l = get_list()
        points[x+l].append(max(0, x-l))
        if max(0, x-l) not in points:
            points[max(0, x-l)] = []
    indexOfPoint = {0: 0}
    for i, point in enumerate(sorted(points)):
        indexOfPoint[point] = i+1
        dp.append(dp[-1])
        for cp in points[point]:
            dp[-1] = max(dp[-1], 1 + dp[indexOfPoint[cp]])
        continue
    print(dp[-1])


''' Pythonista fLite 1.1 '''
import sys
from collections import defaultdict, Counter
from bisect import bisect_left, bisect_right
#from functools import reduce
#import math
input = iter(sys.stdin.buffer.read().decode().splitlines()).__next__
out = []
get_int = lambda: int(input())
get_list = lambda: list(map(int, input().split()))
main()
#[main() for _ in range(int(input()))]
#print(*out, sep='\n')
```

### cluster 42: 0% of solutions | same approach? [ ]

`b:iter b:sorted b:zip c:comprehension c:for c:lambda c:sort`

```python
# s829176641
_, *_XL = open(0).read().split()

XL = list(zip(*[map(int, iter(_XL))]*2))

ans = 0
t = -10**10 # 数直線のマイナス方向からスタートする

arms = [(X-L, X+L) for X, L in XL]
arms_sorted = sorted(arms, key=lambda k:k[1])

ans = 0

for s, e in arms_sorted:
    if t <= s:
        t = e
        ans += 1
        
print(ans)
```

### cluster 43: 0% of solutions | same approach? [ ]

`b:max b:reversed b:sorted c:comprehension c:for c:maxmin c:sort`

```python
# s769285500
n=int(input())
A=[list(map(int,input().split())) for i in range(n)]
B=[]
for i in range(n):
    B.append([A[i][0]-A[i][1],A[i][0]+A[i][1]])
B=sorted(B)
point=B[0][1]
a,b=1,1
for i in range(1,n):
    if B[i][0]>=point:
        point=B[i][1]
        a +=1

point=B[-1][0]
for i in reversed(range(0,n-1)):
    if B[i][1]<=point:
        point=B[i][0]
        b +=1

print(max(a,b))
```

### cluster 44: 1% of solutions | same approach? [ ]

`b:min b:sorted c:comprehension c:for c:maxmin c:sort`

```python
# s057645262
N = int(input())
XL = sorted([list(map(int, input().split())) for _ in range(N)])

remove = 0
reach = 0

for i in range(N):
    r = XL[i]
    right = r[0] + r[1]
    left = r[0] - r[1]

    if i == 0:
        reach = right
        continue

    if reach > left:
        reach = min(reach, right)
        remove += 1
    else:
        reach = right

print(N - remove)
```

```python
# s373851188
n = int(input())
li_a = []
for i in range(n):
  a = list(map(int, input().split()))
  li_a.append(a)
li = list(sorted(li_a))
ans = 0
b = li[0][0] + li[0][1]
for i in range(n-1):
  if li[i+1][0] - li[i+1][1] >= b:
    b = li[i+1][0] + li[i+1][1]
  else:
    b = min(b, li[i+1][0]+li[i+1][1])
    ans += 1
print(n-ans)
```

### cluster 45: 0% of solutions | same approach? [ ]

`b:min c:for c:maxmin f:heapq.heappop f:heapq.heappush m:heapq`

```python
# s172087809
import heapq
n = int(input())
robots = []
for _ in range(n):
    robot = tuple(map(int, input().split()))
    heapq.heappush(robots, robot)

robot = heapq.heappop(robots)
max_right = robot[0] + robot[1]
del_count = 0
for i in range(len(robots)):
    robot = heapq.heappop(robots)
    if max_right > robot[0] - robot[1]:
        del_count += 1
        max_right = min(max_right, robot[0] + robot[1])
    else:
        max_right = robot[0] + robot[1]
print(n-del_count)
```

### cluster 46: 0% of solutions | same approach? [ ]

`b:next b:sorted c:bitwise c:comprehension c:for c:generator c:lambda c:nested_loop c:sort`

```python
# s351350341
#!/usr/bin/env python3
import sys
sys.setrecursionlimit(10000000)
INF = 1<<32


def solve(N: int, X: "List[int]", L: "List[int]"):
    s = [X[i]-L[i] for i in range(N)]
    e = [X[i]+L[i] for i in range(N)]
    se = [[s[i],e[i]] for i in range(N)]
    se = sorted(se, key=lambda x:x[1])

    ans = [se[0]]

    for i in range(1, N):
        if se[i][0] < ans[-1][1]:
            continue
        else:
            ans.append(se[i])

    # print(ans)
    print(len(ans))

    return



def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    X = [int()] * (N)  # type: "List[int]"
    L = [int()] * (N)  # type: "List[int]"
    for i in range(N):
        X[i] = int(next(tokens))
        L[i] = int(next(tokens))
    solve(N, X, L)

if __name__ == '__main__':
    main()
```

### cluster 47: 0% of solutions | same approach? [ ]

`b:sorted b:zip c:for c:sort`

```python
# s507231775
N = int(input())

s_p, e_p = [0] * N, [0] * N
for i in range(N):
    X, L = map(int, input().split())
    s_p[i] = X - L
    e_p[i] = X + L

# sort by end point
c = sorted(zip(e_p, s_p))
e_p, s_p = zip(*c)

# greedy
e = -float('inf')
count = 0
for i in range(N):
    if s_p[i] >= e:
        count += 1
        e = e_p[i]
print(count)
```

### cluster 48: 0% of solutions | same approach? [ ]

`b:sorted c:for c:lambda c:sort m:collections m:heapq m:itertools m:math m:time`

```python
# s979427760
import sys
import itertools
# import numpy as np
import time
import math
import heapq
from collections import defaultdict
from collections import Counter
sys.setrecursionlimit(10 ** 7)
 
INF = 10 ** 18
MOD = 10 ** 9 + 7
read = sys.stdin.buffer.read
readline = sys.stdin.buffer.readline
readlines = sys.stdin.buffer.readlines

# map(int, input().split())

N = int(input())
A = [0] * N
for i in range(N):
    x, l = map(int, input().split())
    A[i] = (x - l, x + l)
A = sorted(A, key=lambda x: x[1])

last = -INF
ans = 0
for l, r in A:
    if l < last:
        continue
    ans += 1
    last = r
print(ans)
```

### cluster 49: 0% of solutions | same approach? [ ]

`b:sorted c:for c:lambda c:sort m:copy m:numpy`

```python
# s784010171
import copy
import numpy as np
n=int(input())
xl=[]
for i in range(n):
    x,l = map(int,input().split())
    xl.append([x-l,l+x])
#print(xl)
xl = sorted(xl, key=lambda x: x[0],reverse=True)
#print(xl)

ans=0
r=2*(10**9+1)
for i in range(n):
  if xl[i][1]>r:
    continue
  if xl[i][0]<=r:
    r=xl[i][0]
    #print("r",r)
    ans+=1
print(ans)
```

### cluster 50: 0% of solutions | same approach? [ ]

`b:sorted c:for c:lambda c:sort m:itertools m:numpy m:operator`

```python
# s151121357
from itertools import groupby
from operator import itemgetter
import numpy as np
N = int(input())
arm = []
for i in range(N):
  x, l = map(int, input().split())
  a = [x-l, x+l]
  arm.append(a)
arm = sorted(arm, key=lambda x: x[1])
now = arm[0][1]
count = 1
for i in range(1,N):
  if now <= arm[i][0]:
    count += 1
    now = arm[i][1]
print(count)
```

### cluster 51: 0% of solutions | same approach? [ ]

`b:sorted c:for c:slice c:slice_step c:sort`

```python
# s192278739
n=int(input())
l=[]
for i in range(n):
  x,y=map(int,input().split())
  l.append([x-y,x+y])
count=0
l=sorted(l)
l=l[::-1]
count+=1
now=l[0][0]
for i in range(1,n):
  if now>=l[i][1]:
    now=l[i][0]
    count+=1
  else:
    pass
print(count)
```

### cluster 52: 0% of solutions | same approach? [ ]

`b:sorted c:for c:sort m:collections`

```python
# s063459926
#設定
import sys
input = sys.stdin.buffer.readline

#ライブラリインポート
from collections import defaultdict

#入力受け取り
def getlist():
	return list(map(int, input().split()))

#処理内容
def main():
	N = int(input())
	S = []
	for i in range(N):
		X, L = getlist()
		S.append([X + L, X - L])
	S = sorted(S)
	# print(S)
	ans = 1
	val = S[0][0]
	for i in range(1, N):
		if S[i][1] >= val:
			ans += 1
			val = S[i][0]
	print(ans)
	


if __name__ == '__main__':
	main()
```

### cluster 53: 0% of solutions | same approach? [ ]

`c:comprehension c:for f:numpy.argsort f:numpy.array f:numpy.zeros m:numpy`

```python
# s742951540
import numpy as np

N = int(input())
XL = np.array([list(map(int, input().split())) for _ in range(N)])

A = np.zeros([N, 2])

A[:, 0] = XL[:, 0] - XL[:, 1]
A[:, 1] = XL[:, 0] + XL[:, 1]

A = A[np.argsort(A[:, 1])]

cnt = 0
right = A[0, 0] - 1

for aa in A:
    if right > aa[0]:
        continue
    else:
        cnt += 1
        right = aa[1]

print(cnt)
```

### cluster 54: 0% of solutions | same approach? [ ]

`c:for f:heapq.heapify f:heapq.heappop f:heapq.heappush m:heapq`

```python
# s078370433
import heapq
N = int(input())

hq = []
heapq.heapify(hq)  # リストhqのheap化
for i in range(N):
    X, L = map(int, input().split())
    heapq.heappush(hq, (X+L, X-L))  # heap化されたリストhqに要素xを追加

T = -10**10
ans = 0
for i in range(N):
    t, s = heapq.heappop(hq)  # heap化されたリストhqから最小値を削除＆その最小値を出力
    # print(t, s, T)
    if s >= T:
        ans += 1
        T = t
print(ans)
```

### cluster 55: 0% of solutions | same approach? [ ]

`c:for f:numpy.argsort f:numpy.zeros m:numpy`

```python
# s401046241
import numpy as np

n=int(input())

Z=np.zeros((n,4))
for i in range(n):
    Z[i][0],Z[i][1]=map(int, input().split())
    Z[i][2]=Z[i][0]+Z[i][1]
    Z[i][3]=Z[i][0]-Z[i][1]
Z2=Z[np.argsort(Z[:,2])]

ans=1
border=Z2[0][2]
for i in range(1,n):
    if Z2[i][3]>=border:
        ans+=1
        border=Z2[i][2]

print(ans)
```

## p02572 (300 solutions, 53 clusters)

### cluster 0: 30% of solutions | same approach? [ ]

`b:sum c:for`

```python
# s481999559
N=int(input())
A=list(map(int,input().split()))

mod=10**9+7

sumA=sum(A)

ans=0
for i in range(N):
    ans+=(A[i]*(sumA-A[i]))

ans=ans//2
print(ans%mod)
```

```python
# s670586633
N = int(input())
A = list(map(int, input().split()))

sum1 = sum(A)
sum2 = 0
for i in range(N-1):
    sum1 -= A[i]
    sum2 += A[i] * sum1
print(sum2 % (10 ** 9 + 7))
```

### cluster 1: 26% of solutions | same approach? [ ]

`c:for`

```python
# s198509935
N = int(input())
A = list(map(int, input().split()))

B = []
b = 0
e = 10 ** 9 + 7

for i in range(N - 1):
    b += A[N - 1 - i]
    b = b % e
    B.append(b)

result = 0

for i in range(N - 1):
    result += A[i] * B[N - 2 - i]
    result = result % e

print(result)
```

```python
# s369129019
N = int(input())
nums = list(map(int,input().split()))

total = 0
sums = []
tmp = 0

for i in range(1, N):
    tmp += nums[N-i]
    sums.append(tmp)

for i in range(N-1):
    a = nums[i]
    b = sums[N-(i+2)]
    total += a*sums[N-(i+2)]

print(total % (1000000000+7))
```

### cluster 2: 4% of solutions | same approach? [ ]

`b:sum c:comprehension c:for`

```python
# s352753539
n=int(input())
a=[int(x) for x in input().split()]
m=10**9+7
s=sum(a)
ans=0
for i in range(n-1):
  s-=a[i]
  ans+=a[i]*s
  ans%=m
ans%=m
print(ans)
```

```python
# s780056545
N = int(input())
A = [int(i) for i in input().split()]
mod = 10**9 + 7
sum_A = sum(A)
ans = 0
for i in A:
  ans += i * (sum_A := sum_A - i) % mod
  
print(ans % mod)
```

### cluster 3: 4% of solutions | same approach? [ ]

`c:comprehension c:for`

```python
# s308185484
def resolve():
    '''
    code here
    '''
    N = int(input())
    As = [int(item) for item in input().split()]

    memo = As[0]
    res = 0
    for i in range(N-1):
        res += (memo * As[i+1])%(10**9 + 7)
        memo += As[i+1]

    print(res % (10**9 + 7))


if __name__ == "__main__":
    resolve()
```

```python
# s769243812
n = int(input())
mod = 1000000007
a = [int(i) for i in input().split()]
s = 0
for i in range(n):
    s += a[i]%mod
    s %= mod
ans = 0
for i in range(n-1):
    s -= a[i]
    s %= mod
    ans += a[i]*s%mod
    ans %= mod    
print(ans)
```

### cluster 4: 3% of solutions | same approach? [ ]

`b:sum c:comprehension`

```python
# s722270060
# coding: utf-8
# Your code here!
import sys
readline = sys.stdin.readline
read = sys.stdin.read

n,*a = map(int,read().split())

MOD = 10**9+7
i2 = (MOD+1)//2


r = sum(a)
r *= r
r -= sum(i*i for i in a)

r *= i2
print(r%MOD)
```

```python
# s945142349
n=int(input()) 
a=[int(x) for x in input().split()] 
x=sum(a)**2 
y=sum([x**2 for x in a]) 
z=(x-y)//2 
mod=10**9+7
print(z%mod )
```

### cluster 5: 3% of solutions | same approach? [ ]

`b:pow b:sum c:for`

```python
# s466512703
N=int(input())
A=list(map(int,input().split()))
Mod=10**9+7
two_inverse=pow(2,Mod-2,Mod)

X=sum(A)%Mod

Y=0
for a in A:
    Y+=a*a
    Y%=Mod

print(((X*X-Y)*two_inverse)%Mod)
```

```python
# s681234049
n = int(input())
list_A = list(map(int, input().split()))
s = sum(list_A)
ans = 0
mod = pow(10, 9) + 7

for i in range(n):
    s -= list_A[i]
    ans += list_A[i] * (s % mod)
    ans %= mod

print(ans)
```

### cluster 6: 3% of solutions | same approach? [ ]

`b:sum c:for c:slice`

```python
# s939481705
n = int(input())
nums = list(map(int, input().split()))
total = sum(nums[1:])
ans = 0
for i in range(n-1):
    ans += nums[i] * total
    total -= nums[i+1]
print(ans%(10**9+7))
```

```python
# s735285150
n = int(input())
A = [*map(int, input().split())]
MOD = (10**9)+7
sum_a = sum(A)
ans = 0
for a in A[:n-1]:
    sum_a -= a
    ans += a * sum_a
    ans %= MOD
print(ans)
```

### cluster 7: 2% of solutions | same approach? [ ]

`b:sum c:lambda`

```python
# s325868453
N = int(input())
A = list(map(int,input().split()))

proA = map(lambda x: x**2, A)

S = ((sum(A)**2-sum(proA))//2)

print(S%(10**9+7))
```

```python
# s053419177
n = int(input())

a = list(map(int, input().split()))

S = sum(a)

S2 = sum(map(lambda x: x * x, a ))

ans = (S * S - S2) // 2 % 1000000007
print(ans)
```

### cluster 8: 3% of solutions | same approach? [ ]

`c:for f:itertools.accumulate m:itertools`

```python
# s711370615
from itertools import accumulate

N = int(input())
A = list([int(x) for x in input().split()])
check = list(accumulate(A))

MOD = 10**9 + 7

result = 0
for i in range(N):
    result += (A[i] * (check[N-1] - check[i]))
    result %= MOD

print(result)
```

```python
# s166756750
from itertools import accumulate
N = int(input())
A = list(map(int,input().split()))
AA = list(accumulate(A))
MOD = 10**9+7
ans = 0

for i in range(N):
  ans += (A[i]*(AA[-1]-AA[i]))%MOD
print(ans%MOD)
```

### cluster 9: 2% of solutions | same approach? [ ]

`b:pow c:for`

```python
# s875474901
N = int(input())
A = list(map(int, input().split()))

P = 10**9 + 7

ans = 0
tmp = 0
for num in A:
    tmp += num
    tmp %= P
for num in A:
    ans += (num*tmp)%P
    ans -= pow(num, 2, P)
    ans %= P

ans = ans * pow(2, P-2, P)
ans %= P
print(ans)
```

```python
# s252061769
n=int(input())
l=list(map(int,input().split()))
mod=pow(10,9)+7
su=0
ans=0
for i in range(n-1,-1,-1):
	ans=(ans+((l[i]%mod)*(su%mod))%mod)%mod
	su+=l[i]
print(ans)
```

### cluster 10: 1% of solutions | same approach? [ ]

`a:reverse c:for`

```python
# s381018329
MOD = 10**9+7

n = int(input())
a = list(map(int, input().split()))

arr = [a[-1]]
for i in range(len(a)-2,-1,-1):
    arr += [arr[-1] + a[i]]

arr.reverse()
ans = 0
for i in range(len(a)-1):
    
    ans += (a[i] * (arr[i]-a[i]))%MOD
   
print(ans%MOD)
```

```python
# s368544387
def main():
    n = int(input())
    a = list(map(int, input().split()))
    a.reverse()
    
    temp = 0
    a_sum = []

    for i in range(len(a)):
        temp += a[i]
        a_sum.append(temp)

    total = 0
    a_sum.reverse()
    a.reverse()

    for i in range(1, len(a_sum)):
        total += a[i-1]*a_sum[i]
    
    print(total % (10**9+7))

if __name__ == '__main__':
    main()
```

### cluster 11: 1% of solutions | same approach? [ ]

`c:for c:while`

```python
# s282434321
mod = 10**9 + 7
def solve():
    n = int(input())
    a = list(map(int, input().split()))
    s = 0
    ans = 0
    for i in range(n):
        ans = (ans + s * a[i]) % mod
        s += a[i]
    print(ans)
t = 1
while t > 0:
    solve()
    t -= 1
```

```python
# s968580368
n = int(input())
elems = []
pref = []
raw = input().split(" ")
idx = 0
while(idx < n):
    elem = int(raw[idx]);
    elems.append(elem)
    if(idx == 0):
        pref.append(elems[idx])
    else:
        pref.append(pref[idx - 1] + elem)
    idx += 1

sum = 0
for idx in range(n):
    sum += elems[idx] * (pref[n - 1] - pref[idx])

print(sum%1000000007)
```

### cluster 12: 1% of solutions | same approach? [ ]

`b:enumerate b:sum c:for`

```python
# s743788912
N = int(input())
A = list(map(int, input().split()))

mod = 10**9 + 7

s = sum(A)
ans = 0
for i, a in enumerate(A):
    s -= a
    ans = (ans + s * a) % mod

print(ans)
```

```python
# s440492762
def probC():
    N = input()
    A = list(map(int, input().split()))

    sum_tail = sum(A)

    total = 0
    for idx, i in enumerate(A):
        sum_tail -= A[idx]
        if idx + 1 == len(A):
            break
        total += i * sum_tail
    print(total % (10**9 + 7))


def main():
    probC()


if __name__ == '__main__':
    main()
```

### cluster 13: 1% of solutions | same approach? [ ]

`b:pow c:comprehension c:for`

```python
# s135591914
N=int(input())
A=input().split()
A=[int(i) for i in A]
S=0
A_sum=0
for i in range(N):
    A_sum+=A[i]
    

B=A_sum
for i in range(N):
    B-=A[i]
    S+=A[i]*B

print(S%(pow(10,9)+7))
```

```python
# s097979047
#!/usr/bin/env python3

import sys

DEBUG = False


def read(t):
    return t(sys.stdin.readline().rstrip())


def read_list(t, sep=" "):
    return [t(s) for s in sys.stdin.readline().rstrip().split(sep)]


def dprint(*args, **kwargs):
    if DEBUG:
        print(*args, **kwargs)
    return


MOD = int(1e9 + 7)


def mod_inv(a, b, mod):
    return (a * pow(b, mod - 2, mod)) % mod


def solve(as_):
    all_sum = 0
    for a in as_:
        all_sum = (all_sum + a) % MOD
    ans_x2 = 0
    for i in range(0, len(as_)):
        ans_x2 = (
            ans_x2 + ((MOD + (all_sum - as_[i]) % MOD) % MOD) * as_[i] % MOD) % MOD

    return mod_inv(ans_x2, 2, MOD)


def main():
    _n = read(int)
    as_ = read_list(int)
    print(solve(as_))


if __name__ == "__main__":
    main()
```

### cluster 14: 1% of solutions | same approach? [ ]

`b:reversed c:for`

```python
# s106141224
N = int(input())
X = list(map(int, input().split()))
MOD = 10 ** 9 + 7

cnt = [0] * (N + 1)
for i in reversed(range(N)):
    cnt[i] = cnt[i + 1] + X[i] % MOD

res = 0
for i in range(N):
    res += X[i] * cnt[i + 1] % MOD
    res %= MOD
print(res)
```

```python
# s554621132
n = int(input())
a = list(map(int, input().split()))
mod = 10**9+7

ans = 0

sum_j = [0] * n
sum_tmp = 0

for i in reversed(range(n)):
    sum_tmp += a[i]
    sum_j[i] = sum_tmp

for i in range(n-1):
    ans += a[i] * sum_j[i+1] % mod

print(ans % mod)
```

### cluster 15: 1% of solutions | same approach? [ ]

`b:sum c:for m:itertools`

```python
# s179299122
import itertools
n = int(input())
a = list(map(int,input().split()))
mod = 1000000007

total = 0
for i in range(len(a)-1):
    if(i == 0):
        before_sum = sum(a) - a[i]
    else:
        before_sum -= a[i]
    total += a[i] * (before_sum) 


print(total%mod)
```

```python
# s586008243
from sys import stdin
import itertools
def main():
    number = int(input())
    num_list = list(map(int, stdin.readline().split()))
    num_list_sum = sum(num_list)
    total = 0
    for i in range(number):
        num_list_sum -= num_list[i]
        total += num_list[i] * num_list_sum
    print(total % (10**9+7))
if __name__ == '__main__':
    main()
```

### cluster 16: 1% of solutions | same approach? [ ]

`c:for c:slice c:slice_step f:itertools.accumulate m:itertools`

```python
# s310825808
from itertools import accumulate
mod = 10**9 + 7
n, *A = map(int, open(0).read().split())
B = [b % mod for b in accumulate(A[::-1])][::-1][1:]
s = 0
for a, b in zip(A, B):
  s += a*b
  s %= mod
print(s)
```

```python
# s166584955
from itertools import accumulate
N=int(input())
A=list(map(int,input().split()))
p=10**9+7
ans=0
B=list(accumulate(A[::-1]))
for i,value in enumerate(A):
    if i==(N-1):
        break
    ans+=((value%p)*(B[-2-i]%p))%p
    ans=ans%p
print(ans)
```

### cluster 17: 1% of solutions | same approach? [ ]

`c:for f:copy.deepcopy m:copy`

```python
# s232961915
from copy import deepcopy

N = int(input())
A = list(map(int,input().split()))

B = deepcopy(A)

for i in range(N-1):
    B[i+1] += B[i]

ans = 0

for i in range(N):
    ans += A[i]*(B[-1]-B[i])

print(ans%(10**9+7))
```

```python
# s936025314
import copy
mod=10**9+7
def calc(nums,n):
    if n==2:
        return ((nums[0]%mod)*(nums[1]%mod))%mod
    cpy=copy.deepcopy(nums)    
    save=nums[n-2]
    nums[n-2]=nums[n-1]
    for i in range(n-3,-1,-1):
        s=nums[i]%mod
        nums[i]=(save%mod+nums[i+1]%mod)%mod
        save=s%mod
       
    ans=0  
    
    for i in range(n-1):
        ans=((ans%mod)  +  ((cpy[i]%mod)*(nums[i]%mod))%mod)%mod
    return ans       
    





n=int(input())
nums=list(map(int,input().split()))
print(calc(nums,n))
```

### cluster 18: 0% of solutions | same approach? [ ]

`a:join b:max b:sum c:for c:maxmin c:while f:bisect.bisect_left m:bisect m:collections`

```python
# s230985476
import sys,collections as cl,bisect as bs
sys.setrecursionlimit(100000)
input = sys.stdin.readline
mod = 10**9+7
Max = sys.maxsize
def l(): #intのlist
    return list(map(int,input().split()))
def m(): #複数文字
    return map(int,input().split())
def onem(): #Nとかの取得
    return int(input())
def s(x): #圧縮
    a = []
    if len(x) == 0:
        return []
    aa = x[0]
    su = 1
    for i in range(len(x)-1):
        if aa != x[i+1]:
            a.append([aa,su])
            aa = x[i+1]
            su = 1
        else:
            su += 1
    a.append([aa,su])
    return a
def jo(x): #listをスペースごとに分ける
    return " ".join(map(str,x))
def max2(x): #他のときもどうように作成可能
    return max(map(max,x))
def In(x,a): #aがリスト(sorted)
    k = bs.bisect_left(a,x)
    if k != len(a) and a[k] ==  x:
        return True
    else:
        return False

def pow_k(x, n):
    ans = 1
    while n:
        if n % 2:
            ans *= x
        x *= x
        n >>= 1
    return ans

"""
def nibu(x,n,r):
    ll = 0
    rr = r
    while True:
        mid = (ll+rr)//2

    if rr == mid:
        return ll
    if (ここに評価入れる):
        rr = mid
    else:
        ll = mid+1
"""

n = onem()

a = l()

po = sum(a) % mod

ans = 0

for i in range(n):
    po -= a[i]
    po %= mod
    ans += (po * a[i])
    ans %= mod
print(ans)
```

### cluster 19: 0% of solutions | same approach? [ ]

`a:remove c:for`

```python
# s964190273
N = int(input())
A = list(map(int,input().split()))

sum = 0
B = []
B.append(0)

for t in range(N):
    B.append(A[t] + B[t])
    
B.remove(0)
    
for i in range(N):
    sum += A[i] * (B[N-1] - B[i])
        
print(sum % (10**9+7))
```

### cluster 20: 1% of solutions | same approach? [ ]

`a:reverse b:enumerate c:comprehension c:for c:slice c:slice_step`

```python
# s207987826
N = int(input())
A = [int(s) for s in input().split()]
mod = 10**9+7

wa = 0
wa_list = []
for i in range(N)[::-1]:
    if i == 0:
        break
    wa += A[i]
    wa_list.append(wa)

wa_list.reverse()
ans  = 0
for i in range(N-1):
    seki = A[i]*wa_list[i]
    ans += seki

print(ans % mod)
```

```python
# s233657994
_ = input()
nums = [int(x) for x in input().split(" ")]
res = 0
sums = []
for n in nums[1:][::-1]:
    if sums:
        sums.append(sums[-1]+n)
    else:
        sums.append(n)
sums.reverse()
#print(sums)
for i, ni in enumerate(nums[:-1]):
    res += ni*sums[i]
    res %= 10**9 + 7
print(res)
```

### cluster 21: 0% of solutions | same approach? [ ]

`a:reverse c:for c:slice`

```python
# s753435053
# -*- coding: utf-8 -*-
n = int(input())
a = list(map(int, input().split()))

mod = 10 ** 9 + 7

a.reverse()
cumsum = a[0]
sp = 0

for i in a[1:]:
    sp += (cumsum * i) % mod
    sp %= mod

    cumsum += i
    cumsum %= mod

print(sp)
```

### cluster 22: 0% of solutions | same approach? [ ]

`a:startswith c:for c:slice m:bisect m:collections m:functools m:math`

```python
# s368168737
import bisect
import sys
import math
input = sys.stdin.readline
import functools

from collections import defaultdict

############ ---- Input Functions ---- ############

def inp():
    return(int(input()))
def inlt():
    return(list(map(int,input().split())))
def insr():
    s = input()
    return(list(s[:len(s) - 1]))
def invr():
    return(map(int,input().split()))

############ ---- Solution ---- ############

def diff(S, i, T):
    res = 0
    for j in range(len(T)):
        if S[i + j] != T[j]:
            res += 1
    return res

def solve():
    N = inp()
    AA = inlt()
    M = 10 ** 9 + 7
    s = 0
    res = 0
    for i in range(N - 1, 0, -1):
        s = (s + AA[i]) % M
        res = (res + (AA[i - 1] * s) % M) % M
    return res

    

if len(sys.argv) > 1 and sys.argv[1].startswith("input"):
    f = open("./" + sys.argv[1], 'r')
    input = f.readline

res = solve()
print(str(res))
```

### cluster 23: 0% of solutions | same approach? [ ]

`a:sum c:for c:slice f:numpy.array m:numpy`

```python
# s002133532
import numpy as np
n = int(input())
a = np.array(list(map(int, input().split())))
s=[0]*(n-1)
tmp=0
for i in range(n-1):
    tmp=(tmp+a[(i+1)*-1])%(10**9+7)
    s[(i+1)*-1]=tmp
    
print(int((s*a[:-1]%(10**9+7)).sum()%(10**9+7)))
```

### cluster 24: 0% of solutions | same approach? [ ]

`a:sum f:numpy.array m:numpy`

```python
# s431569783
import numpy as np
N = int(input())
A = list(map(int, input().split()))
M = 10**9+7

A = np.array(A, np.int64)
a1 = A.sum() % M
a1_sq = a1**2 % M
a2 = (A**2 % M).sum() % M
diff = (a1_sq - a2) % M

if diff % 2 == 0:
    print(diff // 2)
else:
    res = (diff + M) // 2 % M
    print(res)
```

### cluster 25: 0% of solutions | same approach? [ ]

`a:tolist c:for f:numpy.array f:numpy.cumsum m:numpy`

```python
# s119432714
def main():
        
    import numpy as np

    N = int(input())
    numbers = list(map(int, input().split()))

    np_numbers = np.array(numbers, np.int64)

    module = 10 ** 9 + 7

    cumsum = np.cumsum(np_numbers)
    cumsum.tolist()
    summ = cumsum[-1]
    ans = 0

    for i in range(N):
        tmp = (summ - cumsum[i]) % module
        ans += ((np_numbers[i] % module) * tmp) % module
        
        ans %= module
        
        
        

    ans %= module

    print(ans)

if __name__ == '__main__':
    main()
```

### cluster 26: 1% of solutions | same approach? [ ]

`b:enumerate c:comprehension c:for c:slice`

```python
# s186118881
N = int(input())
A = [int(i) for i in input().split()]

MOD = 10 ** 9 + 7

tmp = 0
for a in A[1:]:
    tmp += a
    tmp %= MOD

ans = 0
for i in range(N - 1):
    ans += (A[i] * tmp) % MOD
    ans %= MOD

    tmp -= A[i + 1]

print(ans)
```

```python
# s071794243
n = int(input())
a = [int(x) for x in input().split()]
MOD = 10**9 + 7

suma = [0]

for aa in a:
    suma.append((suma[-1] + aa)%MOD)

ans = 0
for i, aa in enumerate(a[:-1]):
    ans += (aa % MOD) * ((suma[-1] - suma[i+1])%MOD)
    ans %= MOD
print(ans)
```

### cluster 27: 0% of solutions | same approach? [ ]

`b:isinstance c:class c:comprehension c:for c:slice c:ternary f:heapq.heapify f:heapq.heappop f:heapq.heappush m:collections m:functools m:heapq m:math m:numpy`

```python
# s075708728
import sys
import numpy as np
from math import ceil as C, floor as F, sqrt
from collections import defaultdict as D, Counter as CNT
from functools import reduce as R
import heapq as HQ

class Heap:
  def __init__(self, data, reverse=False):
    self.reverse = -1 if reverse else 1
    self.data = [self.reverse * d for d in data]
    HQ.heapify(self.data)
  def push(self, x): return HQ.heappush(self.data, self.reverse * x)
  def pop(self): return self.reverse * HQ.heappop(self.data)

ALP = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
alp = 'abcdefghijklmnopqrstuvwxyz'
def _X(): return sys.stdin.readline().rstrip().split(' ')
def _S(ss): return tuple(ss) if len(ss) > 1 else ss[0]
def S(): return _S(_X())
def Ss(): return list(S())
def _I(ss): return tuple([int(s) for s in ss]) if isinstance(ss, tuple) else int(ss)
def I(): return _I(S())
def _Is(ss): return list(ss) if isinstance(ss, tuple) else [ss]
def Is(): return _Is(I())

n = I()
xs = Is()
mod = 1000000007

acc = xs[0]
ans = 0
for x in xs[1:]:
    ans += acc * x
    ans %= mod
    acc += x

print(ans)
```

### cluster 28: 0% of solutions | same approach? [ ]

`b:max b:pow c:for c:lambda c:maxmin`

```python
# s571265436
import sys
input = lambda : sys.stdin.readline().rstrip()
sys.setrecursionlimit(max(1000, 10**9))
write = lambda x: sys.stdout.write(x+"\n")


n = int(input())
a = list(map(int, input().split()))
s1 = 0
s2 = 0
M = 10**9+7
for item in a:
    s1 += item
    s2 += item**2
    s1 %= M
    s2 %= M
ans = (s1**2 - s2)*pow(2, M-2, M)
print(ans%M)
```

### cluster 29: 0% of solutions | same approach? [ ]

`b:next b:sum c:comprehension c:for c:generator c:nested_loop f:itertools.accumulate m:itertools`

```python
# s525902443
#!/usr/bin/env python3
import sys
from itertools import accumulate
MOD = 1000000007  # type: int


def solve(N: int, A: "List[int]"):
    aa = list(accumulate(A))
    #print(aa)
    x = sum(A)
    #print(x)

    ans = 0

    for i in range(N):
        ans += A[i]*(aa[N-1]-aa[i])%MOD
        ans %= MOD
    return print(ans)


# Generated by 1.1.7.1 https://github.com/kyuridenamida/atcoder-tools  (tips: You use the default template now. You can remove this line by using your custom template)
def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    A = [int(next(tokens)) for _ in range(N)]  # type: "List[int]"
    solve(N, A)

if __name__ == '__main__':
    main()
```

### cluster 30: 0% of solutions | same approach? [ ]

`b:pow b:sum c:comprehension`

```python
# s164563548
MOD = int(1e9+7)

N = int(input())
A = list(map(int, input().split()))

dot = sum(A)**2 % MOD
diag = sum(a**2 % MOD for a in A)
answer =  (dot - diag) * pow(2, -1, MOD) % MOD

print(answer)
```

### cluster 31: 0% of solutions | same approach? [ ]

`b:pow c:for c:nested_loop c:while m:bisect m:collections m:fractions m:functools m:heapq m:itertools m:math m:operator`

```python
# s743111491
import sys
import bisect
import itertools
import collections
import fractions
import heapq
import math
from operator import mul
from functools import reduce
from functools import lru_cache


def solve():

    readline = sys.stdin.buffer.readline
    mod = 10 ** 9 + 7
    N = int(input())
    A = list(map(int, input().split()))
    sumnation = 0
    def modinv(a, mod=10 ** 9 + 7):
        return pow(a, mod - 2, mod)
    twoinv = modinv(2, mod)
    for i in A:
        sumnation += (i % mod)
        sumnation %= mod

    ans = pow(sumnation, 2, mod)
    for i in A:
        ans -= pow(i, 2, mod)
        while ans < 0:
            ans += mod
    ans *= twoinv
    ans %= mod
    print(ans)


if __name__ == '__main__':
    solve()
```

### cluster 32: 0% of solutions | same approach? [ ]

`b:reversed c:comprehension c:for`

```python
# s299449138
n = input()
a = [int(num) for num in input().split(" ")]

mod_value = 10**9 + 7

sum = 0
total = 0
for i in reversed(range(1, len(a))):
    sum += a[i]
    total += a[i-1] * sum

print(total%mod_value)
```

### cluster 33: 0% of solutions | same approach? [ ]

`b:reversed c:comprehension c:for m:bisect m:collections m:copy m:heapq m:itertools m:math m:queue m:time`

```python
# s811089402
# coding:utf-8

import sys
import math
import time
#import numpy as np
import collections
from collections import deque
from collections import Counter
import queue
import copy
import bisect
import heapq
import itertools


sys.setrecursionlimit(10**7)
#N, Q = map(int, input().split())
#G = [list(input()) for i in range(H)]
#INF = V * 10001
#A = [int(i) for i in input().split()]
#AB = [list(map(int, input().split())) for _ in range(K)]

N = int(input())
A = [int(i) for i in input().split()]
ans = 0
MO = 10**9+7
SA = [0]*N
SA[N-1] = A[N-1]
for i in reversed(range(1, N)):
    SA[i-1] = SA[i]+A[i-1]

for i in range(N-1):
    ans += A[i]*SA[i+1]%MO

print(ans%MO)
```

### cluster 34: 0% of solutions | same approach? [ ]

`b:sorted c:for c:sort`

```python
# s687354417
n = int(input())

a = list(map(int, input().split()))
a = sorted(a, reverse=True)

sum = 0
mult = 0

for i in a:
  mult += (sum * i) 
  sum += i

print(mult % (10**9 + 7))
```

### cluster 35: 0% of solutions | same approach? [ ]

`b:sum b:zip c:comprehension c:slice f:itertools.accumulate m:itertools`

```python
# s584651454
from itertools import accumulate

mod = 10 ** 9 + 7
input()
l = list(map(int, input().split()))
print(sum(a * b % mod for a, b in zip(list(accumulate(l))[:-1], l[1:])) % mod)
```

### cluster 36: 1% of solutions | same approach? [ ]

`b:sum c:bitwise c:for c:while`

```python
# s881260720
n = int(input())
arr  = input().split(" ")
s = int(arr[-1])
mod = 10**9 +7
ans  = 0

def moduloMultiplication(a, b, mod): 
    res = 0; 
    a = a % mod; 
    while (b): 
        if (b & 1): 
            res = (res + a) % mod; 
        a = (2 * a) % mod; 
  
        b >>= 1;
      
    return res; 

for i in range(len(arr)-2, -1, -1):
    t = int(arr[i])
    ans = (ans+  moduloMultiplication(s,t,mod))%mod
    s = (s+t)
print( ans)
```

```python
# s760668283
N = int(input())
A = list(map(int, input().split()))

mymod = 1000000007

def modpow(a, n):
    res = 1
    while(n > 0):
        if n & 1:
            res = (res*a)%mymod

        a = (a * a)%mymod
        n >>= 1

    return res

def modinv(a, b):
    return (a * modpow(b, mymod-2))%mymod

inv2 = modinv

Ai2_sum = 0
for Ai in A:
    Ai2 = (Ai**2)%mymod
    Ai2_sum = (Ai2_sum + Ai2)%mymod

sumA = sum(A)%mymod
sumA_2 = (sumA**2) % mymod

print(modinv(sumA_2 - Ai2_sum, 2))
```

### cluster 37: 0% of solutions | same approach? [ ]

`b:sum c:comprehension c:lambda`

```python
# s215189799
N = int(input())
A = [int(i) for i in input().split()]
ans = sum(A)**2 - sum(list(map(lambda x : x**2, A)))
print((ans // 2) % (10**9 + 7))
```

### cluster 38: 0% of solutions | same approach? [ ]

`b:sum c:comprehension c:lambda m:bisect m:collections m:copy m:heapq m:itertools m:math m:string`

```python
# s162327741
import bisect, collections, copy, heapq, itertools, math, string, sys
input = lambda: sys.stdin.readline().rstrip() 
sys.setrecursionlimit(10**7)
INF = float('inf')
MOD = 10 ** 9 + 7
def I(): return int(input())
def F(): return float(input())
def SS(): return input()
def LI(): return [int(x) for x in input().split()]
def LI_(): return [int(x)-1 for x in input().split()]
def LF(): return [float(x) for x in input().split()]
def LSS(): return input().split()

def resolve():
    N = I()
    A = LI()

    ans = (sum(A) ** 2 - sum([i ** 2 for i in A])) // 2 % MOD
    print(ans)

if __name__ == '__main__':
    resolve()
```

### cluster 39: 0% of solutions | same approach? [ ]

`b:sum c:comprehension c:walrus`

```python
# s037645379
input();m=10**9+7;s=sum(A:=[*map(int,input().split())]);print(((s*s-sum(a**2for a in A))//2)%m)
```

### cluster 40: 1% of solutions | same approach? [ ]

`b:sum c:for m:bisect m:collections m:copy m:heapq m:itertools m:math m:operator m:os`

```python
# s705524377
import sys
import heapq
import math
import fractions
import bisect
import itertools
from collections import Counter
from collections import deque
from operator import itemgetter
def input(): return sys.stdin.readline().strip()
def mp(): return map(int,input().split())
def lmp(): return list(map(int,input().split()))

mod=10**9+7
n=int(input())
a=lmp()
s=sum(a)%mod
ans=0
for i in range(n):
    s-=a[i]
    s%=mod
    ans+=a[i]*s
    ans%=mod
print(ans)
```

```python
# s939728093
import os
import sys
from collections import defaultdict, Counter
from itertools import product, permutations,combinations, accumulate
from operator import itemgetter
from bisect import bisect_left,bisect
from heapq import heappop,heappush,heapify
from math import ceil, floor, sqrt
from copy import deepcopy
 

def cumsum(xs):
    pass

def main():
    n = int(input())
    alist = list(map(int, input().split()))
    max_num = 10**9 + 7
    ans = 0
    sum_num = sum(alist)

    for i in range(n-1):
        sum_num -= alist[i]
        ans += alist[i] * sum_num
        

    print(ans%max_num)

if __name__ == "__main__":
    main()
```

### cluster 41: 0% of solutions | same approach? [ ]

`b:sum c:for m:bisect m:collections m:copy m:itertools m:math m:string`

```python
# s823272587
import bisect,collections,copy,itertools,math,string
import sys
def I(): return int(sys.stdin.readline().rstrip())
def LI(): return list(map(int,sys.stdin.readline().rstrip().split()))
def S(): return sys.stdin.readline().rstrip()
def LS(): return list(sys.stdin.readline().rstrip().split())
def main():
    n = I()
    a = LI()
    tasi = sum(a)
    num = 10**9+7
    ans = 0
    
    for i in range(n):
        tasi -= a[i]
        tasi %= num
        ans += a[i]*tasi
        ans %= num

    print(ans)
main()
```

### cluster 42: 0% of solutions | same approach? [ ]

`b:sum c:for m:bisect m:collections m:functools`

```python
# s467951014
import collections
from functools import lru_cache
import bisect

INF = float("inf")
ZERO = 0
ONE = 1


def read():
    return input().strip()


def readInt():
    return int(input().strip())


def readList():
    return list(map(int, input().strip().split()))


def solve(N, arr):
    ans = 0
    MOD = 10**9 + 7
    totalSum = sum(arr) % MOD
    currSum = 0

    for num in arr:
        currSum += num
        ans = (ans + num * (totalSum - currSum)) % MOD

    return ans % MOD


N = readInt()
arr = readList()

print(solve(N, arr))
```

### cluster 43: 0% of solutions | same approach? [ ]

`b:sum c:for m:math`

```python
# s412159083
import sys
import math

big = 10 ** 9 + 7

N = int(input())
A = list(map(int, sys.stdin.readline().strip().split()))
sum_A = sum(A)

ans = 0
for i in range(1, len(A)):
    sum_A -= A[i - 1]
    ans += A[i - 1] * sum_A

print(ans % big)
```

### cluster 44: 0% of solutions | same approach? [ ]

`c:comprehension c:for m:bisect m:collections m:copy m:functools m:heapq m:itertools m:math m:operator m:statistics`

```python
# s189001174
from sys import stdin
import sys
import math
from functools import reduce
import functools
import itertools
from collections import deque,Counter,defaultdict
from operator import mul
import copy
# ! /usr/bin/env python
# -*- coding: utf-8 -*-
import heapq
sys.setrecursionlimit(10**6)
# INF =  float("inf")
INF = 10**18
import bisect
import statistics
mod = 10**9+7
# mod = 998244353

P = 10**9 + 7
k = 3
inv_t = [0]+[1]
for i in range(2,k):
  inv_t += [inv_t[P % i] * (P - int(P / i)) % P]

N = int(input())
A = list(map(int, input().split()))
AA = [A[i]**2 % mod for i in range(N)]

ans = 0
b = 0
for i in range(N):
    ans = (ans + A[i]) % mod
    b = (b + AA[i]) % mod
ans = ans % mod
b = b % mod

ans = (ans**2) % mod
ans = (ans - b) % mod

ans = (ans*inv_t[2]) % mod
print(ans)
```

### cluster 45: 0% of solutions | same approach? [ ]

`c:comprehension c:for m:collections m:heapq m:re m:time`

```python
# s400053493
from sys import setrecursionlimit
from collections import Counter
from collections import defaultdict
from collections import deque
from heapq import heapify
from heapq import heappop
from heapq import heappush
from time import time
import re
setrecursionlimit(10**9)
mod=10**9+7
inf=10**18

n=int(input())
a=[int(x) for x in input().split()]
cum_a=[]
for i in range(n):
    if i==0:cum_a.append(a[i])
    else:cum_a.append(cum_a[-1]+a[i])
ans=0
for i in range(n-1):
    ans+=a[i]*(cum_a[n-1]-cum_a[i])
    ans%=mod
     
print(ans)
```

### cluster 46: 0% of solutions | same approach? [ ]

`c:for c:lambda c:ternary m:collections m:heapq m:itertools m:math`

```python
# s533862204
ma = lambda :map(int,input().split())
lma = lambda :list(map(int,input().split()))
tma = lambda :tuple(map(int,input().split()))
ni = lambda:int(input())
yn = lambda fl:print("Yes") if fl else print("No")
import collections
import math
import itertools
import heapq as hq
ceil = math.ceil
n = ni()
A = lma()
mod=10**9+7
tot = 0
for a in A:
    tot = (tot+a)%mod
ans = 0
for a in A:
    tot =(tot-a)%mod
    ans+=(tot*a)%mod
print(ans%mod)
```

### cluster 47: 0% of solutions | same approach? [ ]

`c:for c:lambda f:functools.reduce m:functools`

```python
# s402919762
n=int(input())
A=list(map(int,input().split()))
mod=10**9+7
from functools import reduce
S=reduce(lambda x,y:(x+y)%mod,A)
B=[]
for i in range(n):
    S=(S-A[i])%mod
    B.append(S)
N=0
for i in range(n):
    N=(N+A[i]*B[i])%mod
print(N)
```

### cluster 48: 0% of solutions | same approach? [ ]

`c:for c:nested_loop`

```python
# s411173185
n=int(input())
a=list(map(int,input().split()))
mod=1000000007
ans=0
s=0
for i in range (n-1):
    if i ==0:
        for j in range(i+1,n):
            s=(s+a[j])%mod
    else:
        s-=a[i]
    ans=(ans+(a[i]*(s))%mod)%mod

print(ans)
```

### cluster 49: 0% of solutions | same approach? [ ]

`c:for c:slice c:slice_step`

```python
# s112853467
N = int(input())
A = list(map(int, input().split()))

def solve(N, A):
    MOD = 10**9 + 7
    S = [0] * N
    for i in range(N-1)[::-1]:
        S[i] = (S[i+1]+A[i+1]) % MOD

    # N : 2 * 10 ** 5
    # A[i] * A[j] foreach i, j : i < j
    answer = 0
    for i in range(N):
        #print(A[i], S[i])
        answer += (A[i] * S[i]) % MOD

    return answer % MOD

print(solve(N, A))
```

### cluster 50: 0% of solutions | same approach? [ ]

`c:for f:itertools.accumulate m:cProfile m:collections m:functools m:heapq m:itertools m:math`

```python
# s515302721
from sys import stdin, stdout
import heapq
import cProfile
from collections import Counter, defaultdict, deque
from functools import reduce
import math
from  itertools import accumulate

def get_int():return int(stdin.readline().strip())
def get_tuple():return map(int, stdin.readline().split())
def get_list():return list(map(int, stdin.readline().split()))

n = get_int()
ls = get_list()
mod = 10**9+7
pref_sum = list(accumulate(ls))

ans = 0
for i in range(1,n):
    ans = (ans+ls[i]*(pref_sum[i]-ls[i]))%mod
print(ans)
```

### cluster 51: 0% of solutions | same approach? [ ]

`c:for m:bisect m:collections m:heapq m:io m:itertools m:math m:os m:time`

```python
# s937733318
#: Author - Soumya Saurav
import sys,io,os,time
from collections import defaultdict
from collections import OrderedDict
from collections import deque
from itertools import combinations
from itertools import permutations
import bisect,math,heapq
alphabet = "abcdefghijklmnopqrstuvwxyz"

input = sys.stdin.readline

########################################
n = int(input())
arr = list(map(int , input().split()))
psum = [0]*n
psum[0] = arr[0]
m = 10**9 + 7
for i in range(1,n):
	psum[i] = (psum[i-1] + arr[i])%(m)
ans = 0
for i in range(n-1):
	#print(arr[i],(psum[n-1] - psum[i]))
	ans += arr[i]*(psum[n-1] - psum[i])
	ans = ans % m
print(ans)
```

### cluster 52: 0% of solutions | same approach? [ ]

`c:for m:itertools`

```python
# s856423215
import itertools
N = int(input())
A = list(map(int, input().split()))
ans = 0
sumall = 0
for j in range(N):
    sumall += A[j]
for i in range(N):
    ans += A[i]*(sumall-A[i])
    sumall = sumall - A[i]

print(ans % (10**9+7))
```

## p03389 (178 solutions, 53 clusters)

### cluster 0: 16% of solutions | same approach? [ ]

`a:sort c:sort`

```python
# s280166650
a, b, c = map(int, input().split())
num = [a, b, c]
num.sort()
ans = num[2] - num[1] + int((num[1] - num[0]) / 2) + ((num[1] - num[0]) % 2) * 2
print(ans)
```

```python
# s131288996
a = list(map(int,input().split(" ")))
a.sort()
ans = a[2] - a[1]
a[0] += ans
ans += ((a[2] - a[0])//2)
if (a[2] - a[0])%2 == 1:
	ans += 2

print(ans)
```

### cluster 1: 13% of solutions | same approach? [ ]

`b:sorted c:sort`

```python
# s534713129
lst = map(int, input().split())
lst = sorted(lst)
a, b, c = lst

if (b - a) % 2 == 0:
    ret = (b - a)//2 + (c - b)
else:
    ret = 1 + (b + 1 - a)//2 + (c - b)
print(ret)
```

```python
# s711253122
A, B, C = map(int, input().split(" "))
cnt = 0

if (A%2 == B%2) and (B%2 == C%2):
    pass
else:
    if A%2 == B%2:
        A += 1
        B += 1
        cnt += 1
    elif A%2 == C%2:
        A += 1
        C += 1
        cnt += 1
    else:
        B += 1
        C += 1
        cnt += 1

ABC = sorted([A, B, C])
cnt += (ABC[2] - ABC[1]) // 2
cnt += (ABC[2] - ABC[0]) // 2
print(cnt)
```

### cluster 2: 9% of solutions | same approach? [ ]

`b:max b:sum c:maxmin`

```python
# s255453794
# ANSHUL GAUTAM
# IIIT-D

A,B,C = map(int, input().split())
m = max(A,B,C)
s = sum((m-A,m-B,m-C))
if(s%2 == 0):
	print(s//2)
else:
	print(s//2 + 2)
```

```python
# s201004818
A = list(map(int, input().split()))
M = max(A)
S = sum(A)
M += M % 2 != S % 2
print((3 * M - S) // 2)
```

### cluster 3: 7% of solutions | same approach? [ ]

`b:max c:maxmin`

```python
# s025835147
A, B, C = list(map(int,input().split()))
sum_l = A + B + C
max_l = max(A, B, C)

dif = 3*max_l - sum_l
if dif % 2 == 0:
    print(dif // 2)
else:
    print((dif // 2) + 2)
```

```python
# s956987886
A, B, C = map(int, input().split())
m = max(A, B, C)
x = 3 * m - (A + B + C)
if x % 2 == 1:
    x += 3
print(x // 2)
```

### cluster 4: 8% of solutions | same approach? [ ]

`b:sorted c:sort c:while`

```python
# s792847724
a,b,c=sorted(list(map(int,input().split())))
cnt=0
while b<c:
    a+=1
    b+=1
    cnt+=1
while a<c:
    a+=2
    cnt+=1
print(cnt if a==c else cnt+1)
```

```python
# s326510400
A, B, C = [int(x) for x in input().split()]

count = 0
while B - A >= 2 or C - A >= 2:
    A += 2
    count += 1

while A - B >= 2 or C - B >= 2:
    B += 2
    count += 1

while B - C >= 2 or A - C >= 2:
    C += 2
    count += 1


t = sorted([A, B, C])
if t[0] == t[2]:
    print(count)
elif t[0] == t[1]:
    print(count + 1)
else:
    print(count+2)
```

### cluster 5: 4% of solutions | same approach? [ ]

`a:sort c:sort c:while`

```python
# s250935273
def main():
    A, B, C = map(int, input().split())
    # print(A, B, C)

    L = [A, B, C]
    L.sort()
    c = 0

    while L[0] != L[1] or L[0] != L[2]:
        if L[1] < L[2]:
            L[0] += 1
            L[1] += 1
        elif L[0] < L[2]:
            L[0] += 2
        elif L[0] > L[1]:
            L[1] += 1
            L[2] += 1
        c += 1

    return c


if __name__ == '__main__':
    print(main())
```

```python
# s267715680
lista = list(map(int, input().split()))
lista.sort()

count = 0

A = lista[0]
B = lista[1]
C = lista[2]

while A!= B or B!= C or C!= A:
  if(C- A>= 2):
    lista[0]+= 2
  else:
    lista[0]+= 1
    lista[1]+= 1
  lista.sort()
  A = lista[0]
  B = lista[1]
  C = lista[2]
  count+= 1
  
print(count)
```

### cluster 6: 3% of solutions | same approach? [ ]

`a:sort c:comprehension c:sort`

```python
# s785363085
ABC = [int(i) for i in input().split()]
ABC.sort()
ans = ABC[2] - ABC[1]
ans += (ABC[2] - (ABC[0] + ans)) // 2 + 2 * ((ABC[2] - (ABC[0] + ans)) % 2)
print(ans)
```

```python
# s761126260
L=[int(i) for i in input().split()]
L.sort()
L[2]-=L[0]
L[1]-=L[0]
L[0]-=L[0]
M=L[2]-L[1]
L[0]+=M
L[1]+=M
if (L[1]-L[0])%2==0:
    N=(L[1]-L[0])//2
    print(M+N)
else:
    N=(L[1]-L[0])//2
    print(N+M+2)
```

### cluster 7: 2% of solutions | same approach? [ ]

`b:sorted c:comprehension c:sort`

```python
# s906597638
import sys

l1 = sys.stdin.readline().strip()
l1 = [int(x.strip()) for x in l1.split()]

A, B, C = sorted(l1)

rA, sA = divmod((C-A), 2)
rB, sB = divmod((C-B), 2)
s = [sA, sB]

res = rA + rB

if s == [0, 0]:
  res += 0
elif s == [1, 1]:
  res += 1
else:
  res += 2

print(res)
```

```python
# s128081906
ABC = list(map(int, input().split()))
odds = [x for x in ABC if x % 2]
evens = [x for x in ABC if x % 2 == 0]

ans = 0
if len(odds) == 2:
    odds[0] += 1
    odds[1] += 1
    ans += 1
elif len(evens) == 2:
    evens[0] += 1
    evens[1] += 1
    ans += 1
ABC = sorted(odds + evens)
ans += (ABC[2] - ABC[0]) // 2 + (ABC[2] - ABC[1]) // 2
print(ans)
```

### cluster 8: 1% of solutions | same approach? [ ]

`a:sort b:divmod c:sort`

```python
# s156733939
li = list(map(int, input().split()))
li.sort(reverse=True)
count, mod = divmod(li[0] * 2 - li[1] - li[2], 2)
if mod == 1:
    count += 2

print(count)
```

```python
# s309950098
N = list(map(int, input().split()))
N.sort()

cnt = 0

cnt += N[2] - N[1]
x, y = divmod(N[1] - N[0], 2)
cnt += x + y * 2

print(cnt)
```

### cluster 9: 2% of solutions | same approach? [ ]

`a:sort c:for c:sort`

```python
# s217555713
def noofrupees(x,y,z):
    if(x==y and x==z):
        return 0
    elif(x==y):
        if(x<z):
            return z-x
        else:
            if(x%2==0 and z%2==0):
                return int((x-z)/2)
            elif(x%2!=0 and z%2!=0):
                return int((x-z)/2)
            else:
                z = z-1
                return int((x-z)/2)+1
    elif(x==z):
        if(x<y):
            return y-x
        else:
            if(x%2==0 and y%2==0):
                return int((x-y)/2)
            elif(x%2!=0 and y%2!=0):
                return int((x-y)/2)
            else:
                y = y-1
                return int((x-y)/2)+1
    elif(y==z):
        if(y<x):
            return x-y
        else:
            if(y%2==0 and x%2==0):
                return int((y-x)/2)
            elif(y%2!=0 and x%2!=0):
                return int((y-x)/2)
            else:
                x = x-1
                return int((y-x)/2)+1
    
#t= int(input())
t=1;
for v in range(t):
    x,y,z = map(int,input().split())
    if(x!=y and x!=z and y!=z):
        list1 = [x,y,z]
        list1.sort()
        s = list1[2] - list1[1]
        list1[0]+=s
        list1[1]+=s
        print(s+noofrupees(list1[0],list1[1],list1[2]))
    else:
        print(noofrupees(x,y,z))
```

```python
# s477536633
# author:  Taichicchi
# created: 27.09.2020 18:22:26

import sys

ls = list(map(int, input().split()))
ls.sort()
cnt = 0

for i in [0, 1]:
    c = (ls[2] - ls[i]) // 2
    cnt += c
    ls[i] += 2 * c


if (ls[0] == ls[1]) & ((ls[2] - 1) == ls[1]):
    cnt += 1
elif (ls[0] == (ls[2] - 1)) | (ls[1] == (ls[2] - 1)):
    cnt += 2

print(cnt)
```

### cluster 10: 1% of solutions | same approach? [ ]

`b:abs b:max c:maxmin`

```python
# s369018704
a, b, c = map(int, input().split())
max = max(a,b,c)

n = abs(max - b) + abs(max - c) + abs(max - a)
if n % 2 == 0:
    print(n//2)
else:
    print((n+3) // 2)
```

```python
# s528336606
def solve():
    A, B, C = list(map(int, input().split()))
    ans = 0
    if A%2 == B%2 and A%2 != C%2:
        A += 1
        B += 1
        ans += 1
    elif A%2 == C%2 and A%2 != B%2:
        A += 1
        C += 1
        ans += 1
    elif B%2 == C%2 and A%2 != B%2:
        B += 1
        C += 1
        ans += 1
    max_val = max(A, B, C)
    ans += abs(max_val-A)//2 + abs(max_val-B)//2 + abs(max_val-C)//2
    print(ans)
    
    
solve()
```

### cluster 11: 1% of solutions | same approach? [ ]

`b:divmod b:sorted c:sort`

```python
# s780479717
A, B, C = sorted(map(int, input().split()))
a,b=divmod(2*C-A-B,2)
print(a+b*2)
```

```python
# s387125589
# -*- coding: utf-8 -*-
def inpl(): return map(int, input().split())
A, B, C = sorted(list(inpl()))
res = 0
res += (C-B)
A += res
B += res
d, m = divmod(B-A, 2)
res += d+2*m
print(res)
```

### cluster 12: 2% of solutions | same approach? [ ]

`b:max b:min c:maxmin c:while`

```python
# s123991930
A, B, C = map(int, input().split())
c = 0
if A == B == C:
  print(0)
else:
  while(True):
    if max(A, B, C) >= 2 + min(A, B, C):
      A, B, C = max(A, B, C), A + B + C - max(A, B, C) - min(A, B, C), min(A, B, C) + 2
    else:
      A, B, C = max(A, B, C), A + B + C - max(A, B, C) - min(A, B, C) + 1, min(A, B, C) + 1
    c += 1
    if A == B == C:
      break
  print(c)
```

```python
# s218965348
a,b,c=map(int,input().split())
ans=0
while 1:
    if a==b and b==c:
        print(ans)
        break
    ans+=1
    if a==min(a,b,c):
        a+=1
        if a==min(a,b,c):
            a+=1
        elif b==min(a,b,c):
            b+=1
        else :
            c+=1
    elif b==min(a,b,c):
        b+=1
        if a==min(a,b,c):
            a+=1
        elif b==min(a,b,c):
            b+=1
        else :
            c+=1
    else :
        c+=1
        if a==min(a,b,c):
            a+=1
        elif b==min(a,b,c):
            b+=1
        else :
            c+=1
```

### cluster 13: 2% of solutions | same approach? [ ]

`b:max c:for c:maxmin`

```python
# s743413645
a = list(map(int, input().split()))
b = max(a)

c = 0
for i in a:
    c += b - i
print(c // 2 + c % 2 * 2)
```

```python
# s463151156
def cost(fr, to):
    if to <= fr:
        return fr - to
    else:
        d = to - fr
        return (d + 1) // 2 + d % 2


def main():
    a, b, c = map(int, input().split())
    ans = 9999999
    for m in range(min(a, b, c) - 5, max(a, b, c) + 5):
        ans = min(ans, cost(a, m) + cost(b, m) + cost(c, m))
    print(ans)


if __name__ == '__main__':
    main()
```

### cluster 14: 2% of solutions | same approach? [ ]

`b:sorted c:sort c:ternary`

```python
# s411753871
def evenOdd(a,b):
    return True if a*b%2==1 or(a%2==0 and b%2==0) else False

x = list(map(int, input().split()))
x = sorted(x)
if evenOdd(x[0],x[1]) and evenOdd(x[1],x[2]) and evenOdd(x[2],x[0]):
    print(int((2*x[2]-x[0]-x[1])/2))
elif evenOdd(x[0],x[1]) and not(evenOdd(x[1],x[2]) and not evenOdd(x[2],x[0])) :
    print(int((x[2]-x[0]-1)/2+(x[2]-x[1]-1)/2 +1))
else:
    print(int((x[2]-x[0])/2)+int((x[2]-x[1])/2)+2)
```

```python
# s262075091
n = sorted(list(map(int, input().split())))
n21 = n[2] - n[1]
n20 = n[2] - n[0]
print((n21 + n20) // 2 if (n21 + n20) % 2 == 0 else (n21 + n20) // 2 + 2)
```

### cluster 15: 1% of solutions | same approach? [ ]

`a:add a:popleft b:set c:for c:nested_loop c:set c:slice c:while f:collections.deque m:collections`

```python
# s258780018
import collections

visited = set()


def is_goal(nums):
    A, B, C = nums
    return A == B == C


def bfs(nums):
    q = collections.deque()
    visited.add(nums)
    q.append(nums + (0,))

    if is_goal(nums):
        return 0

    while len(q) != 0:
        n = q.popleft()

        if is_goal(n[:3]):
            return n[3]

        for i in range(3):
            new_n = list(n[:])
            for j in range(3):
                if i != j:
                    new_n[j] += 1
            new_n[3] += 1
            new_n = tuple(new_n)
            if new_n[:3] not in visited:
                visited.add(new_n[:3])
                q.append(new_n)

        for i in range(3):
            new_n = list(n[:])
            new_n[i] += 2
            new_n[3] += 1
            new_n = tuple(new_n)
            if new_n[:3] not in visited:
                visited.add(new_n[:3])
                q.append(new_n)

    return -1


A, B, C = map(int, input().split())

print(bfs((A, B, C)))
```

### cluster 16: 1% of solutions | same approach? [ ]

`a:add b:abs b:set c:comprehension c:for c:lambda c:nested_loop c:set c:while f:heapq.heappop f:heapq.heappush m:heapq`

```python
# s799804319
#-*- coding:utf-8 -*-
from heapq import heappush, heappop
func1 = lambda A,B,C: [(A+1,B+1,C),(A,B+1,C+1),(A+1,B,C+1)]
func2 = lambda A,B,C: [(A+2,B,C),(A,B+2,C),(A,B,C+2)]
def cost_func(A,B,C):
	return abs(A-B)+abs(A-C)+abs(B-C)
def makeNode(alphabets,count):
	A,B,C = alphabets
	return cost_func(A,B,C),A,B,C,count+1

A,B,C = [int(n) for n in input().split()]
first_cost = cost_func(A,B,C)
nodes = [(first_cost,A,B,C,0)]
check = set()
check.add((A,B,C))
while len(nodes)!=0:
	cost,A,B,C,count = heappop(nodes)
	if cost == 0:
		print(count)
		break
	for alphabets in func1(A,B,C) + func2(A,B,C):
		A,B,C = alphabets
		cost = cost_func(A,B,C)
		if alphabets not in check:
			check.add(alphabets)
			heappush(nodes,(cost,A,B,C,count+1))
```

### cluster 17: 1% of solutions | same approach? [ ]

`a:close a:replace b:max b:sum c:maxmin c:ternary c:while f:os.path.basename m:os`

```python
# s200450428
import sys
sys.setrecursionlimit(10**6)

debug_mode = True if len(sys.argv) > 1 and sys.argv[1] == "-d" else False
if debug_mode:
    import os
    infile = open(os.path.basename(__file__).replace(".py", ".in"))

    def input():
        return infile.readline()


# ==============================================================


def main():
    a, b, c = list(map(int, input().strip().split()))
    s = sum((a, b, c))
    x = max(a, b, c)
    steps = 0
    while True:
        if s + steps * 2 == 3 * x:
            break
        elif s + steps * 2 < 3 * x:
            steps += 1
        elif s + steps * 2 > 3 * x:
            x += 1
    print(steps)


main()

# ==============================================================

if debug_mode:
    infile.close()
```

### cluster 18: 2% of solutions | same approach? [ ]

`a:count a:sort b:set c:set c:sort c:while`

```python
# s338945521
n = list(map(int, input().split()))
count = 0
while len(set(n)) != 1:
    n.sort()
    if n[2] - n[0] >= 2:
        n[0] += 2
    else:
        n[2] -= 1
    count += 1
print(count)
```

```python
# s701138597
n=list(map(int, input().split()))
n.sort(reverse = True)
count=0
while True:
    if n[1]>=n[0]:
        break
    n[1]+=2
    count+=1
while True:
    if n[2]>=n[0]:
        break
    n[2]+=2
    count+=1
n.sort(reverse=True)
if len(set(n))==1:
    print(count)
elif n.count(n[0])==2:
    print(count-1)
else:
    print(count+1)
```

### cluster 19: 1% of solutions | same approach? [ ]

`a:gcd a:map_int a:roundUp a:string b:max c:bitwise c:class c:comprehension c:for c:maxmin c:recursion c:while m:_collections m:bisect m:collections m:functools m:heapq m:itertools m:math m:os m:string`

```python
# s706204569
# -*- coding: utf-8 -*-
import sys
import math
import os
import itertools
import string
import heapq
import _collections
from collections import Counter
from collections import defaultdict
from functools import lru_cache
import bisect


class Scanner():
    def int():
        return int(sys.stdin.readline().rstrip())

    def string():
        return sys.stdin.readline().rstrip()

    def map_int():
        return [int(x) for x in Scanner.string().split()]

    def string_list(n):
        return [input() for i in range(n)]

    def int_list_list(n):
        return [Scanner.map_int() for i in range(n)]

    def int_cols_list(n):
        return [int(input()) for i in range(n)]


class Math():
    def gcd(a, b):
        if b == 0:
            return a
        return Math.gcd(b, a % b)

    def lcm(a, b):
        return (a * b) // Math.gcd(a, b)

    def roundUp(a, b):
        return -(-a // b)

    def toUpperMultiple(a, x):
        return Math.roundUp(a, x) * x

    def toLowerMultiple(a, x):
        return (a // x) * x

    def nearPow2(n):
        if n <= 0:
            return 0
        if n & (n - 1) == 0:
            return n
        ret = 1
        while(n > 0):
            ret <<= 1
            n >>= 1
        return ret

    def isPrime(n):
        if n < 2:
            return False
        if n == 2:
            return True
        if n % 2 == 0:
            return False
        d = int(n ** 0.5) + 1
        for i in range(3, d + 1, 2):
            if n % i == 0:
                return False
        return True


MOD = int(1e09) + 7


def main():
    # sys.stdin = open("sample.txt")
    A, B, C = Scanner.map_int()
    ans = 0
    if not A % 2 == B % 2 == C % 2:
        ans += 1
        if A % 2 == B % 2:
            A += 1
            B += 1
        elif B % 2 == C % 2:
            B += 1
            C += 1
        else:
            A += 1
            C += 1
    D = max(A, B, C)
    ans += (D-A)//2
    ans += (D-B)//2
    ans += (D-C)//2
    print(ans)


if __name__ == "__main__":
    main()
```

### cluster 20: 1% of solutions | same approach? [ ]

`a:index b:max c:comprehension c:maxmin`

```python
# s626141672
tin = [int(i) for i in input().split(' ') ]
A,B,C = tin[0],tin[1],tin[2]
if (A+B+C - max(A,B,C)) % 2 == 0:
  print(int((3*max(A,B,C) - A - B - C)/2))
else:
  print( int( (3*max(A,B,C) - A - B - C - 1)/2 + 2 ) )
```

```python
# s516505380
arr = [int(x) for x in input().split()]
max_item = max(arr)
max_index = arr.index(max_item)
del arr[max_index]
diff1 = max_item - arr[0]
diff2 = max_item - arr[1]
diff = diff1 + diff2
if diff % 2 == 0:
    print(int(diff/2))
else:
    print(int((diff + 1)/2) + 1)
```

### cluster 21: 1% of solutions | same approach? [ ]

`a:join b:sorted c:lambda c:sort c:ternary`

```python
# s146908527
import sys
input = sys.stdin.readline
ins = lambda: input().rstrip()
ini = lambda: int(input().rstrip())
inm = lambda: map(int, input().split())
inl = lambda: list(map(int, input().split()))
out = lambda x: print('\n'.join(map(str, x)))

a = sorted(inl())
n = a[2] - a[1] + a[2] - a[0]
print((n + 2 - 1) // 2 + 1 if n % 2 else n//2)
```

### cluster 22: 1% of solutions | same approach? [ ]

`a:popleft c:comprehension c:dict c:for c:lambda c:nested_loop c:while f:collections.defaultdict f:collections.deque m:collections`

```python
# s422763468
#!/usr/bin/env pypy3


import collections

INF = 10 ** 8


def solve_by_bfs(abc0):
    dist = collections.defaultdict(lambda: INF)
    dist[abc0] = 0
    q = collections.deque()
    q.append(abc0)
    while q:
        abc1 = q.popleft()
        if abc1[0] == abc1[1] == abc1[2]:
            return dist[abc1]
        a, b, c = abc1
        cands = [(a + 1, b + 1, c),
                 (a, b + 1, c + 1),
                 (a + 1, b, c + 1),
                 (a + 2, b, c),
                 (a, b + 2, c),
                 (a, b, c + 2)]
        for abc in cands:
            if dist[abc] >= INF:
                dist[abc] = dist[abc1] + 1
                q.append(abc)


def main():
    abc0 = tuple(int(x) for x in input().split())
    res = solve_by_bfs(abc0)
    print(res)


if __name__ == '__main__':
    main()
```

### cluster 23: 1% of solutions | same approach? [ ]

`a:remove b:min c:comprehension c:maxmin`

```python
# s331730095
li1 = [int(x) for x in input().split()]
m1 = min(li1)
li1.remove(m1)
m2 = min(li1)
li1.remove(m2)
m3 = min(li1)
if (m2 -m1) % 2 == 0:
    print(int((m2 - m1)/2 + (m3 - m2)))
else:
    print(int((m2 - m1)//2 +(m3 -m2) + 2))
```

### cluster 24: 1% of solutions | same approach? [ ]

`a:sort b:max b:sum c:comprehension c:for c:maxmin c:sort`

```python
# s924518958
a, b, c = map(int, input().split())
m = max([a, b, c])
x = [m - i for i in [a, b, c]]
x.sort(reverse=True)
d = x[0] + x[1]
if d % 2 == 0:
    print(d // 2)
else:
    print((d + 1) // 2 + 1)
```

```python
# s721060860
a=[int(i) for i in input().split()]

a.sort()

if a[0]%2==0 and  a[1]%2==0 and  a[2]%2==0:
    print(int((3*max(a)-sum(a))/2))  
elif a[0]%2==1 and  a[1]%2==1 and  a[2]%2==1:
    print(int((3*max(a)-sum(a))/2))  

else:
    count=0
    for i in range(3):
        if a[i]%2==0:
            count+=1

    if count==2:
        for i in range(3):
            if a[i]%2==0:
                a[i]=a[i]+1
        print(int((3*max(a)-sum(a))/2)+1)  
        
    if count==1:
        for i in range(3):
            if a[i]%2==1:
                a[i]=a[i]+1
        print(int((3*max(a)-sum(a))/2)+1)
```

### cluster 25: 1% of solutions | same approach? [ ]

`a:sort b:min c:maxmin c:sort`

```python
# s425548551
lst = list(map(int, input().split()))

lst.sort()

mini = lst[0]
av = lst[1]
max = lst[2]

d = max - av
ans1 = 0
mini += d
d2 = max - mini

if d2 % 2:
    d2 = (d2 + 1) // 2
    ans1 += 1

else:
    d2 = d2 // 2

ans1 += d + d2

ans2 = 0
mini = lst[0]
av = lst[1]
max = lst[2]

d = max - av

mini += d

d2 = max + 1 - mini

if d2 % 2:
    d2 = (d2 + 1) // 2
    ans2 += 1
else:
    d2 = d2 // 2

ans2 += d + d2 + 1

print(min(ans1, ans2))
```

### cluster 26: 1% of solutions | same approach? [ ]

`a:sort b:set c:for c:nested_loop c:set c:sort c:while`

```python
# s582131114
lst = list(map(int,input().split()))
#print(lst)
lst.sort()
count = 0
while len(set(lst)) != 1:
    for i in range(len(lst)-2):
        if lst[i] <= lst[i+1]-2:
            lst[i] += 2
        elif lst[i] <= lst[i+2] and lst[i+1] <= lst[i-1]:
            lst[i] += 1
            lst[i+1] += 1
    count += 1
    lst.sort()
    #print(lst)
print(count)
```

### cluster 27: 1% of solutions | same approach? [ ]

`a:sort b:sum c:bitwise c:for c:sort`

```python
# s515229814
A = list(map(int, input().split()))
A.sort()
ans = 0
count = [0, 0]
for a in A:
    if a & 1:
        count[1] += 1
    else:
        count[0] += 1
if (count[0] == 0)or(count[1] == 0):
    m = A[2]
    ans += (3*m-sum(A))
    ans //= 2
else:
    if (A[1]-A[0]) & 1:
        m = A[2]+1
        ans += (3*m-sum(A))
        ans //= 2
    else:
        m = A[2]
        ans += (3*m-sum(A))
        ans //= 2
print(ans)
```

### cluster 28: 1% of solutions | same approach? [ ]

`a:sort b:sum c:sort`

```python
# s004362246
A = list(map(int, input().split()))

A.sort()
a_max = A[2]
a_middle = A[1]
a_min = A[0]
ans = 0

if sum(A)%2 != (3*a_max)%2: #偶奇が等しいならば
    ans += 1
    a_max += 1
    a_middle += 1

ans += a_max-a_middle
ans += (a_max-(a_min+(a_max-a_middle)))//2

print(ans)
```

### cluster 29: 1% of solutions | same approach? [ ]

`a:sort c:comprehension c:nested_loop c:sort c:while`

```python
# s967574937
X = [int(x) for x in input().split()]
list.sort(X,reverse=True)
A,B,C = X[0],X[1],X[2]
count = 0

while A!=B or B!=C or C!=A:
    if (B-C)%2 == 1 and A==B:
        A=A+1
        B=B+1
        count = count + 1
    elif B!=C and (B-C)%2 == 0:
        while B!=C:
            C = C + 2
            count = count + 1
    else:
        B = B + 1
        C = C + 1
        count = count + 1

print(count)
```

### cluster 30: 1% of solutions | same approach? [ ]

`a:sort c:comprehension c:sort c:while m:array m:bisect m:collections m:copy m:fractions m:functools m:heapq m:itertools m:math m:random m:re m:string m:time`

```python
# s063403485
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import array
from bisect import *
from collections import *
import fractions
import heapq 
from itertools import *
import math
import random
import re
import string
import sys

nums = list(map(int, input().split()))

nums.sort()

ans = 0
while nums[0] != nums[-1]:
    if nums[0] < nums[1]:
        nums[0] += 2
    else:
        nums[0] += 1
        nums[1] += 1
    ans += 1
    nums.sort()
print(ans)
```

```python
# s856779462
import math,string,itertools,fractions,heapq,collections,re,array,bisect,sys,random,time,copy,functools

sys.setrecursionlimit(10**7)
inf = 10**20
eps = 1.0 / 10**15
mod = 10**9+7

def LI(): return [int(x) for x in sys.stdin.readline().split()]
def LI_(): return [int(x)-1 for x in sys.stdin.readline().split()]
def LF(): return [float(x) for x in sys.stdin.readline().split()]
def LS(): return sys.stdin.readline().split()
def I(): return int(sys.stdin.readline())
def F(): return float(sys.stdin.readline())
def S(): return input()
def pf(s): return print(s, flush=True)


def main():
    a = LI()
    a.sort()
    r = 0
    while a[0] != a[2]:
        r += 1
        if a[0] < a[1]:
            a[0] += 2
        else:
            a[0] += 1
            a[1] += 1
        a.sort()


    return r


print(main())
```

### cluster 31: 1% of solutions | same approach? [ ]

`a:sort c:global c:sort m:bisect m:collections m:copy m:heapq m:itertools m:math`

```python
# s999952802
def examC():
    ABC = LI(); ABC.sort()
    judge = ABC[2]*2-ABC[1]-ABC[0]
    ans = judge//2 + (judge%2)*2
    print(ans)
    return

def examD():
    return

import sys,copy,bisect,itertools,heapq,math
from heapq import heappop,heappush,heapify
from collections import Counter,defaultdict,deque
def I(): return int(sys.stdin.readline())
def LI(): return list(map(int,sys.stdin.readline().split()))
def LSI(): return list(map(str,sys.stdin.readline().split()))
def LS(): return sys.stdin.readline().split()
def SI(): return sys.stdin.readline().strip()
global mod,inf
mod = 10**9 + 7
inf = 10**18

if __name__ == '__main__':
    examC()
```

### cluster 32: 1% of solutions | same approach? [ ]

`a:sort c:lambda c:sort c:ternary m:collections m:heapq m:itertools m:math`

```python
# s231099581
ma = lambda :map(int,input().split())
lma = lambda :list(map(int,input().split()))
ni = lambda:int(input())
yn = lambda fl:print("Yes") if fl else print("No")
import collections
import math
import itertools
import heapq as hq

abc = lma()
abc.sort()
b = abc[2] - abc[0]
c = abc[2]  -abc[1]
if b%2 == 0 and c%2 == 0:
    ans = b//2+c//2
elif b%2==1 and c%2 ==1:
    ans = (b-1)//2 + (c-1)//2 +1
else:
    ans = b//2 + c//2 +2   
print(ans)
```

### cluster 33: 1% of solutions | same approach? [ ]

`a:sort c:sort c:ternary`

```python
# s166953385
a=list(map(int,input().split()))
a.sort()
d=2*a[2]-a[1]-a[0]
print(d//2 if d%2==0 else d//2+2)
```

### cluster 34: 1% of solutions | same approach? [ ]

`a:sort c:sort f:math.floor m:math`

```python
# s612349849
import math

a,b,c=map(int,input().split())
num=[a,b,c]
num.sort()
if (num[1]+num[0])%2==0:
	ans=((num[2]*3)-(num[0]+num[1]+num[2]))/2
else :
	ans=(((num[2]+1)*3)-(num[0]+num[1]+num[2]))/2
ans=math.floor(ans)
print(ans)
```

```python
# s365476699
import math

s = input().rstrip().split()

l = [int(s[0]), int(s[1]), int(s[2])]

l.sort()

a = l[0]
b = l[1]
c = l[2]
x = b - a
a = c - a
b = c - b



p=0
if x %2==0:
    p = (int)(x / 2 + b)
    
else:
    p = (int)((x - 1) / 2 + b + 2)
    
print(p)
```

### cluster 35: 1% of solutions | same approach? [ ]

`a:sum b:max b:min c:maxmin f:numpy.array m:numpy`

```python
# s653368438
import numpy as np
a,b,c = map(int,input().split())
L = np.array([a,b,c])
d = (L%2).sum()

def calc(a,b,c):
    e = a+b+c
    max1 = max(a,b,c)
    min1 = min(a,b,c)
    mid = e - max1 - min1
    return (max1*2 - mid - min1)//2
    
if d == 3 or d == 0:
    print(calc(a,b,c))
elif d == 1:
    if a%2 ==1:
        b +=1
        c +=1
        print(calc(a,b,c)+1)
    elif b%2 == 1:
        a +=1
        c +=1
        print(calc(a,b,c)+1)
    elif c%2 == 1:
        a +=1
        b +=1
        print(calc(a,b,c)+1)
elif d == 2:
    if a%2 == 0:
        b +=1
        c +=1
        print(calc(a,b,c)+1)
    elif b%2 == 0:
        a +=1
        c +=1
        print(calc(a,b,c)+1)
    elif c%2 == 0:
        a +=1
        b +=1
        print(calc(a,b,c)+1)
```

### cluster 36: 1% of solutions | same approach? [ ]

`b:enumerate c:for`

```python
# s878074899
a = list(map(int, input().split()))

is_even = []
max_num = 0
max_num_idx = 0
for i, a_i in enumerate(a):
    if a_i % 2 == 0:
        is_even.append(i)
    if max_num < a_i:
        max_num = a_i
        max_num_idx = i

count = 0
offset = 0
if len(is_even) == 0 or len(is_even) == 3:
    for i, a_i in enumerate(a):
        if i == max_num_idx:
            continue
        offset += (max_num - a_i)
    count += offset // 2
    print(count)
elif len(is_even) == 1:
    if max_num_idx not in is_even:
        max_num += 1
        count += 1
        offset -= 1
    for i, a_i in enumerate(a):
        if i == max_num_idx:
            continue
        offset += (max_num - a_i)
    count += offset // 2
    print(count)
else:
    if max_num_idx in is_even:
        max_num += 1
        count += 1
        offset -= 1
    for i, a_i in enumerate(a):
        if i == max_num_idx:
            continue
        offset += (max_num - a_i)
    count += offset // 2
    print(count)
```

### cluster 37: 1% of solutions | same approach? [ ]

`b:max b:min c:comprehension c:maxmin`

```python
# s801940817
def inpl(): return [int(i) for i in input().split()]
A, B, C = inpl()
A, B, C = max(A, B, C), A+B+C -max(A, B, C) -min(A, B, C), min(A, B, C)
if (B-C)%2 == 0:
    print((2*A -B -C)//2)
else:
    print((2*A -B -C +3)//2)
```

### cluster 38: 1% of solutions | same approach? [ ]

`b:max b:sorted b:sum c:bitwise c:comprehension c:maxmin c:sort m:bisect m:collections m:functools m:itertools`

```python
# s276933096
from sys import exit, setrecursionlimit
from functools import reduce
from itertools import *
from collections import defaultdict
from bisect import bisect

def read():
  return int(input())

def reads():
  return [int(x) for x in input().split()]

vals = reads()

ls = sorted((v & 1, v) for v in vals)

if ls[0][0] == ls[2][0]:
  vals = [v for (_, v) in ls]
  M = max(vals)
  ans = sum((M - v) // 2 for v in vals)
  print(ans)
else:
  if ls[0][0] != ls[1][0]:
    (ls[0], ls[2]) = (ls[2], ls[0])
  vals = [v for (_, v) in ls]
  # parity differs in vals[2]
  vals[2] -= 1
  M = max(vals)
  ans = sum((M - v) // 2 for v in vals)
  print(ans + 1)
```

### cluster 39: 1% of solutions | same approach? [ ]

`b:max b:sum c:maxmin f:numpy.argmax f:numpy.argmin f:numpy.array m:numpy`

```python
# s911494054
import numpy as np

num = np.array(list(map(int, input().split())))
surplus = num % 2

sum_sur = sum(surplus)

count = 1
if sum_sur == 1:
    index = np.argmax(surplus)
    num += 1
    num[index] -= 1
    
elif sum_sur == 2:
    index = np.argmin(surplus)
    num += 1
    num[index] -= 1
else:
    count = 0

max_num = max(num)
max_index = np.argmax(num)

num = max_num - num
count += sum(num // 2)

print(count)
```

### cluster 40: 1% of solutions | same approach? [ ]

`b:max b:sum c:maxmin m:copy m:math`

```python
# s287081095
#!/usr/bin/env python3

import sys, math, copy
# import fractions, itertools
# import numpy as np
# import scipy

HUGE = 2147483647
HUGEL = 9223372036854775807
ABC = "abcdefghijklmnopqrstuvwxyz"

def main():
    a, b, c = map(int, input().split())
    su = sum([a, b, c])
    ma = max(a, b, c)
    if (ma * 3 - su) % 2 == 0:
        print((ma * 3 - su) // 2)
    else:
        print(((ma + 1) * 3 - su) // 2)

main()
```

### cluster 41: 1% of solutions | same approach? [ ]

`b:max c:lambda c:maxmin m:copy m:math`

```python
# s548153589
# -*- coding: utf-8 -*-
#ARC094C
import copy
import sys
import math

#n = int(input())
tmp = input().split()
a,b,c = list(map(lambda a: int(a), tmp))

hoge=max(a,b,c)*3-a-b-c
if(hoge%2==0):
	print(hoge//2)
else:
	print(hoge//2+2)
```

### cluster 42: 1% of solutions | same approach? [ ]

`b:max c:maxmin c:ternary c:while`

```python
# s648874081
a,b,c=map(int,input().split())
ret=0
while a+2<=max([a,b,c]):
    a+=2
    ret+=1
while b+2<=max([a,b,c]):
    b+=2
    ret+=1
while c+2<=max([a,b,c]):
    c+=2
    ret+=1
cnt=0
cnt+=1 if a<max([a,b,c]) else 0
cnt+=1 if b<max([a,b,c]) else 0
cnt+=1 if c<max([a,b,c]) else 0
if cnt==0:
    print(ret)
elif cnt==1:
    print(ret+2)
elif cnt==2:
    print(ret+1)
```

### cluster 43: 1% of solutions | same approach? [ ]

`b:min b:sorted c:comprehension c:maxmin c:sort c:try c:while m:collections`

```python
# s029924198
from collections import Counter
def getinputdata():

    array_result = []
    
    array_result.append(input().split(" "))

    flg = 1

    try:

        while flg:

            data = input()

            if(data != ""):
                
                array_result.append(data.split(" "))

            else:

                flg = 0
    finally:

        return array_result

arr_data = getinputdata()

arr = sorted([int(x) for x in arr_data[0]])

mindata = int(arr[0])
middledata = int(arr[1])
maxdata = int(arr[2])

sabun01 = middledata-mindata
sabun02 = maxdata-middledata
sabun03 = maxdata-mindata

#minをmiddleに寄せてから　middleをmax
if sabun01 % 2 == 0 :
    
    cnt01 = (sabun01 // 2) + sabun02 

elif sabun01 % 2 != 0 and sabun02 % 2 != 0:

    cnt01 = (sabun01 // 2) + 1 + 2 + sabun02-1

elif sabun01 % 2 != 0 and sabun02 % 2 == 0:
    
    cnt01 = (sabun01 // 2) + 1 + 1 + sabun02


#middleをmaxに寄せてから　minをmax
if sabun02 % 2 == 0 and sabun03 % 2 == 0:
    
    cnt02 = (sabun02 // 2) + sabun03
    
elif sabun02 % 2 == 0 and sabun03 % 2 != 0:
    
    cnt02 = (sabun02 // 2) + sabun03 + 2
    
elif sabun02 % 2 != 0:
    
    cnt02 = (sabun02 // 2) + 1  + 2 + sabun03-1
    
print(min(cnt01,cnt02))
```

### cluster 44: 1% of solutions | same approach? [ ]

`b:min b:sorted c:maxmin c:sort`

```python
# s979099305
a, b, c = sorted(list(map(int, input().split())))

def gain(x, y):
	if (y - x) % 2 == 0:
		return (y - x) // 2
	else:
		return (y - x) // 2 + 2

ans1 = b + c - (2 * a)
ans2 = gain(a, b) + c - b
ans3 = gain(a, c) + gain(b, c)

print(min(ans1, ans2, ans3))
```

### cluster 45: 1% of solutions | same approach? [ ]

`b:min c:for c:maxmin`

```python
# s446805139
# coding: utf-8
# Your code here!

def dist(x,y):
    if x>y:
        return x-y
    else:
        d=y-x
        if d%2==0:
            return d//2
        else:
            return d//2 +2
        
A,B,C = list(map(int,input().split()))

aa = 100000
for N in range(52):
    aa = min(aa,dist(A,N)+dist(B,N)+dist(C,N))
print(aa)
```

### cluster 46: 1% of solutions | same approach? [ ]

`b:min c:for c:maxmin c:nested_loop c:while`

```python
# s870535318
a,b,c = map(int,input().split())
ans = 100000
for i in range(-10,60):
    cnt = 0
    for x in [a,b,c]:
        while(x < i):
            x += 2
            cnt += 1
        cnt += x-i
    ans = min(ans,cnt)
print(ans)
```

### cluster 47: 1% of solutions | same approach? [ ]

`b:next b:sorted b:sum c:bitwise c:comprehension c:for c:generator c:nested_loop c:sort`

```python
# s928451047
#!/usr/bin/env python3
import sys


def solve(A: int, B: int, C: int):
    a = sorted([A, B, C])
    o = sum([x & 1 for x in a])
    c = 0 < o and o < 3
    if o == 2:
        for i in range(3):
            a[i] += a[i] & 1
    elif o == 1:
        for i in range(3):
            a[i] += 1 - (a[i] & 1)
    print((2*a[2] - a[1] - a[0]) // 2 + c)


def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    A = int(next(tokens))  # type: int
    B = int(next(tokens))  # type: int
    C = int(next(tokens))  # type: int
    solve(A, B, C)

if __name__ == '__main__':
    main()
```

### cluster 48: 2% of solutions | same approach? [ ]

`b:sorted b:sum c:for c:sort`

```python
# s674436155
A, B, C = list(map(int, input().split()))

a = sorted([A, B, C])
s = 0

for i in range(0, 2):
    tmp = a[2] - a[i]
    
    s += tmp // 2
    a[i] += tmp // 2 * 2

s += sum(a) % 3

print(s)
```

```python
# s831196109
a=list(map(int,input().split()))
a=sorted(a)

c=a[0]%2+a[1]%2+a[2]%2
ans=0
if(c==0 or c==3):
    ans+=a[2]-a[0]+a[2]-a[1]
    ans//=2
else:
    if(c==1):
        for i in range(3):
            if(a[i]%2==0):
                a[i]+=1
    elif(c==2):
        for i in range(3):
            if(a[i]%2!=0):
                a[i]+=1
    ans+=1
    ans+=(a[2]-a[0]+a[2]-a[1])//2

print(ans)
```

### cluster 49: 1% of solutions | same approach? [ ]

`b:sorted c:bitwise c:sort`

```python
# s708572060
def solve(a,b,c):
	ans = 0
	if (a&1) != (b&1) and (a&1) != (c&1):
		ans += 1
		b += 1
		c += 1
	elif (b&1) != (a&1) and (b&1) != (c&1):
		ans += 1
		a += 1
		c += 1
	elif (c&1) != (a&1) and (c&1) != (b&1):
		ans += 1
		a += 1
		b += 1

	return ans + (c-b)//2 + (c-a)//2

print(solve(*sorted(map(int,input().split()))))
```

### cluster 50: 1% of solutions | same approach? [ ]

`b:sorted c:sort m:itertools`

```python
# s938904760
import itertools
import sys
input = sys.stdin.readline

L = list(map(int, input().split()))
A, B, C = sorted(L)

ans = 0

if (B - A) % 2 == 0:
    ans += (B-A)//2
    ans += C-B
else:
    ans += (B-A)//2 + 1
    ans += 1
    ans += C - B
print(ans)
```

### cluster 51: 1% of solutions | same approach? [ ]

`b:sum c:lambda f:numpy.max f:numpy.vectorize m:numpy`

```python
# s333656398
import numpy as np

a=np.vectorize(int)(input().split())

cnt2=np.vectorize(lambda x: int((np.max(a)-x)/2))(a)
cnt1=np.max(a)-a-2*cnt2
print(sum(cnt2)+[0,2,1][sum(cnt1)])
```

### cluster 52: 1% of solutions | same approach? [ ]

`c:comprehension f:numpy.array f:numpy.min f:numpy.sort m:numpy`

```python
# s085450662
import numpy as np

abc = np.array([int(a) for a in input().split()])
abc = abc - np.array([np.min(abc)] * 3)
abc = np.sort(abc)
ans = 0
if abc[1] == 0:
    ans = abc[2]
elif abc[1] % 2 == 0:
    ans += abc[1] // 2
    ans += abc[2] - abc[1]
else:
    ans += 1
    abc[0] += 1
    abc[2] += 1
    ans += (abc[1] - abc[0]) // 2
    ans += abc[2] - abc[1]
print(ans)
```

## p03828 (296 solutions, 79 clusters)

### cluster 0: 31% of solutions | same approach? [ ]

`c:for c:nested_loop c:while`

```python
# s187661526
data = int(input())
modu = 10 ** 9 + 7
n = 1
for i in range(2, data + 1):
  n *= i
count = 1
ans = 1
for i in range(2, data + 1):
  if n % i != 0:
    continue
  count = 1
  while n % i == 0:
    n //= i
    count += 1
  ans *= count
print(ans % modu)
```

```python
# s910290321
N = int(input())
DIV = pow(10,9)+7
sum = 1
prime = []
for i in range(2,N+1):
  flg = True
  for j in range(2,i+1):
    if i != j and i%j == 0:
      flg = False
      break
  if flg:    
  	prime.append(i)
stock = [0]*len(prime)
ind = 0
for x in prime:
  work = 0
  for y in range(2,N+1):
    if y%x == 0:
      cnt = 1
      while y%pow(x,cnt)==0:
        cnt += 1
      work += (cnt-1)
  stock[ind] = work
  ind += 1
for z in stock:
  sum *= (z+1)
print(sum%DIV)
```

### cluster 1: 13% of solutions | same approach? [ ]

`a:values c:dict c:for c:nested_loop c:while f:collections.defaultdict m:collections`

```python
# s269990260
n=int(input())
mod=10**9+7
arr = {}
def factorization(k):
    temp=k
    for i in range(2,int(-(-k**0.5//1))+1):
        if temp%i==0:
            cnt=0
            while temp%i==0:
                cnt+=1
                temp//=i
            if i in arr:
                arr[i]+=cnt
            else:
                arr[i]=cnt
    if temp!=1:
        if temp in arr:
                arr[temp]+=1
        else:
            arr[temp]=1
    if arr==[]:
        if k in arr:
                arr[k]+=1
        else:
            arr[k]=1
for i in range(1,n+1):
    factorization(i)
ans=1

for value in arr.values():
    ans*=(value+1)
    
# print(arr)
print(ans%mod)




# x=0
# k = ans
# for i in range(1,int(k**0.5)+1):
#     if k%i==0:
#         x+=1
#         if i!=n//i:
#             x+=1
# print(x%mod)
```

```python
# s237269516
N = int(input())

dic = {}
ans = 1

def calc(N):
    n = N
    for i in range(2, N + 1):
        while n % i == 0:
            if i not in dic:
                dic[i] = 1
            else:
                dic[i] += 1
            n = int(n / i)

for i in range(2, N + 1):
    calc(i)

for v in dic.values():
    ans = (ans * (v + 1)) % (10 ** 9 + 7)

print(ans)
```

### cluster 2: 3% of solutions | same approach? [ ]

`a:values c:dict c:for c:while f:collections.Counter f:math.factorial m:collections m:math`

```python
# s173264695
from sys import stdin
from collections import Counter
N = int(stdin.readline().rstrip())
mod = 10**9+7
def prime_factorize(n):
    a = []
    while n % 2 == 0:
        a.append(2)
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            a.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        a.append(n)
    return a
fact = Counter()
for i in range(1,N+1):
    fact += Counter(prime_factorize(i))
ans = 1
for j in fact.values():
    ans = ans * (j+1)
print(ans%mod)
```

```python
# s444821424
import sys
input = sys.stdin.readline

def prime_factorize(n):
    a = []
    while n % 2 == 0:
        a.append(2)
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            a.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        a.append(n)
    return a

import math
n = math.factorial(int(input()))
fac = prime_factorize(n)
ans = 1
mod = 7 + 10 ** 9
from collections import Counter
c = Counter(fac)
for i in c.values():
    ans *= (i + 1)
    ans %= mod
print(ans)
```

### cluster 3: 3% of solutions | same approach? [ ]

`c:comprehension c:dict c:for c:nested_loop c:while`

```python
# s805396021
n=int(input())

mod=10**9+7

def prime_fact(x):
    fact=[]
    for i in range(2, int(x**(0.5))+1):
        while x%i==0:
            fact.append(i)
            x//=i
    if x!=1:
        fact.append(x)
    if not fact:
        fact=[x]
    return fact

def eratosthenes(n):
    is_prime = [True] * (n + 1)
    is_prime[0] = False
    is_prime[1] = False
    for i in range(2, int(n**0.5) + 1):
        if not is_prime[i]:
            continue
        for j in range(i * 2, n + 1, i):
            is_prime[j] = False
    return [i for i in range(n + 1) if is_prime[i]]

era=eratosthenes(n)
d={}
for key in era:
    d[key]=0

for i in range(2,n+1):
    prime_list=prime_fact(i)
    for prime in prime_list:
        d[prime]+=1

ans=1
for key in d:
    ans*=(d[key]+1)%mod

print(ans%mod)
```

```python
# s773745107
MOD = 10**9+7


def calc_primes(N):
    is_prime = {i: True for i in range(2, N+1)}
    primes = []
    for i in range(2, N+1):
        if is_prime[i]:
            primes.append(i)
            if i**2 <= N:
                for j in range(i**2, N+1, i):
                    is_prime[j] = False
    return primes


def main():
    N = int(input())
    primes = calc_primes(N)
    dp = [[0] * (N+1) for _ in range(N+1)]
    for i in range(1, N+1):
        x = i
        for p in primes:
            cnt = 0
            while x % p == 0:
                x //= p
                cnt += 1
            dp[i][p] = dp[i-1][p] + cnt
    ans = 1
    for p in primes:
        ans = (ans * (dp[N][p] + 1)) % MOD
    print(ans)


if __name__ == "__main__":
    main()
```

### cluster 4: 4% of solutions | same approach? [ ]

`a:items c:dict c:for c:nested_loop c:while`

```python
# s804224069
# coding: utf-8

num = int(input().rstrip())

md = 1000000000 + 7

cnt = {}


def prime_devide(n):
    current = n

    ret = {}
    div = 2
    while current > 1:
        if current % div == 0:
            ret[div] = 0
            while current % div == 0:
                ret[div] += 1
                current = int(current / div)
        div += 1
    return ret


if num == 1:
    print(1)

else:
    for i in range(2, num + 1):
        tmp = prime_devide(i)
        for k, v in tmp.items():
            if k in cnt:
                cnt[k] += v
            else:
                cnt[k] = v
    ans = 1
    for k, v in cnt.items():
        ans *= (v + 1)
        ans = ans % md
    ans = ans % md
    print(ans)
```

```python
# s473869505
from collections import Counter

def factor(n):
    Ret = []
    for i in range(2, n + 1):
        while n % i == 0:
            n = n // i
            Ret.append(i)
    if len(Ret) == 0:
        return [n, ]
    else:
        return Ret

n = int(input())
fact = []

for i in range(2, n + 1):
    fact += factor(i)

ans = 1
for k, v in Counter(fact).items():
    ans *= v + 1
    ans %= 10**9 + 7
print(ans)
```

### cluster 5: 3% of solutions | same approach? [ ]

`a:get a:values c:dict c:for c:nested_loop c:while`

```python
# s996900256
N = int(input())
mod = 10**9 + 7

pf = {}
for i in range(2, N+1):
    for j in range(2, int(i**0.5)+1):
        while i % j == 0:
            pf[j] = pf.get(j, 0) + 1
            i //= j
    if i > 1:
        pf[i] = pf.get(i, 0) + 1

ans = 1
for p in pf.values():
    ans = ans * (p+1) % mod

print(ans)
```

```python
# s765832483
N=int(input())
pf={}
m=0
insuu=[0]*(N+1)
p=10**9+7
for i in range(1,N+1):
    m=i
    for j in range(2,int(m**0.5)+1):
        while m%j==0:
            pf[j]=pf.get(j,0)+1
            m//=j
    if m>1:pf[m]=1
    #print(pf)
    keys=list(pf.keys())
    values=list(pf.values())
    pf={}
    for j in range(len(keys)):
        insuu[keys[j]]=insuu[keys[j]]+values[j]
    #print(insuu)
    #input()
    #print(l)	#これでlistになった
ans=1
for i in range(N+1):
    if insuu[i]>0:
        ans=(ans*(insuu[i]+1))%p
print(ans%p)
```

### cluster 6: 1% of solutions | same approach? [ ]

`c:for c:nested_loop`

```python
# s980826413
n = int(input())
s = [2]
q = 1

for i in range(n+1):
	if i<3:
		continue
	t = []
	for j in range(len(s)):
		t.append((i)%s[j])
	if 0 in t:
		q = 3
	else:
		s.append(i)

x = 1

for i in range(len(s)):
	m = 0
	for j in range(10):
		m += n//(s[i]**(j+1))
	x *= m+1
print(x%(10**9+7))
```

```python
# s796895778
N=int(input())
list1=[]
for i in range(1001):
    list1.append(0)

for j in range(1,N+1):
    A=j
    for k in range(2,N+1):
        for l in range(11):
            if A%k==0:
                list1[k]+=1
                A=A/k
            else:
                break
ans=1
for m in range(1,len(list1)):
    if list1[m]==0:
        pass
    else:
        ans*=list1[m]+1
        if ans>=10**9+7:
            ans=ans%(10**9+7)
            
print(ans)
```

### cluster 7: 2% of solutions | same approach? [ ]

`c:for c:nested_loop c:while f:math.factorial m:math`

```python
# s122663076
from math import sqrt, factorial

n = int(input())

MAX_VAL = n
prime = [1] * (MAX_VAL+1)
prime[0] = prime[1] = 0
for i in range(2, int(sqrt(MAX_VAL))+1):
    if prime[i]:
        for k in range(2*i, MAX_VAL+1, i):
            prime[k] = 0

res = 1
for i, p in enumerate(prime):
    m = factorial(n)
    if p:
        cnt = 0
        while m % i == 0:
            cnt += 1
            m //= i
        res *= cnt + 1
        res %= 10**9+7

print(res)
```

```python
# s826327911
from math import factorial

n = int(input())
f = factorial(n)

mod = 10 ** 9 + 7

def primes(n):
    is_prime = [True] * (n + 1)
    is_prime[0] = False
    is_prime[1] = False
    for i in range(2, int(n ** 0.5) + 1):
        if not is_prime[i]:
            continue
        for j in range(i * 2, n + 1, i):
            is_prime[j] = False
    return [i for i in range(n + 1) if is_prime[i]]

ans = 1
for p in primes(n):
    temp = 1
    while f % p == 0:
        temp += 1
        f //= p
    ans = (ans * temp) % mod
print(ans)
```

### cluster 8: 4% of solutions | same approach? [ ]

`c:for c:nested_loop c:while f:math.sqrt m:math`

```python
# s688800487
import math

N = int(input())

MOD = 10 ** 9 + 7

# 試し割り法(2以外の偶数は捨てる方法を追加)
def check_prime(n):
    flag = True

    # n:evenかつ2でないならば素数でない
    # n=1は素数でない,n=0も実装しやすいように入れておく
    if (n % 2 == 0 and n != 2) or n == 0 or n == 1:
        flag = False
        return(flag)

    # n:oddまたは2のときは考える
    else:
        # 2からrootnまでに約数は存在しうる
        for i in range(2, math.floor(math.sqrt(n))+1):
            if n % i == 0:
                flag = False
                break
        return(flag)

# N以下の素数を格納
prime = []
for i in range(N+1):
    if check_prime(i):
        prime.append(i)

M = len(prime)
cnt = [0]*M # primeで割れる個数を格納
for i in range(1, N+1):
    for j in range(M):
        p = prime[j]
        if p > i:
            break
        else:
            while i % p == 0:
                i //= p
                cnt[j] += 1

ans = 1
for i in range(M):
    ans *= cnt[i] + 1
    ans %= MOD
print(ans)
```

```python
# s743670599
mod=10**9+7
import math
n=int(input())
ans=1
l=[0]*n
for ii in range(2,n+1):
  i=ii
  for j in range(2,int(math.sqrt(i))+1):
    if i%j==0:
      cnt=0
      while  i%j==0:
        cnt+=1;i//=j
      l[j-1]+=cnt
  if i!=1:
    l[i-1]+=1
for i in l:
  ans*=(i+1)
  ans%=mod
print(ans)
```

### cluster 9: 1% of solutions | same approach? [ ]

`c:for c:while`

```python
# s835733251
MOD = 10 ** 9 + 7
def prime_factorize(n):
    a = []
    while n % 2 == 0:
        a.append(2)
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            a.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        a.append(n)
    return a
n = int(input())
cnt = [0]*10000
sum = []
for i in range(2, n + 1):
    sum += prime_factorize(i)

for x in sum:
    cnt[x] += 1
ans = 1
for i in range(len(cnt)):
    if cnt[i] > 0:
        ans *= (cnt[i]+1)
print(ans % MOD)
```

```python
# s587454237
def prime_factorize(n):
    while n % 2 == 0:
        a[2] += 1
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            a[f] += 1
            n //= f
        else:
            f += 2
    if n != 1:
        a[n] += 1

N = int(input())
a = [0]*(N+1)
for i in range(2, N+1):
    prime_factorize(i)
ans = 1
for i in a:
    if i > 0:
        ans *= (i+1)
big = 10**9 + 7
print(ans % big)
```

### cluster 10: 2% of solutions | same approach? [ ]

`a:values c:comprehension c:dict c:for c:nested_loop c:while f:collections.Counter m:collections`

```python
# s877383088
from collections import Counter

MOD = 10 ** 9 + 7


def factorization(n):
    arr = dict()
    temp = n
    for i in range(2, int(-(-n ** 0.5 // 1)) + 1):
        if temp % i == 0:
            cnt = 0
            while temp % i == 0:
                cnt += 1
                temp //= i
            arr[i] = cnt

    if temp != 1:
        arr[temp] = 1

    if not arr and n != 1:
        arr[n] = 1

    return arr


ct = Counter()
for i in range(2, int(input()) + 1):
    ct.update(factorization(i))

ans = 1
for t in ct.values():
    ans = (ans * (t + 1)) % MOD
print(ans)
```

```python
# s781772307
N = int(input())

from collections import Counter

MOD = 10**9+7

def prime_factorize(n):
    res = []
    for i in range(2, int(n**0.5)+1):
        while n % i == 0:
            res.append(i)
            n //= i
    if n != 1:
        res.append(n)
    return res

prime_fac = []
for i in range(1, N+1):
    prime_fac.extend(prime_factorize(i))

c = Counter(prime_fac)

ans = 1
for v in c.values():
    ans *= v+1
    ans %= MOD
print(ans)
```

### cluster 11: 1% of solutions | same approach? [ ]

`b:all c:comprehension c:for c:nested_loop c:while`

```python
# s718055542
n = int(input())
x,answer = [2],1
if n != 1:
	for i in range(2,n+1):
		if all(i%j != 0 for j in x):
			x.append(i)
	for i in x:
		num,num2 = 1,0
		while i**num<=n:
			a = i**num
			num2 += (n-n%a)//a
			num += 1
		answer = answer*(num2+1)%(10**9+7)
print(answer)
```

```python
# s784875614
N = int(input())
mod = 10**9+7
prime = [2]
for i in range(3,N+1):
  if(all(i%p for p in prime)):
    prime.append(i)

ans = 1
for p in prime:
  tmp = N
  cnt = 0
  while tmp != 0:
    cnt += tmp//p
    tmp //= p
  ans = ans*(cnt+1) % mod
print(ans)
```

### cluster 12: 1% of solutions | same approach? [ ]

`b:enumerate c:comprehension c:for c:nested_loop c:while`

```python
# s152017922
def prime(x):
    y = list(range(1, x + 1))
    y[0] = 0
    x_sqrt = x ** 0.5
    for i in y:
        if i > x_sqrt:
            break
        elif i == 0:
            continue
        for not_prime in range(2 * i, x + 1, i):
            y[not_prime - 1] = 0
    return [i for i in y if i > 0]

n = int(input())
MOD = 10 ** 9 + 7
primes = prime(n)
m = [0 for _ in range(len(primes))]
for i, p in enumerate(primes):
    for j in range(1, n + 1):
        while(j % p == 0):
            m[i] += 1
            j = j // p
ans = 1
for i in m:
    ans *= (i + 1)
    ans = ans % MOD
print(ans)
```

```python
# s601172435
def get_primes(n):
	primes = [True for i in range(n+1)]
	primes[0] = False
	primes[1] = False
	for i in range(2, n+1):
		if i*i > n:
			break
		if not primes[i]:
			continue
		for non_prime in range(2 * i, n+1, i):
			primes[non_prime] = False
	return [i for i, prime in enumerate(primes) if prime]


def main():
	N = int(input())
	ans = 1
	DIV = 10**9+7
	primes = get_primes(N)
	d = [1]*len(primes)

	for i, p in enumerate(primes):
		q = p
		while N >= q:
			d[i] += N//q
			q *= p

	for div_num in d:
		ans *= div_num
		ans %= DIV
	print(ans)


if __name__ == '__main__':
    main()
```

### cluster 13: 1% of solutions | same approach? [ ]

`c:comprehension c:for c:nested_loop c:while m:math`

```python
# s875744505
primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 
          53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107,
          109, 113, 127, 131, 137, 139, 149, 151, 157, 163, 167,
          173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229,
          233, 239, 241, 251, 257, 263, 269, 271, 277, 281, 283,
          293, 307, 311, 313, 317, 331, 337, 347, 349, 353, 359,
          367, 373, 379, 383, 389, 397, 401, 409, 419, 421, 431,
          433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491,
          499, 503, 509, 521, 523, 541, 547, 557, 563, 569, 571, 
          577, 587, 593, 599, 601, 607, 613, 617, 619, 631, 641, 
          643, 647, 653, 659, 661, 673, 677, 683, 691, 701, 709, 
          719, 727, 733, 739, 743, 751, 757, 761, 769, 773, 787, 
          797, 809, 811, 821, 823, 827, 829, 839, 853, 857, 859, 
          863, 877, 881, 883, 887, 907, 911, 919, 929, 937, 941, 
          947, 953, 967, 971, 977, 983, 991, 997]         

def nCr(n,r):
  N = 1
  R = 1
  for m in range(n-r,n+1):
    N *= m
    
  for m in range(2,r+1):
    R *= m
    
  return N//R
    

n = int(input())
primes = [p for p in primes if p <= n]
numpow = []
for p in primes:
  i = 1
  tmp = 0
  divisor = p
  while divisor <= n:
    tmp += (n // divisor)
    i += 1
    divisor = p**i
  numpow.append(tmp)

import math    
numpow = [i+1 for i in numpow]
y = math.prod(numpow)
print(y % (10**9+7))
```

```python
# s415249488
# -*- coding: utf-8 -*-
import math
def isPrime(n):
    i = 2
    while i*i <= n:
        if n%i == 0:
            return False
        i += 1
    return True

table = []
N = int(input())
for tmp in range(2,N+1):
    if isPrime(tmp):
        table.append(tmp)

table2 = [0 for i in range(len(table))]

factorial = 1
for num in range(2,N+1):
    factorial *= num
    factor = 0
    for i in table:
        while num >= i and num%i == 0:
            table2[factor] += 1
            num /= i
        factor += 1

ans = 1
for tmp2 in table2:
    ans *= tmp2+1

#for num in range (1, factorial+1):
#    if factorial % num == 0:
#       ans += 1 

ans = ans % ((10 ** 9) + 7)
print(ans)
```

### cluster 14: 1% of solutions | same approach? [ ]

`c:while f:math.factorial m:math`

```python
# s049532179
import math 
n=int(input())
s=math.factorial(n)
mod=10**9+7
i=2
cnt=0
ans=1
while s!=1:
	if s%i==0:
		cnt+=1
		s//=i
	else:
		ans*=(cnt+1)
		cnt=0
		i+=1
print(ans*(cnt+1)%mod)
```

```python
# s441694387
import math

N = int(input())
N = math.factorial(N) 

i = 2 
num = 1
ans = 1

while N != 1: 
    if N % i == 0:
        N = N // i
        num += 1
    else:
        ans *= num
        num = 1
        i += 1
ans *= num
ans %= (10 ** 9) + 7

print(ans)
```

### cluster 15: 0% of solutions | same approach? [ ]

`a:__pow__ a:inv a:values c:bitwise c:class c:comprehension c:dict c:for c:while f:collections.Counter m:collections`

```python
# s534800870
def prime_factorize(n):
    a = []
    while n % 2 == 0:
        a.append(2)
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            a.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        a.append(n)
    return a

class Mint:
    
    MOD = 10**9+7
    
    def __init__(self, x=0):
        self.x = (x%self.MOD + self.MOD) % self.MOD
    
    def __iadd__(self, other):
        self.x += other.x
        if self.x >= self.MOD:
            self.x -= self.MOD
        return self
    
    def __isub__(self, other):
        self.x += self.MOD - other.x
        if (self.x >= self.MOD):
            self.x -= self.MOD
        return self
    
    def __imul__(self, other):
        self.x *= other.x
        self.x %= self.MOD;
        return self;
    
    def __add__(self, other):
        ans = Mint(self.x)
        ans += other
        return ans
        
    def __sub__(self, other):
        ans = Mint(self.x)
        ans -= other
        return ans
    
    def __mul__(self, other):
        ans = Mint(self.x)
        ans *= other
        return ans
    
    def __pow__(self, n):
        if n == 0:
            return Mint(1)
        a = self.__pow__(n >> 1)
        a *= a
        if n&1:
            a *= self
        return a
    
    def inv(self):
        return self**(self.MOD-2)
    
    def __ifloordiv__(self, other):
        self *= other.inv()
        return self
    
    def __floordiv__(self, other):
        ans = Mint(self.x)
        ans //= other
        return ans
        

N = int(input())
from collections import Counter

def Main(N):
    if N == 1:
        return 1
    ans = []
    for i in range(2, N+1):
        ans += prime_factorize(i)
    counter = Counter(ans)
    val = [v+1 for v in counter.values()]
    a = Mint(1)
    for v in val:
        a *= Mint(v)
    return a.x
          
                    
print(Main(N))
```

### cluster 16: 0% of solutions | same approach? [ ]

`a:_init_table a:factor_iter a:prime_iter a:values b:filter b:next c:class c:comprehension c:dict c:for c:generator c:lambda c:nested_loop c:while f:collections.Counter f:doctest.testmod f:functools.reduce f:itertools.chain.from_iterable f:itertools.takewhile m:collections m:doctest m:functools m:itertools`

```python
# s159844749
#!/usr/bin/env python3
import sys

MOD = 1000000007  # type: int


def solve(N: int):
    from itertools import chain
    from collections import Counter
    from functools import reduce
    pu = PrimeUtil(N+1)
    c = Counter(chain.from_iterable(pu.factor_iter(i) for i in range(2, N+1)))
    return reduce(lambda a,b: a*(b+1)%MOD, c.values(), 1)

class PrimeUtil:

    def __init__(self, size):
        self.size = size
        self._init_table()
  
    def _init_table(self):
        from itertools import takewhile
        self._is_prime = [True] * self.size
        self._is_prime[0] = False
        self._is_prime[1] = False
        for i in takewhile(lambda x: x*x<=self.size, range(self.size)):
            if not self._is_prime[i]:
                continue
            for j in range(i+i, self.size, i):
                self._is_prime[j] = False

    def prime_iter(self):
        return filter(lambda x: self._is_prime[x], range(self.size))

    def primes(self):
        return tuple(self.prime_iter())

    def factor_iter(self, n):
        from itertools import takewhile
        m = n
        for p in self.prime_iter():
            while m % p == 0:
                yield p
                m //= p
            if m == 1:
                return
    
    def factors(self, n):
        return tuple(self.factor_iter(n))

# Generated by 1.1.7.1 https://github.com/kyuridenamida/atcoder-tools
def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    print(solve(N))

def test():
    import doctest
    doctest.testmod()

if __name__ == '__main__':
    #test()
    main()
```

### cluster 17: 0% of solutions | same approach? [ ]

`a:add a:remove a:values b:set c:dict c:for c:nested_loop c:set c:while f:math.sqrt m:math`

```python
# s898847737
import math


def __sieve(num):
    sieved_set = set()
    for i in range(2, num + 1):
        sieved_set.add(i)

    # エラトステネスの篩法で素数を計算する
    for i in range(2, int(math.sqrt(num)) + 1):
        for j in range(2, num + 1):
            if (j % i == 0) and (j != i) and (j in sieved_set):
                sieved_set.remove(j)

    return sieved_set


def __calc_divisor(num, prime_count_array):
    for prime in prime_count_array:
        count = 0
        temp_divided = num
        while temp_divided % prime == 0:
            count += 1
            temp_divided /= prime
        prime_count_array[prime] += count


n = int(input())

# 素数を計算
primes = __sieve(n)

# N! の各項について、素因数分解する
prime_count_array = {}
for i in primes:
    prime_count_array[i] = 0
for i in range(2, n + 1):
    __calc_divisor(i, prime_count_array)

# 素因数分解結果から約数の個数を計算
divisor_count = 1
for divisor_count_of_prime in prime_count_array.values():
    divisor_count *= (divisor_count_of_prime + 1)

# 出力用に余りを算出
print(divisor_count % (10 ** 9 + 7))
```

### cluster 18: 0% of solutions | same approach? [ ]

`a:count a:encode a:fileno a:getvalue a:seek a:tell a:truncate b:max c:class c:for c:lambda c:maxmin c:nested_loop c:ternary c:while f:io.BytesIO f:math.ceil f:math.sqrt f:os.fstat f:os.read f:os.write m:bisect m:collections m:decimal m:heapq m:io m:itertools m:math m:os m:string`

```python
# s915431455
# @oj: atcoder
# @id: hitwanyang
# @email: 296866643@qq.com
# @date: 2020-08-16 22:01
# @url:https://atcoder.jp/contests/abc052/tasks/arc067_a
import sys,os
from io import BytesIO, IOBase
import collections,itertools,bisect,heapq,math,string
from decimal import *
# region fastio

BUFSIZE = 8192

BUFSIZE = 8192

class FastIO(IOBase):
    newlines = 0

    def __init__(self, file):
        self._fd = file.fileno()
        self.buffer = BytesIO()
        self.writable = "x" in file.mode or "r" not in file.mode
        self.write = self.buffer.write if self.writable else None

    def read(self):
        while True:
            b = os.read(self._fd, max(os.fstat(self._fd).st_size, BUFSIZE))
            if not b:
                break
            ptr = self.buffer.tell()
            self.buffer.seek(0, 2), self.buffer.write(b), self.buffer.seek(ptr)
        self.newlines = 0
        return self.buffer.read()

    def readline(self):
        while self.newlines == 0:
            b = os.read(self._fd, max(os.fstat(self._fd).st_size, BUFSIZE))
            self.newlines = b.count(b"\n") + (not b)
            ptr = self.buffer.tell()
            self.buffer.seek(0, 2), self.buffer.write(b), self.buffer.seek(ptr)
        self.newlines -= 1
        return self.buffer.readline()

    def flush(self):
        if self.writable:
            os.write(self._fd, self.buffer.getvalue())
            self.buffer.truncate(0), self.buffer.seek(0)


class IOWrapper(IOBase):
    def __init__(self, file):
        self.buffer = FastIO(file)
        self.flush = self.buffer.flush
        self.writable = self.buffer.writable
        self.write = lambda s: self.buffer.write(s.encode("ascii"))
        self.read = lambda: self.buffer.read().decode("ascii")
        self.readline = lambda: self.buffer.readline().decode("ascii")


sys.stdin, sys.stdout = IOWrapper(sys.stdin), IOWrapper(sys.stdout)
input = lambda: sys.stdin.readline().rstrip("\r\n")
# ------------------------------
def main():
    n=int(input())
    mod=10**9+7
    d=[0]*(n+1)
    def check(x):
        for i in range(2,math.ceil(math.sqrt(x))+1):
            if x%i==0:
                return False
        return True
    q=[2]
    for j in range(3,1001):
        if check(j):
            q.append(j)
    while n>1:
        temp=n
        while temp!=1:
            for i in q:
                if temp%i==0:
                    d[i]+=1
                    temp=temp//i
                    break
        n=n-1
    ans=1
    for x in d:
        if x!=0:
            ans=ans*(x+1)
    print (ans%mod)
if __name__ == "__main__":
    main()
```

### cluster 19: 1% of solutions | same approach? [ ]

`a:count b:set c:for c:nested_loop c:set c:while`

```python
# s062837138
import math
def factorize(n):
    b = 2
    fct = []
    while b * b <= n:
        while n % b == 0:
            n //= b
            fct.append(b)
        b = b + 1
    if n > 1:
        fct.append(n)
    return fct
mod = 10**9 + 7
N = int(input())
N = math.factorial(N)
div = factorize(N)
setdiv = set(div)
ans = 1
for d in setdiv:
    ans *= div.count(d) + 1
print(ans%mod)
```

```python
# s959476813
N = int(input())
ps = { 2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31 }
bs = []
for n in range(1, N+1):
  a = n
  while a > 1:
    prime = True
    for p in ps:
      if a%p == 0:
        prime = False
        bs.append(p)
        a = a//p
    if prime:
      bs.append(a)
      a = 1
#print(bs)
ps2 = set(bs)
r = 1
for p in ps2:
  c = bs.count(p)
  r = r*(c+1)%1000000007
print(r)
```

### cluster 20: 0% of solutions | same approach? [ ]

`a:count b:set c:for c:set c:while f:math.factorial m:math`

```python
# s397106407
N = int(input())

import math

def prime_factorize(n):
    a = []
    while n % 2 == 0:
        a.append(2)
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            a.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        a.append(n)
    return a

num = prime_factorize(math.factorial(N))
ans = 1
num_list = set(num)

mod = 10**9+7

for x in num_list:
    ans = ans*(num.count(x)+1)%mod
    
print(ans)
```

### cluster 21: 0% of solutions | same approach? [ ]

`a:difference_update a:extend a:values b:set c:dict c:for c:nested_loop c:set c:while f:collections.Counter m:collections`

```python
# s387696210
# C - Factors of Factorial

import collections

N = int(input())

# n以下の全ての素数のセットを返す関数
def prime_set(n):
    primes = set(range(2, n+1))
    for i in range(2, int(n**0.5) + 1):
        primes.difference_update(range(i*2, n+1, i))
    return primes

# nを素因数分解して素因数の全リストを返す関数
def prime_factors(n):
    f = []
    for i in prime_set(int(n**0.5) + 1):
        while n % i == 0:
            f.append(i)
            n //= i
    if n > 1:
        f.append(n)
    return f

N_factorial_prime_factors = []
for i in range(1, N+1):
    N_factorial_prime_factors.extend(prime_factors(i))
    
N_factorial_prime_factors = collections.Counter(N_factorial_prime_factors)
ans = 1
for x in N_factorial_prime_factors.values():
    ans *= x + 1
    ans %= 10**9 + 7
    
print(ans)
```

### cluster 22: 0% of solutions | same approach? [ ]

`a:extend a:items a:keys a:setdefault b:abs c:dict c:for c:while`

```python
# s412335881
def divisor(n):
    if n % 2 == 0:
        return 2
    elif n % 3 == 0:
        return 3
    maxitr = intSqrt(n)
    i = 1
    while True:
        i += 4
        if i > maxitr:
            return n
        elif n % i == 0:
            return i
        i += 2
        if i > maxitr:
            return n
        elif n % i == 0:
            return i


def factorization(n, simple=True):
    result = []
    while n > 1:
        div = divisor(n)
        result.append(div)
        n //= div
    return result


def intSqrt(n):
    x = 1
    while True:
        x2 = (x + n // x) // 2
        if abs(x - x2) <= 1:
            break
        x = x2
    return x2


def ABC052C(n):
    factor = []
    for i in range(2, n+1):
        factor.extend(factorization(i))
    # index, counts = sp.unique(factor, return_counts=True)
    d = {}
    for c in factor:
        if c in d.keys():
            d[c] += 1
        else:
            d.setdefault(c, 1)
    ans = 1
    for key, value in d.items():
        ans = (ans * (value + 1)) % 1000000007
    print(ans)

ABC052C(int(input()))
```

### cluster 23: 0% of solutions | same approach? [ ]

`a:extend a:items c:comprehension c:dict c:for c:nested_loop c:while f:collections.Counter f:math.sqrt m:collections m:math`

```python
# s630529754
import math
import collections
#試し割法
def trial_division(n):
    #素因数を格納するリスト
    factor = []
    #2から√n以下の数字で割っていく
    tmp = int(math.sqrt(n)) + 1
    for num in range(2,tmp):
        while n % num == 0:
            n //= num
            factor.append(num)
    #リストが空ならそれは素数
    if n == 1:
        return factor
    if not factor:
        return [n]
    else:
        factor.append(n)
        return factor

n = int(input())
kai = [0 for _ in range(n+1)]
MOD = 10**9 + 7
l = []

for i in range(1, n+1):
    l.extend(trial_division(i))
c = collections.Counter(l)

s = 1
for key, value in c.items():
    s *= (value + 1)
    s %= MOD

print(s)
```

### cluster 24: 1% of solutions | same approach? [ ]

`a:extend a:items c:dict c:for c:while f:collections.Counter m:collections`

```python
# s525776542
from collections import Counter
N = int(input())
def prime_factors(n):
    i = 2
    factors = []
    while i * i <= n:
        if n % i:
            i += 1
        else:
            n //= i
            factors.append(i)
    if n > 1:
        factors.append(n)
    return factors
factors2 = []
for i in range(N):
    factors2.extend(prime_factors(i+1))
cc = Counter(factors2)
ans = 1
inf = 10 ** 9 + 7 
for c in cc.items():
    ans *= c[1]+1
if N == 1:
    print(1)
else:
    print(ans % inf)
```

```python
# s610580668
from collections import Counter
n = int(input())
def prime_factorize(n):
    a = []
    while n % 2 == 0:
        a.append(2)
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            a.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        a.append(n)
    return a

lst=[]
for i in range(n):
    lst.extend(prime_factorize(i+1))
lst=Counter(lst)
ans=1
INF=1000000007
for i in lst.values():
    ans*=i+1
    ans%=INF
print(ans)
```

### cluster 25: 0% of solutions | same approach? [ ]

`a:extend a:values c:dict c:for c:lambda c:nested_loop c:while f:collections.Counter f:functools.reduce m:collections m:functools`

```python
# s923808812
from collections import Counter
from functools import reduce
n=int(input())
l=[]

for j in range(2,n+1):
  b=j
  for i in range(2,j+1):
    while not b%i:
      l.extend([i])
      b//=i
o=Counter(l)
p=int(1e9+7)
if n!=1:
  v=reduce(lambda x,y:x*y,map(lambda x:x+1,o.values()))%p
else:
  v=1
print(v)
```

### cluster 26: 0% of solutions | same approach? [ ]

`a:get a:items a:join b:pow c:comprehension c:dict c:for c:nested_loop c:while m:collections m:heapq m:itertools m:math`

```python
# s156102170
import sys
sys.setrecursionlimit(10 ** 6)
# input = sys.stdin.readline    ####
def int1(x): return int(x) - 1
def II(): return int(input())

def MI(): return map(int, input().split())
def MI1(): return map(int1, input().split())

def LI(): return list(map(int, input().split()))
def LI1(): return list(map(int1, input().split()))
def LLI(rows_number): return [LI() for _ in range(rows_number)]

def SI(): return input().split()

def printlist(lst, k='\n'): print(k.join(list(map(str, lst))))
INF = float('inf')

from math import ceil, floor, log2
from collections import deque
from itertools import combinations as comb, combinations_with_replacement as comb_w, accumulate, product
from heapq import heapify, heappop, heappush

def solve():
    n = II()

    fact = {}
    for i in range(2, n+1):
        # iを素因数分解
        for j in range(2, int(pow(i, 0.5))+1):
            if i % j: continue
            ex = 0
            while i % j == 0:
                i = i // j
                ex += 1
            fact[j] = fact.get(j, 0) + ex
        if i != 1:
            fact[i] = fact.get(i, 0) + 1
    # print(fact)

    mod = 1000000007
    ans = 1
    for (num, ex) in fact.items():
        ans = ans * (ex + 1)
        ans %= mod
    print(ans)


if __name__ == '__main__':
    solve()
```

### cluster 27: 1% of solutions | same approach? [ ]

`a:get a:keys c:dict c:for c:nested_loop c:while f:math.factorial m:math`

```python
# s615751332
import math
def prime_factorize(num):
    """
    This function performs prime factorization on the input natural number.
    The result is returned in the form of a dictionary with the prime number as the key
    and its number as the value.
    :param num:
    :return prime_factor: Dictionary with the prime number as the key and its number as the value.
    """
    prime_factor = {}
    i = 2
    while i ** 2 <= num:
        while num % i == 0:
            num //= i
            if i in prime_factor.keys():
                prime_factor[i] += 1
            else:
                prime_factor[i] = 1
        i += 1
    if num > 1:
        prime_factor[num] = 1
    return prime_factor


n = int(input())
n_fra = math.factorial(n)
p_f = prime_factorize(n_fra)
count = 1

for k, v in p_f.items():
    count *= (v+1)
    count %= 10**9+7
print(count)
```

```python
# s343748595
from math import factorial# from math
N = int(input())

def pdwn(n):
    i=2
    z={}
    while i*i<=n:
        while n%i==0:
            n//=i
            z[i] = z.get(i,0) + 1
        i+=1
    if n>1:z[n] = z.get(n,0) + 1
    g = 1
    for y in z.keys():g *= z[y] + 1
    return g

print(pdwn(factorial(N))%(10**9+7))
```

### cluster 28: 0% of solutions | same approach? [ ]

`a:get a:values b:dict b:enumerate c:dict c:for c:nested_loop`

```python
# s316952690
from sys import stdin

N= int(stdin.readline().rstrip())
values = list(range(1,N+1))

c = 1000000007

count = dict()
for i, v in enumerate(values):
  if v > 1:
    count[v] = count.get(v, 0) + 1
    for j in range(i+1, N):
      if (values[j] % v == 0):
          values[j] /= v
          count[v] += 1

result = 1
for v in count.values():
  result = (result * (v + 1)) % c
print(result)
```

### cluster 29: 0% of solutions | same approach? [ ]

`a:get a:values c:dict c:for c:recursion`

```python
# s304465198
N=int(input())
pList={}
mod = 10**9+7
def soinsuu(x):
    if x==1:return
    for p in pList:
        if x%p==0:
            pList[p] += 1
            return soinsuu(x//p)
    pList[x] = pList.get(x,0)+1
    return
for n in range(2,N+1):
    soinsuu(n)
ans = 1
for i in pList.values():
    ans = (ans*(i+1))%mod
print(ans)
```

### cluster 30: 0% of solutions | same approach? [ ]

`a:items a:sort a:values c:dict c:for c:nested_loop c:sort c:while f:math.sqrt m:math`

```python
# s885915661
import math


# 素数判定
def is_prime(n):
    for i in range(2, int(math.sqrt(n) + 1)):
        if n % i == 0:
            return False
    return True


# 約数列挙
def get_divisor(n, is_sort=False):
    divisors = [1]
    for i in range(2, int(math.sqrt(n) + 1)):
        if n % i == 0:
            divisors.append(i)
            other_div = n // i
            if i != other_div:
                divisors.append(other_div)
    divisors.append(n)
    if is_sort:
        divisors.sort()
    return divisors


# 素因数分解
def prime_factor(n):
    factors = {}
    for i in range(2, int(math.sqrt(n) + 1)):
        if n % i == 0:
            factors[i] = 0
        while n % i == 0:
            n = n // i
            factors[i] += 1
        if n == 1:
            break
    if n != 1:
        factors[n] = 1
    return factors


if __name__ == '__main__':
    n = int(input())
    prime_dict = {}
    for i in range(2, n + 1):
        prime_dict[i] = 1
        for key, value in prime_factor(i).items():
            prime_dict[key] += value

    ans = 1
    for i in prime_dict.values():
        ans = ans * i
    print(ans % (10 ** 9 + 7))
```

### cluster 31: 0% of solutions | same approach? [ ]

`a:items a:values b:dict c:dict c:for c:nested_loop c:while f:collections.Counter m:collections m:math`

```python
# s347515463
#52c
import math
import collections

MODBY = 7 + 10**9

N = int(input()) #10**3

def prime_factorize(n):
    a = []
    while n % 2 == 0:
        a.append(2)
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            a.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        a.append(n)
    return a

pf_dict = dict()

for i in range(2,N+1):
    c = collections.Counter(prime_factorize(i))
    for j in c.items():
        if j[0] not in pf_dict:
            pf_dict[j[0]] = j[1]
        else:
            pf_dict[j[0]] += j[1]

ans = 1
for i in  pf_dict.values():
    ans = ans*(i+1)
    
print(ans%MODBY)
```

### cluster 32: 0% of solutions | same approach? [ ]

`a:items a:values c:comprehension c:dict c:for c:lambda c:nested_loop c:while f:collections.Counter m:bisect m:collections m:copy m:heapq m:itertools m:math m:string`

```python
# s830576326
import bisect, collections, copy, heapq, itertools, math, string, sys
input = lambda: sys.stdin.readline().rstrip() 
sys.setrecursionlimit(10**7)
INF = float('inf')
MOD = 10 ** 9 + 7
def I(): return int(input())
def F(): return float(input())
def SS(): return input()
def LI(): return [int(x) for x in input().split()]
def LI_(): return [int(x)-1 for x in input().split()]
def LF(): return [float(x) for x in input().split()]
def LSS(): return input().split()

def sieve(n):
    is_prime = [True for _ in range(n+1)]
    is_prime[0] = False
    is_prime[1] = False
    for i in range(2, int(n**0.5)+1):
        if is_prime[i]:
            for j in range(i*2, n+1, i):
                is_prime[j] = False
    return [i for i in range(n+1) if is_prime[i]]

def primeFactorization(n, primes):
    ans = []
    temp = n
    for p in primes:
        while temp%p == 0:
            ans.append(p)
            temp //= p
    if temp > 1:
        ans.append(temp)
    return collections.Counter(ans)

def resolve():
    N = I()

    primes = sieve(N)
    cnt = collections.Counter()
    
    for i in range(2, N + 1):
        pf = primeFactorization(i, primes)
        for k, v in pf.items():
            cnt[k] += v

    ans = 1
    for i in cnt.values():
        ans *= (i + 1)
        ans %= MOD

    print(ans)

if __name__ == '__main__':
    resolve()
```

### cluster 33: 0% of solutions | same approach? [ ]

`a:items c:comprehension c:dict c:for c:lambda c:nested_loop c:while f:collections.Counter f:math.sqrt m:bisect m:collections m:copy m:functools m:itertools m:math m:pprint`

```python
# s928951791
import sys
from functools import reduce
import copy
import math
from pprint import pprint
import collections
import bisect
import itertools


sys.setrecursionlimit(4100000)


def inputs(num_of_input):
    ins = [input() for i in range(num_of_input)]
    return ins


def int_inputs(num_of_input):
    ins = [int(input()) for i in range(num_of_input)]
    return ins


def solve(inputs):
    N = int(inputs[0])
    SSSS = 1000000007
    count = collections.Counter()

    for i in range(1, N+1):
        target = i
        is_end = False
        while not is_end:
            is_end = True
            for j in range(2, int(math.sqrt(target)+1)):
                if target % j == 0:
                    count[j] += 1
                    target = target // j
                    is_end = False
                    break
            if is_end and target != 1:
                count[target] += 1
    c = 1
    for k, v in count.items():
        c *= (v + 1)
        c = c % SSSS
    return c


def string_to_int(string):
    return list(map(lambda x: int(x), string.split()))


if __name__ == "__main__":
    ret = solve(inputs(1))
    print(ret)
```

### cluster 34: 2% of solutions | same approach? [ ]

`a:items c:dict c:for c:lambda c:nested_loop c:while f:collections.defaultdict m:collections`

```python
# s060174249
import math
from collections import defaultdict
def prime_factorize(n):
    prime_numbers = []
    for p in range(2, int(math.sqrt(n)+1)):
        if n % p != 0:
            continue
        while n % p == 0:
            n /= p
            prime_numbers.append(p)

    if n != 1:
        prime_numbers.append(n)
    return prime_numbers

def solve():
    N = int(input())
    MOD = 10 ** 9 + 7

    counter = defaultdict(int)
    for i in range(N,0,-1):
        primes = prime_factorize(i)
        for prime in primes:
            counter[prime] += 1

    ans = 1
    for prime, count in counter.items():
        ans *= count + 1
    
    print(ans % MOD)

if __name__ == '__main__':
    solve()
```

```python
# s915020556
from collections import defaultdict
import math
n = math.factorial(int(input()))
i = 2
factors = defaultdict(int)
ans = 1
while i**2 <= n:
    while n%i==0:
        n //= i
        factors[i] += 1
    i += 1
if n > 1:
    factors[n] += 1
for k,v in factors.items():
    ans = (ans*(v+1))%(10**9+7)
print(ans)
```

### cluster 35: 0% of solutions | same approach? [ ]

`a:join a:keys c:comprehension c:dict c:for c:while f:collections.Counter m:bisect m:collections m:heapq m:itertools m:math m:operator`

```python
# s116608867
import sys
input = sys.stdin.readline
sys.setrecursionlimit(10**7)
from collections import Counter, deque
from collections import defaultdict
from itertools import combinations, permutations, accumulate, groupby, product
from bisect import bisect_left,bisect_right
from heapq import heapify, heappop, heappush
from math import floor, ceil,pi,factorial
from operator import itemgetter
def I(): return int(input())
def MI(): return map(int, input().split())
def LI(): return list(map(int, input().split()))
def LI2(): return [int(input()) for i in range(n)]
def MXI(): return [[LI()]for i in range(n)]
def SI(): return input().rstrip()
def printns(x): print('\n'.join(x))
def printni(x): print('\n'.join(list(map(str,x))))
inf = 10**17
mod = 10**9 + 7

n=I()
u=[]
def prime_factorize(n):
    a = []
    while n % 2 == 0:
        u.append(2)
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            u.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        u.append(n)
    #return a
    return
for i in range(1,n+1):
    prime_factorize(i)
#print(u)
c=Counter(u)
ans=1
for j in c.keys():
    ans=ans*(c[j]+1)%mod
print(ans)
```

### cluster 36: 0% of solutions | same approach? [ ]

`a:join b:eval c:for c:nested_loop c:while`

```python
# s424815864
N = int(input())
K = eval("*".join(map(str, list(range(1, N+1)))))
ans = 1
for i in range (2, N + 1):
    num = 0
    while K % i == 0:
        num += 1
        K //= i
    ans *= (num + 1)
print(ans % (10**9 + 7))
```

### cluster 37: 0% of solutions | same approach? [ ]

`a:keys a:sort c:dict c:for c:nested_loop c:sort c:while f:collections.defaultdict m:collections`

```python
# s530025877
import collections
def make_divisors(n):
    divisors = []
    for i in range(1, int(n**0.5)+1):
        if n % i == 0:
            divisors.append(i)
            if i != n // i:
                divisors.append(n//i)

    divisors.sort()
    return divisors
def factorization(n):
    arr = []
    temp = n
    for i in range(2, int(-(-n**0.5//1))+1):
        if temp%i==0:
            cnt=0
            while temp%i==0:
                cnt+=1
                temp //= i
            arr.append([i, cnt])

    if temp!=1:
        arr.append([temp, 1])

    if arr==[]:
        arr.append([n, 1])

    return arr
def main():
    dd = collections.defaultdict(int)
    n = int(input())
    MOD = 10**9 + 7

    for i in range(1,n+1):
        k=factorization(i)
        for j in k:
            dd[j[0]]+=j[1]
    res = 1
    for j in dd.keys():
        if(j!=1):
            res *= (dd[j]+1)%MOD
            res%=MOD
    print(res)

if __name__ == '__main__':
    main()
```

### cluster 38: 2% of solutions | same approach? [ ]

`a:keys a:values b:dict c:dict c:for c:nested_loop c:while`

```python
# s147768628
N = int(input())

def factorize(N):
    res = {}
    for i in range(2, N):
        if i**2 > N: break
        if N % i != 0: continue
        num = 0
        while N % i == 0:
            N = int(N/i)
            num += 1
        res[i] = num
    if N>1: res[N] = 1
    return res

MOD = 10**9+7
table = [0]*(N+1)
for i in range(2, N+1):
    res = factorize(i)
    for p in res.keys():
        table[p] += res[p]
        table[p] %= MOD

ans = 1
for n in table:
    if n > 0: 
        ans *= (1+n)
        ans %= MOD

print(ans)
```

```python
# s533528976
def factorization(n):
    arr = []
    temp = n
    for i in range(2, int(-(-n**0.5//1))+1):
        if temp%i==0:
            cnt=0
            while temp%i==0:
                cnt+=1
                temp //= i
            arr.append([i, cnt])

    if temp!=1:
        arr.append([temp, 1])

    if arr==[]:
        arr.append([n, 1])

    return arr
if __name__ == '__main__':
    N = int(input())
    map = dict()
    for n in range(N, 1, -1):
        F = factorization(n)
        for f in F:
            p = f[0]
            e = f[1]
            if f[0] in map:
                map[p] += e
            else:
                map[p] = 0
                map[p] += e
    ans = 1    
    for m in map.values():
        ans *= (m + 1)
    print(ans%(pow(10, 9)+7))
```

### cluster 39: 1% of solutions | same approach? [ ]

`a:keys a:values c:dict c:for c:nested_loop c:while f:math.sqrt m:math`

```python
# s957635051
import math

N = int(input())

d = {}

def primeFactor(n):
    for i in range(2, int(math.sqrt(n)) + 1):
        while n % i == 0:
            d[i] += 1
            n = n // i
    if n != 1:
        if n in d.keys():
            d[n] += 1
        else:
            d[n] = 1
    #return d

ans = 1
mod = 10**9 + 7

for i in range(1, N + 1):
    primeFactor(i)

for v in d.values():
    ans *= (v + 1) 
    ans %= mod

print(ans)
```

```python
# s502118463
import math

mod = 10 ** 9 + 7
N = int(input())

def primes(x):
    if x < 2: return []

    primes = [i for i in range(x)]
    primes[1] = 0

    for prime in primes:
        if prime > math.sqrt(x): break
        if prime == 0: continue
        for non_prime in range(2 * prime, x, prime): primes[non_prime] = 0

    return [prime for prime in primes if prime != 0]
    
d = {}
P = primes(N + 1)

for p in P:
    d[p] = 0
    k = p
    while k <= N:
        d[p] += N // k
        k *= p

res = 1
for v in d.values():
    res *= v + 1
    res %= mod
print(res)
```

### cluster 40: 0% of solutions | same approach? [ ]

`a:keys c:dict c:for c:nested_loop c:try c:while`

```python
# s738230597
N = int(input())
mod = 10**9+7
memo = {}

for i in range(2, N+1):
    for j in range(2, i+1):
        while i % j == 0:
            i  = i // j
            try:
                memo[j] += 1
            except:
                memo[j] = 1

ans = 1
for key in memo.keys():
    ans *= memo[key] + 1

print(ans%mod)
```

### cluster 41: 0% of solutions | same approach? [ ]

`a:keys c:dict c:for c:nested_loop c:while f:collections.Counter m:bisect m:collections m:copy m:fractions m:math m:random`

```python
# s978355949
# encoding:utf-8
import copy
import random
import bisect #bisect_left　これで二部探索の大小検索が行える
import fractions #最小公倍数などはこっち
import math
import sys

mod = 10**9+7
sys.setrecursionlimit(mod) # 再帰回数上限はでdefault1000



#素因数分解
from collections import Counter



N = int(input())
table = []

def factorint(N):
    # table = []
    while(N > 1):
        for i in range(2,N+1):
            if N%i == 0:
                while N%i == 0:
                    N = N//i
                    table.append(i)
                break
    return table

for i in range(1,N+1):
    factorint(i)
table_ = Counter(table)

ans = 1
for key in table_.keys():
    ans = ans * (table_[key]+1) % mod

print(ans)
```

### cluster 42: 0% of solutions | same approach? [ ]

`a:keys c:dict c:for c:nested_loop c:while f:collections.Counter m:collections`

```python
# s461781093
from collections import Counter
N = int(input().strip())

def make_prime_list(N):
  prime_list = [2,3]
  for i in range(5, N+1):
    flag = True
    for p in prime_list:
      if i % p == 0:
        flag = False
        break
    if flag:
      prime_list.append(i)
    
  return prime_list

prime_list = make_prime_list(N)
  
def prime_factorization(n, prime_list):
  result = []
  for p in prime_list:
    while True:
      if n % p == 0:
        result.append(p)
        n = n//p
      else:
        break
  return result
  
all_counter = Counter()
for i in range(2,N+1):
  all_counter += Counter(prime_factorization(i, prime_list))

ans = 1
for k in all_counter.keys():
  ans *= all_counter[k]+1
  
print(ans%1000000007)
```

### cluster 43: 0% of solutions | same approach? [ ]

`a:most_common a:update b:pow c:dict c:for c:nested_loop c:while f:collections.Counter f:math.sqrt m:collections m:math`

```python
# s530855288
import math
import collections

def trial_division(n):
    #素因数を格納するリスト
    factor = []
    #2から√n以下の数字で割っていく
    tmp = int(math.sqrt(n)) + 1
    for num in range(2,tmp):
        while n % num == 0:
            n //= num
            factor.append(num)
    #リストが空ならそれは素数
    factor.append(n)
    return factor

n = int(input())
c = collections.Counter([])
for num in range(2, n+1):
  prime_list = trial_division(num)
  c.update(prime_list)
res = 1
for prime, count in c.most_common():
  if(prime > 1):
    res = res * (count + 1)
print(res % (pow(10,9) + 7))
```

### cluster 44: 0% of solutions | same approach? [ ]

`a:pfct b:zip c:class c:comprehension c:for c:lambda c:nested_loop c:slice c:while`

```python
# s452341022
import sys

sys.setrecursionlimit(10 ** 6)
int1 = lambda x: int(x) - 1
p2D = lambda x: print(*x, sep="\n")
def II(): return int(sys.stdin.readline())
def MI(): return map(int, sys.stdin.readline().split())
def LI(): return list(map(int, sys.stdin.readline().split()))
def LLI(rows_number): return [LI() for _ in range(rows_number)]
def SI(): return sys.stdin.readline()[:-1]

class Sieve:
    def __init__(self, n):
        self.plist = [2]  # n以下の素数のリスト
        min_prime_factor = [2, 0] * (n // 2 + 5)
        for x in range(3, n + 1, 2):
            if min_prime_factor[x] == 0:
                min_prime_factor[x] = x
                self.plist.append(x)
                if x ** 2 > n: continue
                for y in range(x ** 2, n + 5, 2 * x):
                    if min_prime_factor[y] == 0:
                        min_prime_factor[y] = x
        self.min_prime_factor = min_prime_factor

    def isprime(self, x):
        return self.min_prime_factor[x] == x

    # これが素因数分解(prime factorization)
    def pfct(self, x):
        pp, ee = [], []
        while x > 1:
            mpf = self.min_prime_factor[x]
            if pp and mpf == pp[-1]:
                ee[-1] += 1
            else:
                pp.append(mpf)
                ee.append(1)
            x //= mpf
        return [(p, e) for p, e in zip(pp, ee)]

def main():
    md=10**9+7
    sv=Sieve(1005)
    cnt_e=[0]*1005
    for a in range(2,II()+1):
        pe=sv.pfct(a)
        for p,e in pe:cnt_e[p]+=e
    ans=1
    for e in cnt_e:ans=ans*(e+1)%md
    print(ans)

main()
```

### cluster 45: 1% of solutions | same approach? [ ]

`a:pop a:values c:dict c:for c:lambda c:nested_loop c:while f:collections.defaultdict f:functools.reduce m:collections m:functools`

```python
# s319824395
import collections
import functools
DIVISOR = 10 ** 9 + 7
n = int(input())

if n == 1:
    print(1)
else:
    prime_factor = collections.defaultdict(int)
    for i in range(1, n + 1):
        tmp = i
        for j in range(2, int(n ** 0.5) + 1):
            while tmp % j == 0:
                prime_factor[j] += 1
                tmp //= j

        if tmp > 1:
            prime_factor[tmp] += 1

    # print(prime_factor)
    prime_factor_num = [prime_factor[key] + 1 for key in prime_factor]

    print((functools.reduce(lambda x, y: (x % DIVISOR) * y, prime_factor_num)) % DIVISOR)
```

```python
# s135414087
from collections import defaultdict
from functools import reduce

P = 10**9 + 7

N = int(input())

rem = list(range(2, N+1))
dic = defaultdict(int)

while len(rem) > 0:
  n = rem[-1]
  for d in range(2, int(n**0.5) + 1):
    if n % d == 0:
      dic[d] += 1
      rem[-1] //= d
      break
  else:
    dic[n] += 1
    rem.pop()

print(reduce(lambda x, y: x*(y+1)%P, dic.values(), 1))
```

### cluster 46: 0% of solutions | same approach? [ ]

`a:pop b:divmod b:enumerate b:sum b:zip c:comprehension c:for c:nested_loop c:slice c:while`

```python
# s787191000
N = int(input())

# get primes less than or equal to N
nums = list(range(2,N+1))
primes = []
while nums:
    p = nums.pop(0)
    nums = [x for x in nums if x % p]
    primes.append(p)

    
# factorize
factors_list = [[0] * len(primes), [0] * len(primes)]
for n in range(2, N+1):
    for i, p in enumerate(primes):
        div, mod = divmod(n, p)
        if mod == 0:
            fct = factors_list[div][:]
            fct[i] += 1
            factors_list.append(fct)
            break
            
# count divisors
factors_of_factorial = [sum(x) for x in zip(*factors_list)]
result = 1
for prod in factors_of_factorial:
    result *= prod+1
    result %= 1000000007
print(result)
```

### cluster 47: 0% of solutions | same approach? [ ]

`a:pop c:for c:nested_loop c:while f:collections.deque m:collections`

```python
# s864410529
from collections import deque

p=10**9+7
def primelist(n):
    l=deque([2])
    stack=deque()
    t=1
    for x in range(3,n+1,2):
        flag=0
        for y in tuple(l):
            if x%y==0:
                flag=1
                break
        if flag==0:
            l.append(x)
    return l

def main():
    n=int(input())
    l=primelist(n)
    ans=1
    while l:
        q=l.pop()
        s=0
        c=1
        while n//(q**c):
            s+=n//(q**c)
            c+=1
        ans=ans*(s+1) % p
    print(ans)

main()
```

### cluster 48: 0% of solutions | same approach? [ ]

`a:sort c:for c:nested_loop c:sort c:while`

```python
# s102400706
n = int(input())

mod = 10**9+7

sosu = [1] * 1001

for j in range(2,n+1):
    tmp = j
    i = 2
    while tmp > 1:
        if tmp % i == 0:
            sosu[i] += 1
            tmp = tmp // i
        else:
            i += 1
        
#print(sosu)
sosu.sort(reverse=True)

ans = 1

for i in range(len(sosu)):
    if sosu[i] > 1:
        ans = ans*sosu[i] % mod
        
print(ans)
```

### cluster 49: 0% of solutions | same approach? [ ]

`a:update a:values c:comprehension c:dict c:for c:nested_loop c:ternary c:while f:collections.Counter f:math.sqrt m:collections m:math`

```python
# s695694342
# -*- coding: utf-8 -*-

import sys
from collections import Counter

def input(): return sys.stdin.readline().strip()
def list2d(a, b, c): return [[c] * b for i in range(a)]
def list3d(a, b, c, d): return [[[d] * c for j in range(b)] for i in range(a)]
def list4d(a, b, c, d, e): return [[[[e] * d for j in range(c)] for j in range(b)] for i in range(a)]
def ceil(x, y=1): return int(-(-x // y))
def INT(): return int(input())
def MAP(): return map(int, input().split())
def LIST(N=None): return list(MAP()) if N is None else [INT() for i in range(N)]
def Yes(): print('Yes')
def No(): print('No')
def YES(): print('YES')
def NO(): print('NO')
sys.setrecursionlimit(10 ** 9)
INF = 10 ** 18
MOD = 10 ** 9 + 7

def factorize(num: int) -> dict:
    """ 素因数分解 """
    from math import sqrt
    from collections import Counter

    d = Counter()
    # 終点はルート切り捨て+1
    for i in range(2, int(sqrt(num))+1):
        # 素因数分解：小さい方から割れるだけ割って素数をカウント
        while num % i == 0:
            num //= i
            d[i] += 1
        # 1まで分解したら終了
        if num == 1:
            break
    # 最後に残ったnumは素数(ただし1^1は1^0なので数に入れない)
    if num != 1:
        d[num] += 1
    return d

N = INT()

# 素因数分解で全部素数冪にして集計
C = Counter()
for a in range(2, N+1):
    C.update(factorize(a))

# 素数冪から約数の個数を求める
ans = 1
for v in C.values():
    ans *= v + 1
    ans %= MOD
print(ans)
```

### cluster 50: 0% of solutions | same approach? [ ]

`a:update a:values c:dict c:for c:while f:collections.Counter m:collections`

```python
# s063905497
from collections import Counter


def f(N):
    d = []
    i = 2
    while N > 1:
        if N % i == 0:
            d.append(i)
            N //= i
        else:
            i += 1
    return d

def solve(N):
    c = Counter()
    for k in range(2, N + 1):
        c.update(f(k))
    ans = 1
    P = 10 ** 9 + 7
    for count in c.values():
        ans *= (count + 1)
        ans %= P
    return ans


if __name__ == "__main__":
    N = int(input())
    print(solve(N))
```

### cluster 51: 0% of solutions | same approach? [ ]

`a:values b:any b:dict c:dict c:for c:lambda c:nested_loop c:while`

```python
# s160747310
def main():
    primes = [2]
    for x in range(3, 1000, 2):
        if any(map(lambda p: x % p == 0, primes)):
            continue
        primes.append(x)

    powers = dict()
    for p in primes:
        powers[p] = 0

    n = int(input())
    for i in range(2, n + 1):
        for p in primes:
            if p > i:
                break
            ii = i
            while ii % p == 0:
                ii //= p
                powers[p] += 1

    res = 1
    for power in powers.values():
        res = (res * (power + 1)) % 1000000007
    print(res)


if __name__ == '__main__':
    main()
```

### cluster 52: 0% of solutions | same approach? [ ]

`a:values b:dict c:comprehension c:dict c:for c:nested_loop c:while f:decimal.Decimal f:functools.reduce m:decimal m:functools m:operator`

```python
# s831333661
n = int(input())
#k(2~n)について、2~kの素数までで割り切れる回数をカウント

if n==1:
    print(1)
    import sys
    sys.exit()

def primes(n):
    is_prime = [True] * (n + 1)
    is_prime[0] = False
    is_prime[1] = False
    for i in range(2, int(n**0.5) + 1):
        if not is_prime[i]:
            continue
        for j in range(i * 2, n + 1, i):
            is_prime[j] = False
    return [i for i in range(n + 1) if is_prime[i]]

prime_list = primes(n)
prime_cnt = dict([(k,0) for k in prime_list])
from decimal import Decimal

for k in range(2,n+1):
    k = Decimal(k)
    for j in prime_list:
        j=Decimal(j)
        while k%j==0:
            prime_cnt[j]+=1
            k = k/j
        if k==1:
            break

import functools
import operator


print(functools.reduce(operator.mul, [v+1 for v in prime_cnt.values()])%(10**9+7))
```

### cluster 53: 0% of solutions | same approach? [ ]

`a:values b:divmod c:dict c:for c:lambda c:nested_loop c:while f:functools.reduce f:math.factorial m:functools m:math`

```python
# s142191307
import math
from functools import reduce
n = int(input())

n_frac = math.factorial(n)

_n_frac = n_frac
prime_numbers = {}

for i in range(2, n_frac +1):
    if _n_frac == 1:
        break
    while True:
        div, mod = divmod(_n_frac, i)
        if mod != 0:
            break
        _n_frac = div
        if i in prime_numbers:
            prime_numbers[i] += 1
        else:
            prime_numbers[i] = 1

n_divisor = reduce(lambda x,y:x*(y+1), prime_numbers.values(), 1 )
result = n_divisor % (10**9 +7)

print(result)
```

### cluster 54: 1% of solutions | same approach? [ ]

`a:values b:enumerate b:round b:sum c:comprehension c:dict c:for c:nested_loop c:while f:collections.Counter f:functools.reduce f:math.sqrt m:collections m:functools m:math m:operator`

```python
# s471857926
#!/usr/bin/env python3

import collections
import functools
import math
import operator


P = 1000000007


def sieve_of_eratosthenes(end):
    assert end > 1
    is_prime = [True for _ in range(end)]
    is_prime[0] = False
    is_prime[1] = False
    primes = []
    for i in range(2, end):
        if is_prime[i]:
            primes.append(i)
            for j in range(2 * i, end, i):
                is_prime[j] = False
    return primes


def factorize_fact(n, primes):
    factors = collections.Counter()
    if n < 2:
        return factors
    for p in primes:
        if p * p > n:
            break
        while n % p == 0:
            factors[p] += 1
            n //= p
    if n > 1:
        factors[n] += 1
    return factors


def sum_ctrs(counters):
    return functools.reduce(operator.add, counters, collections.Counter())


def prod_mod(iterable, mod=P):
    def multi_mod(x, y):
        return (x % mod) * (y % mod) % mod
    return functools.reduce(multi_mod, iterable, 1)


def sum_of_divs_of_fact(n, mod=P):
    primes = sieve_of_eratosthenes(math.ceil(math.sqrt(n)) + 1)
    ctr = sum_ctrs(factorize_fact(x, primes) for x in range(1, n + 1))
    ans = prod_mod(v + 1 for v in ctr.values()) % mod
    return ans


def main():
    print(sum_of_divs_of_fact(int(input())))


if __name__ == '__main__':
    main()
```

```python
# s455813334
from functools import reduce
from operator import mul
from collections import Counter


def generate_primes(n):
    """Returns list of primes <= n."""
    from math import sqrt
    isprime = [True] * n
    isprime[0] = False
    for i in range(2, 1+round(sqrt(n))):
        if not isprime[i-1]:
            continue
        for j in range(2, 1 + n // i):
            isprime[i*j-1] = False
    p = [i+1 for i, v in enumerate(isprime) if v]
    return p


def fact_in_primes(n, primes):
    """primes must be sorted."""
    # assert 1 not in primes
    from collections import Counter
    c = Counter()
    for p in primes:
        if n < p:
            break
        while n % p == 0:
            n //= p
            c[p] += 1
    assert n == 1
    return c


N = int(input())
primes = generate_primes(N)
c = sum([fact_in_primes(n, primes) for n in range(2, N + 1)], Counter())
ans = reduce(mul, [n + 1 for n in c.values()], 1) % 1000000007
print(ans)
```

### cluster 55: 0% of solutions | same approach? [ ]

`a:values b:min c:comprehension c:dict c:for c:generator c:maxmin c:nested_loop c:while`

```python
# s844132335
n = int(input())
mod = 10 ** 9 + 7
def prime(n):
    number = [i+2 for i in range(n-1)]
    while len(number) > 0:
        yield min(number)
        number = [x for x in number if x % min(number) != 0]

prime_number = []
for i in prime(n):
    prime_number.append(i)
prime_factor = {}
for i in prime_number:
    prime_factor[i] = 0

for i in range(1, n + 1):
    for j in prime_number:
        if i == 1:
            break
        else:
            while i % j == 0:
                i //= j
                prime_factor[j] += 1
num = 1
for i in prime_factor.values():
    num *= i + 1
    num %= mod
print(num)
```

### cluster 56: 0% of solutions | same approach? [ ]

`a:values c:comprehension c:dict c:for c:nested_loop c:slice c:while f:collections.defaultdict m:bisect m:collections m:heapq m:math m:random`

```python
# s598645244
#!usr/bin/env python3
from collections import defaultdict
from heapq import heappush, heappop
import sys
import math
import bisect
import random
def LI(): return list(map(int, sys.stdin.readline().split()))
def I(): return int(sys.stdin.readline())
def LS():return list(map(list, sys.stdin.readline().split()))
def S(): return list(sys.stdin.readline())[:-1]
def IR(n):
    l = [None for i in range(n)]
    for i in range(n):l[i] = I()
    return l
def LIR(n):
    l = [None for i in range(n)]
    for i in range(n):l[i] = LI()
    return l
def SR(n):
    l = [None for i in range(n)]
    for i in range(n):l[i] = S()
    return l
def LSR(n):
    l = [None for i in range(n)]
    for i in range(n):l[i] = SR()
    return l
mod = 1000000007

#A

#B

#C
def factor(n):
    i = 2
    m = n
    while m >= i:
        while m%i == 0:
            m //= i
            d[i] += 1
            d[i] %= mod
            if m < i:break
        i += 1
n = I()
d = defaultdict(int)
for i in range(2,n+1):
    factor(i)
ans = 1
for i in d.values():
    ans *= i+1
    ans %= mod
print(ans)
#D

#E

#F

#G

#H

#I

#J

#K

#L

#M

#N

#O

#P

#Q

#R

#S

#T
```

### cluster 57: 0% of solutions | same approach? [ ]

`a:values c:dict c:for c:global c:while f:math.sqrt m:math`

```python
# s816045741
dissembly = {}
def factoring(N):
	from math import sqrt
	global dissembly
	search_maxval = sqrt(N) + 1
	i = 2
	while True:
		if N == 1 or i == search_maxval:
			break

		if N % i == 0:
			if i in dissembly:
				dissembly[i] += 1
			else:
				dissembly[i] = 1

			N /= i

		else:
			i += 1


n = int(input())
ans = 1
for i in range(2,n+1):
	factoring(i)


for val in dissembly.values():
	ans *= (val+1)
	ans %= ((10 ** 9) + 7)

print(ans)
```

### cluster 58: 0% of solutions | same approach? [ ]

`a:values c:dict c:for c:nested_loop c:while f:collections.Counter m:bisect m:collections m:heapq m:itertools`

```python
# s593774253
#

import itertools
from collections import Counter
from collections import defaultdict
from collections import deque
import bisect
from heapq import heappush, heappop

# 素因数分解
def primes(n):
    ps = []
    i = 2
    while i * i <= n:
        while n % i == 0:
            ps.append(i)
            n //= i
        i += 1
    if n > 1:
        ps.append(n)
    return ps


def main():
    n = int(input())
    pl = []
    for i in range(1,n+1):
        pl += primes(i)

    counter = Counter(pl)
    # print(counter)
    ans = 1
    for v in counter.values():
        ans *= (v + 1)
        ans %= 1000000007
    print(ans)


if __name__ == '__main__':
    main()
```

### cluster 59: 0% of solutions | same approach? [ ]

`a:values c:dict c:for c:while`

```python
# s995866898
Data = {}

def prime_factorize(n):
    a = []
    while n % 2 == 0:
        a.append(2)
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            a.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        a.append(n)
    return a

def addData(pflist):
    for p in pflist:
        if p in Data:
            Data[p]+=1
        else:
            Data[p]=1

MOD = 10**9+7
N = int(input())
for n in range(1,N+1):
    x = prime_factorize(n)
    addData(x)

ans = 1
for v in Data.values():
    ans *= (v+1)
    ans %= MOD
print(ans)
```

### cluster 60: 0% of solutions | same approach? [ ]

`b:TypeError b:ValueError b:isinstance c:comprehension c:dict c:for c:nested_loop c:while f:math.sqrt m:math`

```python
# s053897955
import math

n = int(input())
mod = 10**9+7

def eratosthenes(n):
    if not isinstance(n, int):
        raise TypeError('n is int type.')
    if n < 2:
        raise ValueError('n is more than 2')
    prime = []
    limit = math.sqrt(n)
    data = [i + 1 for i in range(1, n)]
    while True:
        p = data[0]
        if limit <= p:
            return prime + data
        prime.append(p)
        data = [e for e in data if e % p != 0]

if n==1:
    print(1)
    exit()

era = eratosthenes(n)

dict = {}
for i in range(n):
    num = i+1
    while num!=1:
        for j in era:
            while num%j==0:
                num/=j
                if j in dict:
                    dict[j]+=1
                else:
                    dict[j]=1

ans = 1
for i in dict:
    ans = ans*(dict[i]+1)%mod

print(ans)
```

### cluster 61: 0% of solutions | same approach? [ ]

`b:TypeError b:isinstance c:for c:nested_loop c:while`

```python
# s908584890
import sys
def input(): return sys.stdin.readline().strip()
mod = 10**9+7


def get_sieve_of_eratosthenes(n):
    """
    エラトステネスの篩。√N以下の数に対して2から順にその数の倍数を消していく。
    計算量は「調和級数」になるのがミソ。具体的には
        N/2 + N/3 + N/5 + ... + N/(√N) = N * (1/2 + 1/3 + 1/5 + ... + 1/√N)
                                       = N * loglog(√N) (素数の逆数和の発散スピードがこれ)
                                       = N(loglogN - log2)
    """
    if not isinstance(n, int):
        raise TypeError('n is int type.')
    if n < 2:
        return [0] * (n + 1)
    prime = [1] * (n + 1)
    prime[0] = prime[1] = 0
    for i in range(2, int(n**0.5) + 1):
        if not prime[i]: continue
        for j in range(i * 2, n + 1, i):
            prime[j] = 0
    return prime


def main():
    n = int(input())
    primes = get_sieve_of_eratosthenes(n)
    ans = 1
    for p in range(2, n + 1):
        if primes[p] == 0: continue
        cur = p
        num = 0
        while cur <= n:
            num += n // cur
            cur *= p
        ans *= (num + 1)
        ans %= mod
    print(ans)


if __name__ == "__main__":
    main()
```

### cluster 62: 0% of solutions | same approach? [ ]

`b:filter c:for c:lambda c:nested_loop c:while`

```python
# s527518694
n = int(input())

histogram = [0] * (n + 1)
for i in range(2,n+1):
    x = i
    p = 2
    while x > 1:
        while x % p == 0:
            histogram[p] += 1
            x //= p
        p += 1
answer = 1
for a in filter(lambda x:x>0,histogram):
    answer = (answer * (a+1)) % (1e9+7)
print(int(answer))
```

### cluster 63: 0% of solutions | same approach? [ ]

`b:next c:for c:generator c:nested_loop c:while`

```python
# s162467256
#!/usr/bin/env python3
import sys
sys.setrecursionlimit(300000)

MOD = 1000000007  # type: int

def solve(N: int):
    elms = [0] * (N + 1)
    for i in range(2, N + 1):
        tmp = i
        j = 2
        while j <= i:
            while tmp % j == 0:
                elms[j] += 1
                tmp //= j
            j += 1
    ret = 1
    for e in elms:
        if e > 0:
            ret *= e + 1
            ret %= MOD
    print(ret)
    return


def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    solve(N)

if __name__ == '__main__':
    main()
```

### cluster 64: 0% of solutions | same approach? [ ]

`b:pow c:dict c:for c:recursion f:math.floor m:math`

```python
# s578023054
# 素因数分解 ソート済みリスト (素因数,指数)
import math
N = int(input())
dict_count = {}
for i in range(1,N+1):
    dict_count[i] = 0

def factoring(n):
    sup = math.floor(pow(n,1/2))
    n_new = n
    for i in range(2,sup + 1):
        if n % i == 0:
            n_new = n // i
            dict_count[i] += 1
            break
    if n == n_new:
        dict_count[n_new] += 1
        return
    return factoring(n_new)

for i in range(2,N+1):
    factoring(i)

ans = 1
for i in range(1,N+1):
    ans *= dict_count[i] + 1
    ans %= 10**9 + 7
print(ans)
```

### cluster 65: 0% of solutions | same approach? [ ]

`b:sorted c:comprehension c:for c:nested_loop c:sort c:while f:itertools.groupby f:math.factorial m:bisect m:collections m:itertools m:math`

```python
# s810468168
import math
from math import gcd,pi,sqrt
INF = float("inf")
MOD = 10**9 + 7

import sys
sys.setrecursionlimit(10**6)
import itertools
import bisect
from collections import Counter,deque
def i_input(): return int(input())
def i_map(): return map(int, input().split())
def i_list(): return list(i_map())
def i_row(N): return [i_input() for _ in range(N)]
def i_row_list(N): return [i_list() for _ in range(N)]
def s_input(): return input()
def s_map(): return input().split()
def s_list(): return list(s_map())
def s_row(N): return [s_input for _ in range(N)]
def s_row_str(N): return [s_list() for _ in range(N)]
def s_row_list(N): return [list(s_input()) for _ in range(N)]


def main():
    N = i_input()
    N = math.factorial(N)

    def prime_decomposition(n):
        i = 2
        table = []
        while i * i <= n: # sqrt(n)で計算が済む
            while n % i == 0:
                n //= i
                table.append(i)
            i += 1
        if n > 1:
            table.append(n)
        return table

    N = sorted(prime_decomposition(N))
    ans = 1
    for i,k in itertools.groupby(N):
        ans *= len(list(k)) + 1
    print(ans%MOD)



if __name__=="__main__":
    main()
```

### cluster 66: 0% of solutions | same approach? [ ]

`b:sum c:comprehension c:while`

```python
# s197059478
N = int(input())
A = [a for a in range(2, N+1)]
T = 1
while len(A)>0:
  X = A[0]
  T *= sum(N//(X**i) for i in range(1, 11))+1
  A = [a for a in A if a%A[0]]
print(T%(10**9+7))
```

### cluster 67: 1% of solutions | same approach? [ ]

`c:comprehension c:dict c:for c:nested_loop c:while f:collections.defaultdict f:math.factorial f:math.sqrt m:collections m:math`

```python
# s022890327
import math
from collections import defaultdict
# 0以上整数x「未満」の素数をリストに格納して返す
n = int(input())
def comb(n, r):
    return math.factorial(n) // (math.factorial(n - r) * math.factorial(r))
def primes(x):
    if x < 2: return []

    primes = [i for i in range(x)]
    primes[1] = 0  # 1は素数ではない

    # エラトステネスのふるい
    for prime in primes:
        if prime > math.sqrt(x): break
        if prime == 0: continue
        for non_prime in range(2 * prime, x, prime): primes[non_prime] = 0

    return [prime for prime in primes if prime != 0]
pr = primes(n + 1)
q = math.factorial(n)
di = {}
di = defaultdict(int)
for i in pr:
    while q % i == 0:
        q = q // i
        di[i] += 1

ans = 1
mod = 10 ** 9 + 7
for i in di:
    ans *= di[i] + 1
    ans %= mod
print(ans)
```

```python
# s038233545
from sys import stdin
from math import sqrt
from collections import defaultdict

MOD = 1000000007
def is_prime(x):
    if x == 2:
        return True

    if x < 2 or x % 2 == 0:
        return False

    i = 3
    while i <= sqrt(x):
        if x % i == 0:
            return False
        i = i + 2
    
    return True


N = int(stdin.readline().rstrip())
primes = []
for i in range(2, N+1):
    if is_prime(i):
        primes.append(i)

dic = defaultdict()
for i in primes:
    dic[i] = 0

for i in range(2, N+1):
    for j in primes:
        while i % j == 0:
            i /= j
            dic[j] += 1

ans = 1
for i in primes:
    ans *= (1+dic[i])

print(ans % MOD)
```

### cluster 68: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:lambda c:nested_loop c:while f:functools.reduce m:functools`

```python
# s849598612
import functools
def primes(n):

    prime_list = list(range(n+1))
    prime_list[1] = 0
    for i in range(2, int(n)+1):
        if prime_list[i] != 0:
            for j in range(2*i, n+1, i):
                prime_list[j] = 0

    return [i for i in prime_list if i != 0]

def solve(n):

    prime_list = primes(n)
    powers = []
    for p in prime_list:
        tmp = 0
        a = p
        while a <= n:
            tmp += n // a
            a *= p
        powers.append(tmp)

    ans = functools.reduce(
        lambda acc, x: (acc*(x+1)) % (10**9+7), powers, 1)

    return ans

if __name__ == "__main__":
    n = int(input())
    print(solve(n))
```

### cluster 69: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:nested_loop`

```python
# s136267731
def shave(n):
    n_root = int(n**0.5)
    candidate = [i for i in range(3,n+1,2)]
    for i in range(3,n_root+2,2):
        candidate = [ j for j in candidate if j == i or j % i != 0]   
    candidate = [2] + candidate
    return candidate

mod = 10**9+7
n = int(input())
factor_list = shave(n)
lf = len(factor_list)
num_list = [ 0 for i in range(lf) ]

ans = 1

if n > 1:
	k = 0
	for i in factor_list:
		a = i
		
		for j in range(10):
			if a > n:
				break
			else:
				num_list[k] += (n // a)
				a *= i
		k += 1

	for i in num_list:
		ans = ( ans * (i+1) ) % mod

print(ans)
```

### cluster 70: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:nested_loop f:math.log m:math`

```python
# s429402415
import math
 
N = int(input())
mod = 10**9+7
 
def get_primes(n):
    ps = [0, 0] + [i for i in range(2, n+1)]
    for i in range(2, n+1):
        if ps[i] == 0:
            continue
        for j in range(i * i, n+1, i):
            ps[j] = 0
    return [p for p in ps if p]
 
 
prime = get_primes(N)
 
ans = 1
for p in prime:
    tmp = 0
    for i in range(1, int(math.log(N, p))+1):
        tmp += N // (p**i)
 
    ans = (ans * (tmp + 1)) % mod
 
print(ans)
```

### cluster 71: 0% of solutions | same approach? [ ]

`c:dict c:for c:nested_loop c:set c:ternary c:while`

```python
# s861019289
primes = {
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71,
    73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151,
    157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229, 233,
    239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293, 307, 311, 313, 317,
    331, 337, 347, 349, 353, 359, 367, 373, 379, 383, 389, 397, 401, 409, 419,
    421, 431, 433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491, 499, 503,
    509, 521, 523, 541, 547, 557, 563, 569, 571, 577, 587, 593, 599, 601, 607,
    613, 617, 619, 631, 641, 643, 647, 653, 659, 661, 673, 677, 683, 691, 701,
    709, 719, 727, 733, 739, 743, 751, 757, 761, 769, 773, 787, 797, 809, 811,
    821, 823, 827, 829, 839, 853, 857, 859, 863, 877, 881, 883, 887, 907, 911,
    919, 929, 937, 941, 947, 953, 967, 971, 977, 983, 991, 997}


def split_primes(x: int) -> int:
    """
    x <= 1000 (10^3)
    """
    if x in primes:
        return {x: 1}

    exp_dict = {}
    while x != 1:
        for prime in primes:
            if prime not in exp_dict:
                exp_dict[prime] = 0
            if x % prime == 0:
                exp_dict[prime] = exp_dict[prime] + 1
                x = int(x / prime)
                break
    return exp_dict


def main():
    N = int(input())
    mod_target = 10 ** 9 + 7

    exp_dict = {}
    for i in range(2, N + 1):
        n_exp = split_primes(i)
        for new_exp in n_exp:
            exp_dict[new_exp] = n_exp[new_exp] + (
                exp_dict[new_exp] if (new_exp in exp_dict) else 0
            )
    count = 1
    for key in exp_dict:
        count = (count * (exp_dict[key] + 1)) % mod_target
    print(count)


if __name__ == '__main__':
    main()
```

### cluster 72: 1% of solutions | same approach? [ ]

`c:for c:lambda c:nested_loop c:while m:bisect m:collections m:itertools m:math`

```python
# s244286637
#!/usr/bin/env python3
import sys, math, itertools, collections, bisect
input = lambda: sys.stdin.buffer.readline().rstrip().decode('utf-8')
inf = float('inf')
ans = 0 ;count = 0 ;pro = 1
mod=10**9+7

def prime_factor(n):
    ass = []
    for i in range(2,int(n**0.5)+1):
        count=0
        while n % i==0:
            count+=1
            n = n//i
        if count!=0:
            ass.append((i,count))
    if n != 1:
        ass.append((n,1))
    return ass

data=[1]*10**4
n=int(input())
for i in range(2,n+1):
    for ai ,c in prime_factor(i):
        data[ai]=(data[ai]+c)%mod
for di in data:
    pro*=di
    pro%=mod
print(pro)
```

```python
# s964547435
#coding: utf-8
import math
import heapq
import bisect
import numpy as np
from collections import Counter, deque
import itertools
#from scipy.misc import comb

MOD = 10**9+7
N = int(input())

pf = [0]*(N+1)
for n in range(2,N+1):
    q = n
    i = 2
    while q>1:
        if q%i == 0:
            pf[i] += 1
            q /= i
        else:
            i += 1

ans = 1
for f in pf:
    ans = (ans*(f+1))%MOD

print(ans)
```

### cluster 73: 0% of solutions | same approach? [ ]

`c:for c:nested_loop c:while f:fractions.math.sqrt m:fractions`

```python
# s275597986
from fractions import math
n=int(input())
#first generate all primes uptil N
def chk_prime(n):
    sq=int(math.sqrt(n))
    for i in range(2,sq+1):
        if n%i==0:
            return False
    return True
primes=[]
for i in range(2,n+1):
    if chk_prime(i):
        primes.append(i)
#print(primes)
ans=1
mod=10**9+7
for i in primes:
    cnt=0
    for j in range(i,n+1,i):
        num=j
        while num%i==0:
            num//=i
            cnt+=1
    ans=(ans*(cnt+1))%mod
print(ans)
```

### cluster 74: 0% of solutions | same approach? [ ]

`c:for c:nested_loop c:while f:math.ceil m:math`

```python
# s843877857
#!/usr/bin/env python3
import math
n = int(input())
# n 以下の素数を全部列挙
def eratosthenes(n):
    prime = [2]
    for i in range(2,n+1):
        for j in range(2,math.ceil(i**1/2)+1):
            if i % j == 0: break
            if j == math.ceil(i**1/2): 
                prime.append(i)
    return prime
prime = eratosthenes(n)
#print(prime)
# その素数に対して、n を割っていく
ans = 1
for i in prime:
    div = i
    cnt_div = 0
    while div <= n:
        cnt_div += n // div
        div *= i

    #print(i,cnt_div)
    ans = ans * (1+cnt_div) % (10**9+7)
print(ans%(10**9+7))
```

### cluster 75: 0% of solutions | same approach? [ ]

`c:for c:nested_loop c:while f:math.floor m:math`

```python
# s032222004
# -*- coding: utf-8 -*-
# problem C2

## N! = 1 * 2 * ... * N
## N! = 2~e2 + 3~e3 + 5~e5 + ... + prime~eprime
## e2 = ord2(1) + ord2(2) + ... + ord2(N)
## ans = (e2 + 1)(e3 + 1)(e5 + 1)...
## e2 = [N/2] + [N/4] + [N/8] + [N/16] +...

from math import floor as gs
N = int(input())

## creating prime numbers until N
def fun_prime(k):
    counter = 0
    primes = [2, 3]

    for n in range(5, k+1, 2):
        isprime = True
        for i in range(1, len(primes)):
            if primes[i] ** 2 > n:
                break
            if n % primes[i] == 0:
                isprime = False
                break
        if isprime == True:
            primes.append(n)
    return(primes)
primes_N = fun_prime(N)

ans = 1
if N == 1:
    print(int(ans))
else:
    for prime in primes_N:
        e = 0
        power = prime
        while power <= N:
            e += gs(N/power)
            power = power * prime
        ans = ans * (e + 1)
    ans = ans % (10 ** 9 + 7)
    print(int(ans))
```

### cluster 76: 0% of solutions | same approach? [ ]

`c:for c:nested_loop c:while f:math.sqrt m:array m:bisect m:collections m:fractions m:heapq m:itertools m:math m:random m:re m:string m:time`

```python
# s780264972
import math,string,itertools,fractions,heapq,collections,re,array,bisect,sys,random,time

sys.setrecursionlimit(10**7)
inf=10**20
mod=10**9+7

def LI(): return list(map(int,input().split()))
def I(): return int(input())
def LS(): return input().split()
def S(): return input()

# Factoring by trial split
def getPrimeList(n):
  l=[]
  t=int(math.sqrt(n))+1
  
  for a in range(2,t):
    while n%a==0:
      n//=a
      l.append(a)
  
  if n!=1:
    l.append(n)
  
  return l

def main():
  n=I()

  l=[0]*1001

  for i in range(2,n+1):
    y=getPrimeList(i)
    for x in y:
      l[x]+=1

  sm=1
  for x in l:
    if x!=0:
      sm*=x+1

  return sm%mod

print(main())
```

### cluster 77: 0% of solutions | same approach? [ ]

`c:for c:recursion`

```python
# s473088031
s=0
primes=[2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229, 233, 239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293, 307, 311, 313, 317, 331, 337, 347, 349, 353, 359, 367, 373, 379, 383, 389, 397, 401, 409, 419, 421, 431, 433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491, 499, 503, 509, 521, 523, 541, 547, 557, 563, 569, 571, 577, 587, 593, 599, 601, 607, 613, 617, 619, 631, 641, 643, 647, 653, 659, 661, 673, 677, 683, 691, 701, 709, 719, 727, 733, 739, 743, 751, 757, 761, 769, 773, 787, 797, 809, 811, 821, 823, 827, 829, 839, 853, 857, 859, 863, 877, 881, 883, 887, 907, 911, 919, 929, 937, 941, 947, 953, 967, 971, 977, 983, 991, 997]

def warimakuri(N,a,s):
  if N==0:
    return s
  else:
    N=N//a
    s+=N
    return warimakuri(N,a,s)
N=int(input())
mod=1000000007
ans=1
for i in primes:
  if i<=N:
    s=0
    ans=ans*(warimakuri(N,i,s)+1)
    ans=ans%mod
print(ans)
```

### cluster 78: 0% of solutions | same approach? [ ]

`c:for c:while f:itertools.groupby f:math.factorial m:itertools m:math`

```python
# s504405508
from sys import stdin
import math
from itertools import groupby

n = int(stdin.readline().rstrip())
total = math.factorial(n)

def prime_factorize(n):
    a = []
    while n % 2 == 0:
        a.append(2)
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            a.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        a.append(n)
    return a

li = prime_factorize(total)
lin = []
for key, value in groupby(li):
    lin.append(len(list(value)))

point = 1

for i in lin:
    point *= i+1
    point %= 10**9+7

print(point)
```

## p02926 (137 solutions, 63 clusters)

### cluster 0: 7% of solutions | same approach? [ ]

`b:max c:comprehension c:for c:maxmin c:nested_loop f:math.cos f:math.sin m:math`

```python
# s775335575
import math

n = int(input())
ans = 0
l = [tuple(map(int, input().split())) for _ in range(n)]
for i in range(1001):
  th = 2*i*math.pi/1000
  thx = math.cos(th)
  thy = math.sin(th)
  cx,cy = 0,0
  for dx,dy in l:
    if thx*dx+thy*dy > 0:
      cx += dx
      cy += dy
  ans = max(ans,cx**2+cy**2)
print(ans**.5)
```

```python
# s991132327
import math

n = int(input())
xy = [list(map(int,input().split())) for _ in range(n)]

#x,yどちらも0のエンジンは捨てる
xy2 = []
for x,y in xy:
    if(x==y==0):
        continue
    xy2.append((x,y))

#使えるエンジンが0個だったら0を出力して終了
n = len(xy2)
if(n==0):
    print(0)
    exit()

degs = [0]
for x,y in xy2:
    deg = math.atan2(y,x)
    deg1 = (deg + math.pi*0.5)%(2*math.pi)
    deg2 = (deg + math.pi*1.5)%(2*math.pi)
    degs.append(deg1)
    degs.append(deg2)

degs.append(2*math.pi)
degs.sort()

ans = 0
for i in range( len(degs)-1 ):
    deg = (degs[i+1]+degs[i])/2
    sum_x = 0
    sum_y = 0
    for x,y in xy2:
        tmp = x*math.cos(deg) + y*math.sin(deg)
        if (tmp > 0):
            sum_x += x
            sum_y += y
        ans = max(ans, (sum_x**2 + sum_y**2)**0.5)

print(ans)
```

### cluster 1: 25% of solutions | same approach? [ ]

`a:sort b:max c:for c:maxmin c:nested_loop c:sort f:math.atan2 f:math.sqrt m:math`

```python
# s360689535
from math import atan2, pi

n = int(input())
e = []

for _ in range(n):
    x, y = map(int, input().split())
    r = atan2(y, x)
    if r < 0:
        r += pi * 2
    e.append([r, x, y])

e.sort()

ans = 0
for i in range(n):
    e.append([e[i][0] + pi * 2, e[i][1], e[i][2]])
    ans = max(ans, (e[i][1] ** 2 + e[i][2] ** 2) ** 0.5)

if n == 1:
    print(ans)
    exit()

for L in range(n):
    x = e[L][1]
    y = e[L][2]
    for R in range(L+1, L+n):
        x += e[R][1]
        y += e[R][2]
        ans = max(ans, (x ** 2 + y ** 2) ** 0.5)

print(ans)
```

```python
# s454781706
import math

n = int(input())
P = []
#very small でWAなので、rで割ってかけ直すのをやめてみる
#atanを使ってみる
#0またいだときがおかしいか
for i in range(n):
    x, y = map(int, input().split( ))
    rad = math.atan2(x, y)
    P.append([rad, x, y])

P.sort()
P = P + P 


x0 = 0
y0 = 0

mx = 0

for i in range(n):
    vx = 0
    vy = 0
    for j in range(n):
        vx += P[i+j][1]
        vy += P[i+j][2]
        v = vx**2 + vy**2
        mx = max(v,mx)
print(math.sqrt(mx))
```

### cluster 2: 4% of solutions | same approach? [ ]

`c:comprehension c:for c:nested_loop f:math.cos f:math.sin f:math.sqrt m:math`

```python
# s079541218
import math
N = int(input())
n = 72

x = [None] * N
y = [None] * N
for i in range(N):
    x[i], y[i] = map(int, input().split())

ans = 0
for i in range(n):
    theta = (2 * math.pi / n) * i
    c = math.cos(theta)
    s = math.sin(theta)
    tmp_x = 0
    tmp_y = 0
    for j in range(N):
        if x[j] * c + y[j] * s > 0:
            tmp_x += x[j]
            tmp_y += y[j]
    if tmp_x**2 + tmp_y**2 > ans**2:
        ans = math.sqrt(tmp_x**2 + tmp_y**2)

print(ans)
```

```python
# s726078797
1# F問題
import math

N = int(input())
P = []
for _ in range(N):
    P.append([int(n) for n in input().split()])

R2 = 0

for i in range(360):
    theta = 2 * math.pi * i / 360
    a, b = math.cos(theta), math.sin(theta)
    X, Y = 0, 0
    for x, y in P: 
        if a*x+b*y > 0: # 内積が正 ( = なす角度が鋭角 = そのベクトルを加えると距離が増加)
            X += x
            Y += y
    r2 = X**2+Y**2
    if r2 > R2:
        R2 = r2

print(math.sqrt(R2))
```

### cluster 3: 2% of solutions | same approach? [ ]

`a:sort b:max c:for c:maxmin c:nested_loop c:sort`

```python
# s168751839
n = int(input())
xy1 = []
xy2 = []
for i in range(n):
    x, y = map(int, input().split())
    if x == 0 and y == 0:
        continue
    cos = x / (x ** 2 + y ** 2) ** 0.5
    sin = y / (x ** 2 + y ** 2) ** 0.5
    if sin >= 0:
        xy1.append([x, y, cos])
    else:
        xy2.append([x, y, cos])
xy1.sort(key = lambda x: x[2], reverse = True)
xy2.sort(key = lambda x: x[2])
xy = xy1 + xy2
xy = xy + xy
max_vector = 0
for i in range(len(xy) // 2):
    for j in range(i, i + len(xy) // 2):
        x, y = 0, 0
        for k in range(i, j + 1):
            x += xy[k][0]
            y += xy[k][1]
        max_vector = max(max_vector, (x ** 2 + y ** 2) ** 0.5)
print(max_vector)
```

```python
# s242254515
#解説解法
n = int(input())
xp = []
xm = []
yp = []
ym = []
for _ in range(n):
  x,y = map(int,input().split())
  if x == 0:
    if y == 0:
      n -= 1
    elif y > 0:
      yp.append([0,x,y])
    else:
      ym.append([0,x,y])
  elif x > 0:
    xp.append([y/x,x,y])
  else:
    xm.append([y/x,x,y])
xp.sort()
xm.sort()
xy = xp + yp + xm + ym
can = []
for i in range(-n,0):
  for j in range(i+1,i+n+1):
    X = 0
    Y = 0
    for k in range(i,j):
      x,y = xy[k][1],xy[k][2]
      X += x
      Y += y
    can.append(X**2+Y**2)
if n == 0:
  print(0)
else:
  print(max(can)**.5)
```

### cluster 4: 4% of solutions | same approach? [ ]

`a:sort c:comprehension c:for c:lambda c:nested_loop c:sort f:math.atan2 f:math.sqrt m:math`

```python
# s733081793
from math import atan2, hypot

def solve():
    N = int(input())
    engines = [tuple(map(int, input().split())) for _ in range(N)]

    engines.sort(key=lambda x: atan2(x[1], x[0]))

    ans = 0
    for L in range(N):
        for R in range(L, L+N):
            x, y = 0, 0
            for i in range(L, R+1):
                i %= N
                dx, dy = engines[i]
                x, y = x+dx, y+dy
            dist = hypot(x, y)
            if dist > ans:
                ans = dist

    print(ans)


solve()
```

```python
# s985443525
N = int(input())
xy = [list(map(int, input().split())) for _ in range(N)]

import math

xy.sort(key = lambda x: math.atan2(x[1], x[0]))
atanxy = [math.atan2(yi, xi) for xi, yi in xy]
    
# print("#", xy)
# print("#", atanxy)

ans2 = 0
# for src in range(N):
#     x_tmp, y_tmp = xy[src]
#     for j in range(1, N):
#         dst = (src + j) % N
#         if atanxy[src] < atanxy[dst]:
#             if atanxy[dst] <= atanxy[src] + math.pi:
#                 x_tmp += xy[dst][0]
#                 y_tmp += xy[dst][1]
#             else:
#                 break
#         else:
#             if atanxy[dst] < atanxy[src] -  math.pi:
#                 x_tmp += xy[dst][0]
#                 y_tmp += xy[dst][1]
#             else:
#                 break
#     #
#     if ans2 < (x_tmp ** 2 + y_tmp ** 2):
#         ans2 = (x_tmp ** 2 + y_tmp ** 2)
for src in range(N):
    x_tmp, y_tmp = xy[src]
    if ans2 < (x_tmp ** 2 + y_tmp ** 2):
        ans2 = (x_tmp ** 2 + y_tmp ** 2)
    for j in range(1, N):
        dst = (src + j) % N
        x_tmp += xy[dst][0]
        y_tmp += xy[dst][1]
        #
        if ans2 < (x_tmp ** 2 + y_tmp ** 2):
            ans2 = (x_tmp ** 2 + y_tmp ** 2)

print(math.sqrt(ans2))
```

### cluster 5: 3% of solutions | same approach? [ ]

`b:abs b:max b:min b:sorted c:comprehension c:for c:lambda c:maxmin c:nested_loop c:sort f:cmath.phase m:cmath`

```python
# s639608679
import cmath
import math

N = int(input())
pc = []
for i in range(N):
  x, y = map(int, input().split())
  c = x + y*1j
  p = cmath.phase(c)
  pc.append([p, c])
pc = sorted(pc, key=lambda x: x[0])

ps = [pc[i][0] for i in range(N)]
cs = [pc[i][1] for i in range(N)]

def L(i, j, N):
  if i<j:
    return list(range(i, j))
  else:
    return list(range(0, j)) + list(range(i+1, N))

s = 0
m = 0

for start in range(N):
  for end in range(N):
    s = 0
    #print(start,end,N,L(start,end,N))
    for k in L(start,end,N):
      s += cs[k]
    m = max(m, abs(s))
s = 0
for k in range(N):
  s += cs[k]
  m = max(m, abs(s))
print(m)
```

```python
# s782431901
N=int(input())
from cmath import phase
XY=sorted([list(map(int,input().split())) for i in range(N)],key=lambda x: phase(x[0]+x[1]*1j))
XY+=XY
ans=0
for l in range(N):
    a=[0,0]
    for r in range(l,min(2*N,l+N)):
        a[0]+=XY[r][0]
        a[1]+=XY[r][1]
        ans=max(ans,abs(a[0]+a[1]*1j))
print(ans)
```

### cluster 6: 1% of solutions | same approach? [ ]

`a:abs a:cos a:cross a:format a:sin a:sort b:max c:class c:comprehension c:for c:lambda c:maxmin c:nested_loop c:slice c:slice_step c:sort c:while`

```python
# s120227668
import sys
input = sys.stdin.readline

class Vec:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __str__(self):
        return '({}, {})'.format(self.x, self.y)

    def __add__(self, other):
        return Vec(self.x+other.x, self.y+other.y)

    def __sub__(self, other):
        return Vec(self.x-other.x, self.y-other.y)

    def __mul__(self, k):
        return Vec(self.x*k, self.y*k)

    def __truediv__(self, k):
        return Vec(self.x/k, self.y/k)

    def abs(self):
        return (self.x**2 + self.y**2)**.5

    def dot(self, other):
        return self.x*other.x + self.y*other.y

    def cross(self, other):
        return self.x*other.y - self.y*other.x

    def rot(self, ang):
        c = math.cos(ang)
        s = math.sin(ang)
        return Vec(c*self.x-s*self.y, s*self.x+c*self.y)

def convex_hull(points, eps=1e-12):
    n = len(points)
    points.sort(key=lambda p: (p.x, p.y))
    k = 0  # # of vertices in the convex hull
    ch = [None] * (2*n)
    # bottom
    for i in range(n):
        while k > 1 and (ch[k-1]-ch[k-2]).cross(points[i]-ch[k-1]) < eps:
            k -= 1
        ch[k] = points[i]
        k += 1
    t = k
    # top
    for i in range(0, n-1)[::-1]:
        while k > t and (ch[k-1]-ch[k-2]).cross(points[i]-ch[k-1]) < eps:
            k -= 1
        ch[k] = points[i]
        k += 1
    return ch[:k-1]

N = int(input())
xy = [Vec(*tuple(map(int, input().split()))) for _ in range(N)]
points = [Vec(0, 0)]
for v in xy:
    npoints = points[:]
    for u in points:
        npoints.append(u + v)
    points = convex_hull(npoints)
ans = max(v.abs() for v in points)
print(ans)
```

### cluster 7: 1% of solutions | same approach? [ ]

`a:add a:remove b:enumerate b:max b:set b:sorted c:comprehension c:for c:lambda c:maxmin c:nested_loop c:set c:sort f:math.atan2 f:math.sqrt m:collections m:heapq m:math`

```python
# s155736956
from collections import defaultdict, deque, Counter
import sys
import heapq
import math

# input = sys.stdin.readline

sys.setrecursionlimit(1000000000)

MIN = -10 ** 9
MOD = 10 ** 9 + 7


def norm(theta):
    if theta > math.pi:
        return theta - 2 * math.pi
    if theta < -math.pi:
        return theta + 2 * math.pi


def solve(state, xy):
    xx, yy = 0, 0
    for i in state:
        x, y = xy[i]
        xx += x
        yy += y
    return math.sqrt(xx * xx + yy * yy)


def main():
    N = int(input())
    # A, B = [int(a) for a in input().split()]
    # H = [int(a) for a in input().split()]
    xy = [
        [int(a) for a in input().split()]
        for _ in range(N)
    ]

    ttt = []
    ts = []
    for i, (x, y) in enumerate(xy):
        theta = math.atan2(y, x)
        m1 = theta - math.pi / 2
        m2 = theta + math.pi / 2
        b = [(m1, m2)]
        if m1 < -math.pi:
            b = [
                (-math.pi, m2),
                (m1 + 2 * math.pi, math.pi)
            ]
        elif m2 > math.pi:
            b = [
                (-math.pi, m2 - 2 * math.pi),
                (m1, math.pi)
            ]
        ts.append(b)
        # print(b)
        for xx, yy in b:
            ttt.append((xx, i, "enter"))
            ttt.append((yy, i, "leave"))

    result = 0
    state = set()
    for p, i, typ in sorted(ttt, key=lambda a: a[0]):
        # print(p, i, typ)
        if typ == "enter":
            state.add(i)
        else:
            state.remove(i)

        score = solve(state, xy)
        # print(state,score)
        result = max(result, score)
        # print(p, i)
    print(result)


# res = [(0,0),(0,0),(0,0),(0,0)]
# for x,y in xy:
#     if x>0:
#         px,py = res[1]
#         res[1] = (px+x,py+y)
#     else:
#         px, py = res[3]
#         res[3] = (px + x, py + y)
#     if y > 0:
#         px, py = res[0]
#         res[0] = (px + x, py + y)
#     else:
#         px, py = res[2]
#         res[2] = (px + x, py + y)


if __name__ == '__main__':
    main()
```

### cluster 8: 1% of solutions | same approach? [ ]

`a:all a:argsort a:cumsum a:max c:bitwise c:comprehension f:numpy.arange f:numpy.arctan2 f:numpy.array f:numpy.concatenate m:numpy`

```python
# s097872019
def f_f():
    import numpy as np

    n = int(input())
    x, y = np.array([input().split() for _ in range(n)], dtype="int64").T

    a = np.arctan2(x, y)
    i = a.argsort()
    x, y, a = x[i], y[i], a[i]

    x, y = np.concatenate([x, x]), np.concatenate([y, y])
    a = np.concatenate([a, a+2*np.pi])

    xcs, ycs = x.cumsum(), y.cumsum()
    items = np.arange(1, n+1)[None,:]
    l = np.arange(n)[:,None]

    dx = xcs[l+items-1]-xcs[l]+x[l]
    dy = ycs[l+items-1]-ycs[l]+y[l]

    print((dx*dx+dy*dy).max()**0.5)

if __name__ == "__main__":
    f_f()
```

```python
# s746864134
import sys
input = sys.stdin.readline
sys.setrecursionlimit(10 ** 7)

"""
適切な回転に対して、x座標最大化の問題になる。
ということは、適当な半平面に入ってるものを全部足す
"""

import numpy as np

N = int(input())
X,Y = np.array([input().split() for _ in range(N)],dtype=np.int64).T

zero = (X==0)&(Y==0)
if(zero.all()):
    print(0)
    exit()

X = X[~zero]
Y = Y[~zero]
N = len(X)

# ソートして2周
angle = np.arctan2(Y,X)
i = angle.argsort()
X = X[i]; Y = Y[i]; angle = angle[i];
X = np.concatenate([X,X])
Y = np.concatenate([Y,Y])
angle = np.concatenate([angle,angle+2*np.pi])

# 区間和を全部計算してしまえ！

Xcum = X.cumsum()
Ycum = Y.cumsum()

items = np.arange(1,N+1)[None,:]
L = np.arange(N)[:,None]
dx = Xcum[L+items-1] - Xcum[L] + X[L]
dy = Ycum[L+items-1] - Ycum[L] + Y[L]

answer = (dx*dx+dy*dy).max()**.5
print(answer)
```

### cluster 9: 1% of solutions | same approach? [ ]

`a:argsort a:cumsum a:max b:max c:for c:maxmin f:numpy.arctan2 f:numpy.array f:numpy.tile m:numpy`

```python
# s978228250
import numpy as np
N = int(input())
X = []
Y = []
for _ in range(N):
    x, y = map(int, input().split())
    X.append(x)
    Y.append(y)
X = np.array(X)
Y = np.array(Y)
theta = np.arctan2(X, Y)
index = theta.argsort()
X = X[index]
Y = Y[index]
X = np.tile(X, 2)
Y = np.tile(Y, 2)
Xcum = X.cumsum()
Ycum = Y.cumsum()
ans = (Ycum-Ycum[:, None])**2+(Xcum-Xcum[:, None])**2
m = 0
for i in range(N*2):
    m = max(m, ans[i, i:i+N+1].max())
print(m**0.5)
```

### cluster 10: 1% of solutions | same approach? [ ]

`a:argsort a:sum b:max c:comprehension c:for c:maxmin c:nested_loop c:slice f:numpy.arctan2 f:numpy.array f:numpy.linalg.norm m:numpy`

```python
# s109026761
import numpy as np
N = int(input())
XY =  np.array([list(map(int,input().split())) for _ in [0]*N])
th = np.arctan2(XY[:,1],XY[:,0])
XY = XY[th.argsort()]
ans = 0
for i in range(N):
    for j in range(i+1,i+N+1):
        r = np.linalg.norm(XY[i:j].sum(axis=0)+XY[:max(0,j-N)].sum(axis=0))
        ans = max(ans,r)
print(ans)
```

### cluster 11: 1% of solutions | same approach? [ ]

`a:atan2 a:degrees a:sort b:chr b:max b:ord c:comprehension c:for c:global c:maxmin c:nested_loop c:recursion c:slice c:sort m:bisect m:collections m:copy m:heapq m:itertools m:math m:random`

```python
# s558189699
def examA():
    N = I()
    ans = 0
    print(ans)
    return

def examB():
    ans = 0
    print(ans)
    return

def examC():
    ans = 0
    print(ans)
    return

def examD():
    ans = 0
    print(ans)
    return

def examE():
    N = I()
    node = N*(N-1)//2
    V = [[]for _ in range(node)]
    D = [[0]*N for _ in range(N)]
    cur = 0
    for i in range(N):
        for j in range(i+1,N):
            D[i][j] = cur
            D[j][i] = cur
            cur += 1
    #A = [LI() for _ in range(N)]
    for i in range(N):
        a = LI()
        for j in range(N-2):
            fr = D[i][a[j]-1]
            to = D[i][a[j+1]-1]
            #print(fr,to)
            V[fr].append(to)

    visited = [False] * node
    calculated = [False] * node
    dp = [1] * node
    # https://mhiro216.hatenablog.com/entry/2019/09/08/142414
    def dfs(v):
        if visited[v]:
            if not calculated[v]:
                return -1  # 計算が終わっていない頂点を2度訪れるのはループがあるということ
            return dp[v]
        visited[v] = True
        for u in V[v]:  # 全ての辺をなめる
            res = dfs(u)
            if res == -1: return -1  # ループがあれば-1を返す
            elif res+1>dp[v]:
                dp[v] = res + 1
        calculated[v] = True
        return dp[v]

    ans = 0
    for i in range(node):
        res = dfs(i)
        ans = max(ans,res)
        if res == -1:
            print('-1')  # ループがあれば-1を返す（問題文の指示）
            return
    print(ans)
    return

def examF():
    def calc_L(a,b):
        return (a**2 + b**2)**(1/2)
    N = I()
    X = [[]for _ in range(N)]
    for i in range(N):
        x,y = LI()
        d = math.degrees(math.atan2(y,x))
        if d<0:
            d += 360
        X[i] = [d,x,y]
    X.sort()
    #print(X)
    ans = 0
    for i in range(N):
        cur_X = 0; cur_Y = 0
        for d2,x2,y2 in (X[i:] + X[:i]):
            if calc_L(cur_X+x2,cur_Y+y2)<calc_L(cur_X,cur_Y):
                continue
            cur_X += x2
            cur_Y += y2

        now = calc_L(cur_X,cur_Y)
        if now>ans:
            ans = now

    print(ans)
    return

import sys,copy,bisect,itertools,heapq,math,random
from heapq import heappop,heappush,heapify
from collections import Counter,defaultdict,deque
def I(): return int(sys.stdin.readline())
def LI(): return list(map(int,sys.stdin.readline().split()))
def LSI(): return list(map(str,sys.stdin.readline().split()))
def LS(): return sys.stdin.readline().split()
def SI(): return sys.stdin.readline().strip()
global mod,mod2,inf,alphabet,_ep
mod = 10**9 + 7
mod2 = 998244353
inf = 10**18
_ep = 10**(-12)
alphabet = [chr(ord('a') + i) for i in range(26)]

sys.setrecursionlimit(10**6)

if __name__ == '__main__':
    examF()

"""

"""
```

### cluster 12: 1% of solutions | same approach? [ ]

`a:copy a:extend b:max b:sum c:comprehension c:for c:maxmin c:nested_loop f:math.atan2 m:math`

```python
# s730121065
n = int(input())
pi = 3.141592653589793238462643383279
xy = [list(map(int, input().split())) for _ in range(n)]
import math

atan = [math.atan2(x[0], x[1]) for x in xy]
d = []


def hoge(a):
    ret = 0
    if a % (2*pi) < pi:
        ret = (a % pi)
    elif a % (2*pi)  > pi:
        ret = (a % pi)-pi
    else:
        ret = (a)
    #assert pi <= ret <= pi, 'range over'
    return ret  # -pi <= a <= pi


def seikika(A):
    ret = []
    for a in A:
        ret.append(hoge(a))
    return ret


gyoukaku = atan.copy()
gyoukaku.extend(seikika([a + pi for a in atan]))
M=60
for m in range(M):
    gyoukaku.extend(seikika([a + pi*(2*pi/M*m) for a in atan]))


def dist(xy):
    xx = sum([x[0] for x in xy])
    yy = sum([y[1] for y in xy])
    return (xx ** 2 + yy ** 2) ** 0.5


for g in gyoukaku:
    anglist = seikika([hoge(a - g) for a in atan])
    anglist = seikika(anglist)
    finalxy = []
    for i in range(n):
        if -pi / 2 -0.000001 <= anglist[i] <= pi / 2+0.000001:
            finalxy.append(xy[i])
    d.append(dist(finalxy))

print(max(d))
```

### cluster 13: 1% of solutions | same approach? [ ]

`a:extend a:quadrant a:sort a:square b:max b:repr b:sum c:class c:comprehension c:for c:maxmin c:sort f:math.sqrt m:math`

```python
# s656368170
from math import sqrt
n = int(input())
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        return
    def __lt__(self, p2):
        return self.quadrant() < p2.quadrant() or self.quadrant() == p2.quadrant() and self.x * p2.y - self.y * p2.x > 0
    def __repr__(self):
        return repr((self.x, self.y))
    def __add__(self, p2):
        return Point(self.x+p2.x, self.y+p2.y)
    def __sub__(self, p2):
        return Point(self.x-p2.x, self.y-p2.y)
    def quadrant(self):
        if self.x > 0 and self.y >= 0:
            return 1
        elif self.y > 0:
            return 2
        elif self.x < 0:
            return 3
        else:
            return 4
    def square(self):
        return self.x ** 2 + self.y ** 2

xy = [Point(xi, yi) for xi, yi in (map(int, input().split()) for _ in range(n)) if not xi == yi == 0]


cur_point = sum((p for p in xy if p.y > 0 or p.y == 0 and p.x >= 0), Point(0, 0))

inv = list(Point(-p.x, -p.y) for p in xy)
xy.extend(inv)
xy.sort()

mx = cur_point.square()
for p in xy:
    cur_point -= p
    mx = max(mx, cur_point.square())

print(sqrt(mx))
```

### cluster 14: 1% of solutions | same approach? [ ]

`a:format a:sort b:abs b:max c:comprehension c:for c:maxmin c:nested_loop c:sort m:cmath m:math`

```python
# s411839315
import cmath
from math import pi

N=int(input())
p=[]
for i in range(N):
    x,y=map(int,input().split())
    if (x,y)!=(0,0):
        z=complex(x,y)
        arg=cmath.phase(z)
        p.append((arg,z))

EPS=10**-6
N=len(p)
q=[(p[i][0],i) for i in range(N)]
q.sort()
p=[p[q[i][1]] for i in range(N)]
ans=0
for i in range(N):
    z=0
    for j in range(N):
        if EPS>=abs(cmath.phase(p[j][1]/p[i][1])-pi/2)-pi/2 and (abs(cmath.phase(p[j][1]/p[i][1]))-pi)<EPS and not (abs(cmath.phase(p[j][1]/p[i][1])))<EPS:
            z+=p[j][1]
    ans=max(ans,abs(z))

for i in range(N):
    z=0
    for j in range(N):
        if EPS>=abs(cmath.phase(p[j][1]/p[i][1])-pi/2)-pi/2 and (abs(cmath.phase(p[j][1]/p[i][1]))-pi)<EPS:
            z+=p[j][1]
    ans=max(ans,abs(z))

for i in range(N):
    z=0
    for j in range(N):
        if EPS>=abs(cmath.phase(p[j][1]/p[i][1])+pi/2)-pi/2 and (abs(cmath.phase(p[j][1]/p[i][1]))-pi)<EPS and not (abs(cmath.phase(p[j][1]/p[i][1])))<EPS:
            z+=p[j][1]
    ans=max(ans,abs(z))

for i in range(N):
    z=0
    for j in range(N):
        if EPS>=abs(cmath.phase(p[j][1]/p[i][1])+pi/2)-pi/2 and (abs(cmath.phase(p[j][1]/p[i][1]))-pi)<EPS :
            z+=p[j][1]
    ans=max(ans,abs(z))

print(ans)
```

```python
# s605366886
import math
import cmath
import sys
input = sys.stdin.buffer.readline
sys.setrecursionlimit(10 ** 7)

atan = math.atan2
deg = math.degrees
eps = 1e-9

N = int(input())
arg = []
XY = []
for i in range(N):
    x, y = map(int, input().split())
    arg.append((deg(atan(y, x)), x, y))
arg.sort()
arg += [(th + 360, x, y) for th, x, y in arg]

dth = 360 / (5000)
th = 0
ans = 0
for _ in range(5001):
    X = 0
    Y = 0
    for a, x, y in arg:
        if abs(th - a) < 90 + eps:
            X += x
            Y += y
    ans = max(ans, X ** 2 + Y ** 2)
    th += dth

print("{:.40f}".format(ans**0.5))
```

### cluster 15: 1% of solutions | same approach? [ ]

`a:format a:sort b:max c:comprehension c:for c:lambda c:maxmin c:nested_loop c:sort f:numpy.sqrt m:numpy`

```python
# s418962659
import numpy as np

n=int(input())

def div2(x,y):
    if x>0:
        return (1,y/x)
    elif x<0:
        return (-1,y/x)
    else:
        if y>0:
            return (-1,-float("inf"))
        else:
            return (1,-float("inf"))
    

L=[list(map(int,input().split())) for i in range(n)]

L.sort(key=lambda x:div2(x[0],x[1]))

m=0
for i in range(n):
    for j in range(i,n):
        x0=y0=0
        x1=y1=0
        for k in range(n):
            if i<=k<=j:
                x0+=L[k][0]
                y0+=L[k][1]
            else:
                x1+=L[k][0]
                y1+=L[k][1]
        m=max(m,x0**2+y0**2,x1**2+y1**2)

print('{:.12f}'.format(np.sqrt(m)))
```

### cluster 16: 1% of solutions | same approach? [ ]

`a:pop a:sort b:max c:comprehension c:for c:maxmin c:nested_loop c:slice c:sort c:while`

```python
# s824755331
# 凸包 Monotone Chain O(nlogn)
def det(p, q):
    return p[0]*q[1] - p[1]*q[0]
def sub(p, q):
    return (p[0]-q[0], p[1]-q[1])
def get_convex_hull(points):
    n = len(points)
    points.sort()
    size_convex_hull = 0
    ch = []
    for i in range(n):
        while size_convex_hull > 1:
            v_cur = sub(ch[-1], ch[-2])
            v_new = sub(points[i], ch[-2])
            if det(v_cur, v_new) > 0:
                break
            size_convex_hull -= 1
            ch.pop()
        ch.append(points[i])
        size_convex_hull += 1

    t = size_convex_hull
    for i in range(n-2, -1, -1):
        while size_convex_hull > t:
            v_cur = sub(ch[-1], ch[-2])
            v_new = sub(points[i], ch[-2])
            if det(v_cur, v_new) > 0:
                break
            size_convex_hull -= 1
            ch.pop()
        ch.append(points[i])
        size_convex_hull += 1

    return ch[:-1]

N = int(input())
XY = [list(map(int, input().split())) for _ in range(N)]
ps = [(0, 0)]
for x, y in XY:
    ps_new = ps[:]
    for x_, y_ in ps:
        ps_new.append((x+x_, y+y_))
    ps = get_convex_hull(ps_new)
ans = 0
for x, y in ps:
    ans = max(ans, x*x+y*y)
print(ans ** 0.5)
```

```python
# s506904173
from math import *
n = int(input())
engine = [list(map(int, input().split())) for i in range(n)]

args = []
for i in range(n):
    x, y = engine[i]
    if x == 0:
        if y < 0:
            args.append((-pi/2, x, y))
        elif y > 0:
            args.append((pi/2, x, y))

    elif y == 0:
        if x > 0:
            args.append((0, x, y))
        elif x < 0:
            args.append((pi, x, y))

    else:
        args.append((atan2(y, x), x, y))

args.sort()
l = len(args)
args = args[:] + args[:]
ans = 0
for i in range(1, l+1):
    for j in range(l):
        x, y = 0, 0
        for k in range(j, j+i):
            x += args[k][1]
            y += args[k][2]
        ans = max(ans, (x**2+y**2)**(1/2))

print(ans)
```

### cluster 17: 1% of solutions | same approach? [ ]

`a:popleft a:sort c:for c:nested_loop c:sort f:collections.deque f:math.atan2 f:math.sqrt f:operator.itemgetter m:collections m:math m:operator`

```python
# s459861951
import sys
input = sys.stdin.readline
import math
# キュー(FIFO)
from collections import deque
from operator import itemgetter


N = int(input())
XY1 = []
XY2 = []
for _ in range(N):
    x, y = map(int, input().split())
    theta = math.atan2(y, x)
    if y == 0 and x < 0:
        theta -= 2*math.pi
    if theta < 0:
        XY1.append((x, y, theta))
    else:
        XY2.append((x, y, theta))

XY1.sort(key=itemgetter(2))
XY2.sort(key=itemgetter(2))

q1 = deque()
q2 = deque()
for xy1 in XY1:
    q1.append(xy1)
for xy2 in XY2:
    q2.append(xy2)

ans = 0
for _ in range(N+4):
    px, py = 0, 0
    mx, my = 0, 0
    for xy1 in q1:
        px += xy1[0]
        py += xy1[1]
    for xy2 in q2:
        mx += xy2[0]
        my += xy2[1]
    dp = math.sqrt(px**2+py**2)
    if dp > ans:
        ans = dp
    dm = math.sqrt(mx**2+my**2)
    if dm > ans:
        ans = dm
    
    if len(q1) == 0:
        xy2 = q2.popleft()
        q1.append(xy2)
    elif len(q2) == 0:
        xy1 = q1.popleft()
        q2.append(xy1)
    else:
        xy1 = q1[0]
        xy2 = q2[0]
        theta1 = xy1[2]
        theta2 = xy2[2]
        if theta1 + math.pi < theta2:
            q1.popleft()
            q2.append((xy1[0], xy1[1], theta1+2*math.pi))
        else:
            q2.popleft()
            q1.append((xy2[0], xy2[1], theta2))

print(ans)
```

### cluster 18: 1% of solutions | same approach? [ ]

`a:sort b:abs b:complex b:max b:sum c:comprehension c:for c:maxmin c:slice c:sort f:itertools.combinations m:cmath m:itertools`

```python
# s472176138
import cmath
import itertools
n = int(input())
C = sorted([complex(*map(int,input().split())) for _ in range(n)], key=cmath.phase)
score = 0
for i,j in itertools.product(range(n),range(n)):
    if i>j: continue
    score = max((score,abs(sum(C[:i]+C[j:])),abs(sum(C[i:j]))))
print(score)
```

```python
# s405852510
from itertools import combinations
from cmath import phase

N = int(input())
xy = [complex(*map(int, input().split())) for _ in range(N)]
xy.sort(key=phase)
xy += xy
ans = 0
for i, j in combinations(range(N*2+1), 2):
    if j-i<=N:
        ans = max(abs(sum(xy[i:j])), ans)
print(ans)
```

### cluster 19: 1% of solutions | same approach? [ ]

`a:sort b:abs b:enumerate b:max b:sum c:for c:maxmin c:nested_loop c:sort c:while f:math.atan2 m:math`

```python
# s047929796
import sys
from math import atan2, pi

n = int(input())
angles = []
engines = []
pi2 = 2 * pi
for i, line in enumerate(sys.stdin):
    x, y = map(int, line.split())
    angle = atan2(y, x)
    angles.append((angle, i))  # -pi~pi
    angles.append((angle + pi2, i))  # pi~3pi
    engines.append(x + y * 1j)
angles.sort()

r = 0
tmp = 0
total = sum(engines)
ans = 0
for l in range(n):
    angle, i = angles[l]
    limit = angle + pi - 1e-9
    while angles[r][0] < limit:
        tmp += engines[angles[r][1]]
        r += 1
    ans = max(ans, abs(tmp), abs(total - tmp))
    tmp -= engines[i]
print(ans)
```

### cluster 20: 1% of solutions | same approach? [ ]

`a:sort b:abs b:max b:sum c:for c:lambda c:maxmin c:nested_loop c:slice c:sort f:cmath.phase m:cmath`

```python
# s371194460
import cmath

N = int(input())
XY = []
for _ in range(N):
    x, y = map(int, input().split())
    XY.append(x + y * 1j)

XY.sort(key=lambda x: cmath.phase(x))

ans = 0
for i in range(N):
    for j in range(N):
        if i <= j:
            ans = max(ans, abs(sum(XY[i:j + 1])))
        elif i > j:
            ans = max(ans, abs(sum(XY[:j + 1] + XY[i:])))

print(ans)
```

### cluster 21: 1% of solutions | same approach? [ ]

`a:sort b:complex b:max c:for c:maxmin c:nested_loop c:sort f:cmath.phase f:math.hypot m:cmath m:math`

```python
# s609917455
# Engines
import cmath
import math
N = int(input())
Engines = []
ans = 0

sumx, sumy = 0, 0
for _ in range(N):
    x, y = map(int, input().split())
    z = complex(x, y)
    arg_deg = cmath.phase(z)
    sumx += x
    sumy += y
    Engines.append((arg_deg, x, y))
ans = max(ans, math.hypot(sumx, sumy))
Engines.sort()
for i in range(N):
    for j in range(i, N):
        sub_x = 0
        sub_y = 0
        for k in range(i, j+1):
            deg, dx, dy = Engines[k]
            sub_x += dx
            sub_y += dy
        ans = max(ans, math.hypot(sub_x, sub_y))
        ans = max(ans, math.hypot(sumx-sub_x, sumy-sub_y))
print(ans)
```

### cluster 22: 3% of solutions | same approach? [ ]

`a:sort b:enumerate b:max c:comprehension c:for c:maxmin c:nested_loop c:slice c:sort f:math.atan2 f:math.degrees f:math.hypot m:math`

```python
# s914579640
import math
n = int(input())
xy = []
for i in range(n):
    x, y = [int(item) for item in input().split()]
    if x == 0 and y == 0:
        rad = 0.0
    elif x == 0:
        if y > 0:
            rad = math.pi / 2.0
        elif y < 0:
            rad = -math.pi / 2.0
    else:
        rad = math.atan2(y, x)
    deg = math.degrees(rad)
    xy.append((deg, x, y))

xy.sort()
xy2 = xy[:]
for i, (d, x, y) in enumerate(xy):
    xy2.append((d+360.0, x, y))
    if i == 0:
        xy2.append((d+720.0, x, y))
xy2.sort()

ans = 0.0
for i in range(n):
    for j in range(i+1, i+n+1):
        x = 0.0; y = 0.0
        for k in range(i, j):
            x += xy2[k][1]
            y += xy2[k][2]
        d = math.hypot(x, y)
        ans = max(ans, d)

print(ans)
```

```python
# s095782722
# -*- coding: utf-8 -*-

import sys
from math import atan2, degrees, hypot

def input(): return sys.stdin.readline().strip()
def list2d(a, b, c): return [[c] * b for i in range(a)]
def list3d(a, b, c, d): return [[[d] * c for j in range(b)] for i in range(a)]
def ceil(x, y=1): return int(-(-x // y))
def INT(): return int(input())
def MAP(): return map(int, input().split())
def LIST(): return list(map(int, input().split()))
def Yes(): print('Yes')
def No(): print('No')
def YES(): print('YES')
def NO(): print('NO')
sys.setrecursionlimit(10 ** 9)
INF = float('inf')
MOD = 10 ** 9 + 7
EPS = 10 ** -9

N = INT()

degs = []
XY = []
for i in range(N):
    x, y = MAP()
    XY.append((x, y))
    deg = degrees(atan2(y, x))
    if deg < 0:
        # 負の数なら時計回り側にあるので逆向きにする
        deg += 360
    degs.append((deg, i))
# 角度でソート
degs.sort()
# 2周目をつける
degs += [(deg+360, i) for deg, i in degs]

ans = 0
for i in range(N):
    deg, idx = degs[i]
    xsm, ysm = XY[idx]
    ans = max(ans, hypot(xsm, ysm))
    j = i + 1
    # 始点から180度未満の方向に向かうものを全て追加しながら最大を取る
    while degs[j][0] < deg+180:
        _, idx = degs[j]
        x, y = XY[idx]
        xsm += x
        ysm += y
        ans = max(ans, hypot(xsm, ysm))
        j += 1
print(ans)
```

### cluster 23: 1% of solutions | same approach? [ ]

`a:sort b:enumerate b:max c:for c:maxmin c:nested_loop c:sort f:math.atan2 f:math.sqrt m:bisect m:collections m:copy m:heapq m:itertools m:math m:queue m:string m:time`

```python
# s168083954
from collections import defaultdict,deque
import sys,heapq,bisect,math,itertools,string,queue,copy,time
sys.setrecursionlimit(10**8)
INF = float('inf')
mod = 10**9+7
eps = 10**-7
def inp(): return int(sys.stdin.readline())
def inpl(): return list(map(int, sys.stdin.readline().split()))
def inpl_str(): return list(sys.stdin.readline().split())

N = inp()
points = []

for _ in range(N):
    x,y = inpl()
    t = math.atan2(y,x)
    points.append((t,x,y))

points.sort()

ans = 0
for s,[theta,x,y] in enumerate(points):
    tmpx = tmpy = 0
    for t in range(s,s+N):
        _,tx,ty = points[t%N]
        tmpx += tx
        tmpy += ty
        ans = max(ans,tmpx**2 + tmpy**2)

print(math.sqrt(ans))
```

### cluster 24: 1% of solutions | same approach? [ ]

`a:sort b:enumerate c:for c:lambda c:nested_loop c:slice c:sort f:math.sqrt m:math`

```python
# s856290163
import sys
input = sys.stdin.readline
sys.setrecursionlimit(1000000)
def getN():
    return int(input())
def getList():
    return list(map(int, input().split()))
import math

n = getN()

r_vectors = []
l_vectors = []
py = []
ny = []
for i in range(n):
    x, y = getList()
    if x == 0:
        if y > 0:
            py.append((x, y))
        elif y < 0:
            ny.append((x, y))
        else:
            n -= 1

    elif x > 0:
        r_vectors.append((x, y))
    else:
        l_vectors.append((x, y))




l_vectors.sort(key=lambda v:-v[1]/v[0])
r_vectors.sort(key=lambda v:-v[1]/v[0])


r_vectors = r_vectors + ny

l_vectors = l_vectors + py

vectors = (r_vectors + l_vectors) * 2

# print(vectors)
ans = 0

for i, start in enumerate(vectors[:n]):
    tx, ty = 0, 0
    for j in range(n):
        # print(i, j)
        x, y = vectors[i+j]
        tx += x
        ty += y
        tmp = tx ** 2 + ty ** 2
        # print(tmp)
        if ans < tmp:
            ans = tmp


print(math.sqrt(ans))
```

### cluster 25: 1% of solutions | same approach? [ ]

`a:sort b:max b:min c:comprehension c:for c:lambda c:maxmin c:nested_loop c:sort c:walrus f:itertools.accumulate f:itertools.groupby f:math.atan2 f:math.sqrt m:itertools m:math`

```python
# s603193865
import itertools
from math import atan2, sqrt

N = int(input())
A = [t for _ in range(N) if (t := tuple(map(int, input().split()))) != (0, 0)]

A.sort(key=lambda x: atan2(x[1], x[0]))

# 向きが同じエンジンは１つにまとめる
Ax, Ay = [], []
for _, v in itertools.groupby(A, key=lambda x: atan2(x[1], x[0])):
    sx, sy = 0, 0
    for vx, vy in v:
        sx += vx
        sy += vy
    Ax.append(sx)
    Ay.append(sy)

Nu = len(Ax)

Ax = [0] + list(itertools.accumulate(Ax * 2))
Ay = [0] + list(itertools.accumulate(Ay * 2))

ans = 0
for i in range(Nu + 1):
    for j in range(i + 1, min(i + Nu + 1, 2 * Nu + 1)):
        ans = max(ans, (Ax[j] - Ax[i]) ** 2 + (Ay[j] - Ay[i]) ** 2)

print(sqrt(ans))
```

### cluster 26: 2% of solutions | same approach? [ ]

`a:sort b:max b:sum b:zip c:comprehension c:for c:lambda c:maxmin c:nested_loop c:sort f:math.atan2 f:math.hypot m:math`

```python
# s747067364
import sys
readline = sys.stdin.readline
from math import atan2, hypot
from itertools import accumulate
N = int(readline())
XY = [tuple(map(int, readline().split())) for _ in range(N)]
XY.sort(key = lambda x: atan2(*x))
X, Y = list(map(list, zip(*XY)))
X, Y = list(accumulate(X*2)), list(accumulate(Y*2))
ans = 0
for i in range(N):
    for j in range(1, N+1):
        ans = max(ans, hypot(X[i+j]-X[i], Y[i+j]-Y[i]))
print(ans)
```

```python
# s586076304
from math import atan2
n = int(input())
l = [list(map(int, input().split())) for _ in range(n)]
l.sort(key=lambda x: atan2(x[1], x[0]))
ans = 0
for lp in range(n):
    for rg in range(n):
        lf = lp
        x, y = l[lf]
        lf += 1
        if lf == n:
            lf = 0
        while lf != rg:
            x += l[lf][0]
            y += l[lf][1]
            lf += 1
            if lf == n:
                lf = 0
        ans = max(ans, (x ** 2 + y ** 2) ** .5)
print(ans)
```

### cluster 27: 2% of solutions | same approach? [ ]

`a:sort b:max c:comprehension c:for c:lambda c:maxmin c:nested_loop c:slice c:sort c:ternary f:math.atan2 f:math.sqrt m:math`

```python
# s834475428
import sys
import math

input = sys.stdin.readline
N = int(input())
xy = [list(map(int, input().split())) for _ in range(N)]
txy = sorted([(math.atan2(y, x), x, y) for x, y in xy])
txy += txy
i = 0
ans = 0
for i in range(N):
    for j in range(i, 2 * N):
        if j - i > N:
            continue
        xs = sum(map(lambda x: x[1], txy[i:j]))
        ys = sum(map(lambda x: x[2], txy[i:j]))
        ans = max(ans, math.sqrt(xs*xs+ys*ys))
print(ans)
```

```python
# s883803617
import sys
sys.setrecursionlimit(10**7)
def LI(): return [int(x) for x in sys.stdin.readline().split()]
def LI_(): return [int(x) - 1 for x in sys.stdin.readline().split()]
def LF(): return [float(x) for x in sys.stdin.readline().split()]
def LS(): return sys.stdin.readline().split()
def II(): return int(sys.stdin.readline())
def SI(): return sys.stdin.readline().strip()
INF = 10 ** 18
MOD = 10 ** 9 + 7

import math

def main(): 
    N = II()
    engines = []
    for _ in range(N):
        x, y = LI()
        angle = math.atan2(y, x)
        engines.append((x,y,angle))

    # 偏角ソート
    engines.sort(key=lambda x: x[2])

    dist_max = 0
    # 各エンジンを先頭に、そこから pi の範囲にあるエンジンをすべて用いて進行し、距離を算出する。
    cnt = -1
    for x1, y1, angle1 in engines:
        cnt += 1
        if angle1 <= 0:
            search_criteria = lambda x: True if angle1 <= x < angle1+math.pi else False
        else:
            search_criteria = lambda x: True if (angle1 <= x) or (x < angle1-math.pi) else False
        # search_criteria = lambda x, y: True if x1*x + y1*y > 0 else False

        x_sum = 0
        y_sum = 0
        for x, y, angle in engines[cnt:] + engines[:cnt]:
            if search_criteria(angle):
            # if search_criteria(x, y):
                x_sum += x
                y_sum += y
            dist_max = max(dist_max, math.sqrt(x_sum**2 + y_sum**2))
    
    print(dist_max)

main()
```

### cluster 28: 1% of solutions | same approach? [ ]

`a:sort b:max c:comprehension c:for c:lambda c:maxmin c:nested_loop c:sort c:ternary f:itertools.accumulate m:itertools`

```python
# s191537970
import itertools
N = int(input())
XY = [[int(_) for _ in input().split()] for _ in range(N)]
xy1 = []
xy2 = []
xy3 = []
xy4 = []
for x, y in XY:
    if x >= 0:
        if y >= 0:
            xy1 += [[x, y]]
        else:
            xy4 += [[x, y]]
    else:
        if y >= 0:
            xy2 += [[x, y]]
        else:
            xy3 += [[x, y]]
xy1.sort(key=lambda xy: float('inf') if xy[0] == 0 else xy[1] / xy[0])
xy2.sort(key=lambda xy: xy[1] / xy[0])
xy3.sort(key=lambda xy: xy[1] / xy[0])
xy4.sort(key=lambda xy: -float('inf') if xy[0] == 0 else xy[1] / xy[0])
XY = xy1 + xy2 + xy3 + xy4
N = len(XY)
XY *= 2
acc = list(
    itertools.accumulate(XY, func=lambda a, b: [a[0] + b[0], a[1] + b[1]]))
ans = 0
for i in range(N):
    for j in range(i + 1, i + N + 1):
        x = acc[j][0] - acc[i][0]
        y = acc[j][1] - acc[i][1]
        ans = max(ans, x**2 + y**2)
print(ans**0.5)
```

### cluster 29: 2% of solutions | same approach? [ ]

`a:sort b:max c:comprehension c:for c:lambda c:maxmin c:nested_loop c:sort c:ternary f:math.atan2 m:bisect m:collections m:heapq m:itertools m:math m:string`

```python
# s557440368
from heapq import heappush, heappop
from collections import deque,defaultdict,Counter
import itertools
from itertools import permutations
import sys
import bisect
import string
import math
sys.setrecursionlimit(10**6)
def SI():
    return input().split()
def MI():
    return map(int,input().split())
def I():
    return int(input())
def LI():
    return [int(i) for i in input().split()]
YN=['Yes','No']
mo=10**9+7

n=I()
e=[]
for i in range(n):
    x,y=MI()
    if (x,y)==(0,0):
        continue
    else:
        t=math.atan2(y,x)# if x!=0 else (y/abs(y))*math.pi/2
        e.append((x,y,t))
e.sort(key=lambda x:x[2])
n=len(e)

e+=e
a=[(0,0)]
ans=0
for x,y,t in e:
    a+=[(a[-1][0]+x,a[-1][1]+y)]
#print(e,a)
for l in range(n*2):
    for r in range(l,n*2):
        if r-l>n:
            continue
        else:
            x,y=a[r]
            w,z=a[l]
            ans=max((x-w)**2+(y-z)**2,ans)
print(ans**0.5 if n>0 else 0)
```

```python
# s975187482
from collections import defaultdict, deque, Counter
from heapq import heappush, heappop, heapify
import math
import bisect
import random
from itertools import permutations, accumulate, combinations, product
import sys
import string
from bisect import bisect_left, bisect_right
from math import factorial, ceil, floor, atan2
from operator import mul
from functools import reduce
sys.setrecursionlimit(10 ** 9)



INF = 10 ** 20
def LI(): return list(map(int, sys.stdin.buffer.readline().split()))
def I(): return int(sys.stdin.buffer.readline())
def LS(): return sys.stdin.buffer.readline().rstrip().decode('utf-8').split()
def S(): return sys.stdin.buffer.readline().rstrip().decode('utf-8')
def IR(n): return [I() for i in range(n)]
def LIR(n): return [LI() for i in range(n)]
def SR(n): return [S() for i in range(n)]
def LSR(n): return [LS() for i in range(n)]
def SRL(n): return [list(S()) for i in range(n)]
def MSRL(n): return [[int(j) for j in list(S())] for i in range(n)]
mod = 10 ** 9 + 7


n = I()
xy = []
for x, y in LIR(n):
    xy += [(atan2(y, x), x, y)]


xy.sort()
xy += xy

cs = [(0, 0)]
for _, x, y in xy:
    cs += [(cs[-1][0] + x, cs[-1][1] + y)]


ans = 0
for i in range(n):
    for j in range(i + 1, i + n + 1):
        x1, x2 = cs[i][0], cs[j][0]
        y1, y2 = cs[i][1], cs[j][1]
        ans = max(ans, (x2 - x1) ** 2 + (y2 - y1) ** 2)


print(ans ** 0.5)
```

### cluster 30: 1% of solutions | same approach? [ ]

`a:sort b:max c:comprehension c:for c:lambda c:maxmin c:nested_loop c:sort f:numpy.arccos f:numpy.inner f:numpy.linalg.norm f:numpy.rad2deg m:numpy`

```python
# s826876150
n=int(input())
xy=[tuple(map(int,input().split())) for _ in range(n)]
import numpy as np
e=(1,0)
xyz=[]
k=0
for x,y in xy:
  if x==0 and y==0:continue
  k+=1
  l=np.linalg.norm((x,y))
  z=np.inner((x/l,y/l),e)
  theta = np.rad2deg(np.arccos(z))
  if y<0:
    theta=360-theta
  xyz.append((x,y,theta))
xyz.sort(key=lambda x:x[2])


tx,ty=0,0
c=[(0,0)]
for x,y,z in xyz:
  tx+=x
  ty+=y
  c.append((tx,ty))
for x,y,z in xyz:
  tx+=x
  ty+=y
  c.append((tx,ty))

ans=0
for i in range(k):
  for j in range(k):
    x=c[i+j+1][0]-c[i][0]
    y=c[i+j+1][1]-c[i][1]
    ans=max(ans,(x**2+y**2)**0.5)
print(ans)
```

### cluster 31: 1% of solutions | same approach? [ ]

`a:sort b:max c:comprehension c:for c:lambda c:maxmin c:nested_loop c:sort m:math`

```python
# s389628859
from math import *

N = int(input())
xy = [tuple(map(int, input().split())) for _ in range(N)]
xy.sort(key=lambda t: atan2(t[1], t[0]))
ans = 0

for i in range(N):
    nx, ny = 0, 0
    
    for j in range(i, i+N):
        nx += xy[j%N][0]
        ny += xy[j%N][1]
        ans = max(ans, (nx**2+ny**2)**0.5)

print(ans)
```

```python
# s920017477
n=int(input())
l=[list(map(int,input().split())) for _ in [0]*n]
l1=[]
l2=[]
l3=[]
l4=[]
for i in range(n):
    if l[i][0]==0:
        if l[i][1]>0:
            l1.append(l[i])
        else:
            l3.append(l[i])
    elif l[i][0]<0:
        l2.append(l[i])
    else:
        l4.append(l[i])
L=l1+sorted(l2,key=lambda x:x[1]/x[0])+l3+sorted(l4,key=lambda x:x[1]/x[0])
L=[[0,0]]+L*2
#print(L)
for i in range(1,n*2+1):
    L[i]=[L[i-1][0]+L[i][0],L[i-1][1]+L[i][1]]
ans=0
#print(L)
for i in range(n+1):
    for j in range(i,i+n+1):
        ans=max(ans,(L[j][0]-L[i][0])**2+(L[j][1]-L[i][1])**2)
print(ans**.5)
```

### cluster 32: 1% of solutions | same approach? [ ]

`a:sort b:max c:comprehension c:for c:maxmin c:nested_loop c:sort c:while f:math.atan f:math.sqrt m:math`

```python
# s917772808
import math


def calc_angle(X, Y):
    assert X != 0 or Y != 0
    TREND_INF = 10**6 + 1
    if X == 0:
        angle = math.atan(TREND_INF)
        if Y < 0:
            angle += math.pi
    else:
        angle = math.atan(Y / X)
        if X < 0:
            angle += math.pi
    return angle  # 0 ~ 2*pi


def main():
    N = int(input())
    engines = list()
    for _ in range(N):
        X, Y = list(map(int, input().split(' ')))
        if X == Y == 0:
            continue
        angle = calc_angle(X, Y)
        engines.append((angle, X, Y))
    N = len(engines)
    if N == 0:
        print(0)
        return
    engines.sort()  # 角度でソート
    # エンジンi～jを使った時の原点からの距離
    dist = [[0 for _ in range(N)] for _ in range(N)]
    for i in range(N):
        for j in range(N):
            k = i
            sx = engines[k][1]
            sy = engines[k][2]
            while k != j:
                k = (k + 1) % N
                sx += engines[k][1]
                sy += engines[k][2]
            dist[i][j] = math.sqrt(sx**2 + sy**2)
    ans = 0
    for i in range(N):
        for j in range(N):
            ans = max(ans, dist[i][j])
    print(ans)


if __name__ == '__main__':
    main()
```

### cluster 33: 1% of solutions | same approach? [ ]

`a:sort b:max c:comprehension c:for c:maxmin c:nested_loop c:sort f:copy.deepcopy f:math.atan2 f:math.degrees m:copy m:math`

```python
# s267482244
N = int(input())
xy = [list(map(int, input().split())) for _ in range(N)]

D = []
import math

for i in range(N):
  x, y = xy[i]
  t = math.atan2(y, x)
  t = math.degrees(t)
  if t < 0:
    t += 360
  D.append([t, x, y])

import copy
D.sort()
D = D + copy.deepcopy(D)
for i in range(N, N + N):
  D[i][0] += 360

ans = 0
for i in range(N):
  x, y = 0, 0
  d = D[i][0]
  for j in range(i, i + N):
    t = D[j][0]
    if t - d > 180:
      break
    x += D[j][1]
    y += D[j][2]
    l = (x ** 2 + y ** 2) ** (1 / 2)
    ans = max(ans, l)

print(ans)
```

### cluster 34: 1% of solutions | same approach? [ ]

`a:sort b:max c:comprehension c:for c:maxmin c:nested_loop c:sort f:math.atan2 f:math.sqrt f:time.time m:bisect m:collections m:decimal m:functools m:heapq m:itertools m:math m:operator m:random m:time`

```python
# s403757607
# -*- coding: utf-8 -*-
import bisect
import heapq
import math
import random
import sys
from collections import Counter, defaultdict, deque
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal
from functools import lru_cache, reduce
from itertools import combinations, combinations_with_replacement, product, permutations
from operator import add, mul, sub

sys.setrecursionlimit(100000)
input = sys.stdin.readline


def read_int():
    return int(input())


def read_int_n():
    return list(map(int, input().split()))


def read_float():
    return float(input())


def read_float_n():
    return list(map(float, input().split()))


def read_str():
    return input().strip()


def read_str_n():
    return list(map(str, input().split()))


def error_print(*args):
    print(*args, file=sys.stderr)


def mt(f):
    import time

    def wrap(*args, **kwargs):
        s = time.time()
        ret = f(*args, **kwargs)
        e = time.time()

        error_print(e - s, 'sec')
        return ret

    return wrap


@mt
def slv(N, XY):
    
    SXY = [(math.atan2(y, x), x, y) for x, y in XY]
    SXY.sort()

    ans = 0
    for i in range(N):
        cx = 0
        cy = 0
        for j in range(N):
            _, x, y = SXY[i-j]
            cx += x
            cy += y
            ans = max(ans, cx**2 + cy**2)
    return math.sqrt(ans)


def main():
    N = read_int()
    XY = [read_int_n() for _ in range(N)]
    print("%.100f" % slv(N, XY))


if __name__ == '__main__':
    main()
```

### cluster 35: 1% of solutions | same approach? [ ]

`a:sort b:max c:for c:lambda c:maxmin c:nested_loop c:sort f:bisect.bisect_left f:math.atan2 f:math.hypot m:bisect m:math`

```python
# s444250128
def main():
    import sys
    from math import atan2, hypot, pi
    from bisect import bisect_left
    input = sys.stdin.readline

    eps = 10**-8
    N = int(input())
    P = []
    rad = []
    for _ in range(N):
        x, y = map(int, input().split())
        P.append((atan2(y, x), x, y))
        rad.append(atan2(y, x))
    P.sort(key=lambda p: p[0])
    rad.sort()
    for i in range(N):
        r, x, y = P[i]
        P.append((r+pi*2, x, y))
        rad.append(r+pi*2)

    ans = 0
    for i in range(N):
        rad_op = rad[i] + pi
        j = bisect_left(rad, rad_op)
        xsum = ysum = 0
        for k in range(i, j):
            x, y = P[k][1], P[k][2]
            xsum += x
            ysum += y
        ans = max(ans, hypot(xsum, ysum))
        xsum -= P[i][1]
        ysum -= P[i][2]
        ans = max(ans, hypot(xsum, ysum))
    for i in range(N, N*2):
        rad_op = rad[i] - pi
        j = bisect_left(rad, rad_op)
        xsum = ysum = 0
        for k in range(j, i+1):
            x, y = P[k][1], P[k][2]
            xsum += x
            ysum += y
        ans = max(ans, hypot(xsum, ysum))
    print(ans)


if __name__ == '__main__':
    main()
```

### cluster 36: 1% of solutions | same approach? [ ]

`a:sort b:max c:for c:lambda c:maxmin c:nested_loop c:sort f:math.atan2 f:math.degrees f:numpy.array f:numpy.cumsum m:math m:numpy`

```python
# s041164429
ii = lambda : int(input())
mi = lambda : map(int,input().split())
li = lambda : list(map(int,input().split()))

n = ii()
import math
a = []
for i in range(n):
    x,y = mi()
    x += 1e-15
    theta = math.degrees(math.atan2(y,x))
    a.append([theta,x,y])
a.sort()
a2 = list(a)
a = a + a2
import numpy as np
x = []
y = []
for i in range(len(a)):
    x.append(a[i][1])
    y.append(a[i][2])
x = np.array(x)
y = np.array(y)
xsum = np.cumsum(x)
ysum = np.cumsum(y)
ans = 0
for i in range(1,n+1):
    for k in range(i,n+i):
        xtmp = xsum[k] - xsum[i-1]
        ytmp = ysum[k] - ysum[i-1]
        tmp = (xtmp**2 + ytmp**2) ** 0.5
        ans = max(ans,tmp)
print(ans)
```

### cluster 37: 1% of solutions | same approach? [ ]

`a:sort b:zip c:comprehension c:for c:nested_loop c:sort c:ternary f:itertools.accumulate f:math.atan2 f:math.sqrt m:itertools m:math`

```python
# s937067674
import math
from itertools import accumulate
N = int(input())
X = []
Y = []
for _ in range(N):
  x, y = map(int, input().split())
  X.append(x)
  Y.append(y)

# x軸との反時計回りになす角の順にソート
arr = []
for x, y in zip(X, Y):
  arr.append((math.atan2(y, x), x, y))
arr.sort()
accX = list(accumulate([a[1] for a in arr]))
accY = list(accumulate([a[2] for a in arr]))

ans = float('-inf')
for f in range(N):
  for t in range(N):
    if f <= t:
      tmpX = accX[t] - (accX[f-1] if f > 0 else 0)
      tmpY = accY[t] - (accY[f-1] if f > 0 else 0)
      tmp = tmpX**2 + tmpY**2
      ans = ans if ans > tmp else tmp
    else:
      tmpX = accX[N-1] - (accX[f-1] if f > 0 else 0) + accX[t]
      tmpY = accY[N-1] - (accY[f-1] if f > 0 else 0) + accY[t]
      tmp = tmpX**2 + tmpY**2
      ans = ans if ans > tmp else tmp
print(math.sqrt(ans))
```

### cluster 38: 1% of solutions | same approach? [ ]

`a:sort c:for c:lambda c:nested_loop c:sort c:while f:math.acos f:math.sqrt m:collections m:math m:queue`

```python
# s270486906
import sys
from collections import defaultdict
from queue import deque
readline = sys.stdin.buffer.readline
sys.setrecursionlimit(10**8)


def geta(fn=lambda s: s.decode()):
    return map(fn, readline().split())


def gete(fn=lambda s: s.decode()):
    return fn(readline().rstrip())


import math


def arg(x, y):
    c = x / math.sqrt(x * x + y * y)
    t = math.acos(c)

    if y < 0:
        t = 2 * math.pi - t

    return t


def dist2(x, y):
    return x * x + y * y


def main():
    N = gete(int)
    E = []
    for _ in range(N):
        x, y = geta(int)
        if x != 0 or y != 0:
            E.append((arg(x, y), x, y))

    E.sort()
    N = len(E)

    ans2 = 0
    for i in range(N):
        j = i
        px, py = (0, 0)
        _, qx, qy = E[i]
        c = 0
        while c < N and dist2(px, py) <= dist2(qx, qy):
            j += 1
            c += 1
            px, py = qx, qy
            _, ex, ey = E[j % N]
            qx, qy = px + ex, py + ey

        tmp = dist2(px, py)

        if ans2 < tmp:
            ans2 = tmp

    print(math.sqrt(ans2))

    ans = 0


if __name__ == "__main__":
    main()
```

### cluster 39: 1% of solutions | same approach? [ ]

`a:sort c:for c:nested_loop c:sort`

```python
# s217138510
N=int(input())
S1=[]
S2=[]
S3=[]
S4=[]
YP=[]
YM=[]

for i in range(N):
    x,y=map(int,input().split())
    if x==0:
        if y>=0:
            YP.append([0,x,y])
        else:
            YM.append([0,x,y])
    else:
        if x>0 and y>=0:
            S1.append([y/x,x,y])
        elif x>0 and y<0:
            S2.append([y/x,x,y])
        elif x<0 and y<0:
            S3.append([y/x,x,y])
        else:
            S4.append([y/x,x,y])
S1.sort(reverse=True)

S2.sort(reverse=True)
S3.sort(reverse=True)
S4.sort(reverse=True)
L=YP+S1+S2+YM+S3+S4
List=L+L
#print(List)

ans=0
for i in range(len(L)):
    X=List[i][1]
    Y=List[i][2]
    cnt=(X*X+Y*Y)
    if ans<cnt:
        ans=cnt
    for j in range(1,len(L)):
            X+=List[i+j][1]
            Y+=List[i+j][2]
            cnt=(X*X+Y*Y)
            if ans<cnt:
                ans=cnt
print(ans**0.5)
```

### cluster 40: 1% of solutions | same approach? [ ]

`a:sum b:enumerate b:max b:sorted c:comprehension c:for c:maxmin c:nested_loop c:slice c:sort f:numpy.angle f:numpy.array f:numpy.hypot m:numpy`

```python
# s015160759
import numpy as np
n = int(input())
xy = np.array([list(map(int, input().split())) for _ in range(n)]).T
ans = 0
L = np.angle(xy[0]+xy[1]*1j)
A = sorted([[j, xy[0][i], xy[1][i]] for i, j in enumerate(L)])
A = [i[1:] for i in A]
A = np.array(A*2)
for i in range(n):
  for j in range(i+1, i+n+1):
    S = A[i:j]
    t = S.sum(axis=0)
    ans = max(ans, np.hypot(*t))
print(ans)
```

### cluster 41: 1% of solutions | same approach? [ ]

`b:abs b:complex b:iter b:max b:sorted b:sum b:zip c:comprehension c:maxmin c:slice c:sort m:cmath`

```python
# s853614768
from cmath import phase

N, *XY = map(int, open(0).read().split())

XY = sorted((complex(x, y) for x, y in zip(*[iter(XY)] * 2)), key=phase)
XY += XY

print(max(abs(sum(XY[i:j])) for i in range(2 * N + 1) for j in range(2 * N + 1) if j - i <= N))
```

### cluster 42: 1% of solutions | same approach? [ ]

`b:abs b:complex b:max b:min c:for c:maxmin c:nested_loop f:cmath.phase m:cmath m:math`

```python
# s587739460
import cmath
import math
n=int(input())
a=[]
b=[]
#偏角ソートの方が楽
for i in range(n):
    x,y=map(int,input().split())
    a.append(complex(x,y))
    b.append(cmath.phase(a[i]))
#a.sort(key=cmath.phase)
ma=0
#math.piに注意
for i in range(n):
    z=a[i]
    c=b[i]-math.pi/2
    d=b[i]+math.pi/2
    l=max([c,-math.pi])
    r=min([d,math.pi])
    #(0,0)の時は偏角が0になってしまうし、除く
    #あとは-piとpiどっちになるか→piになる
    if a[i]!=complex(0,0):
        for j in range(n):
            if j!=i:
                #境界条件の場合分けがむずい
                if l<=b[j]<=r or (c<=-math.pi and c+2*math.pi<=b[j]<=math.pi) or (d>=math.pi and -math.pi<=b[j]<=d-2*math.pi):
                    z+=a[j]
    ma=max([abs(z),ma])
m=0
#math.piに注意
for i in range(n):
    if a[i]!=complex(0,0):
        za,zb=complex(0,0),complex(0,0)
        for j in range(n):
            p=cmath.phase(a[j]/a[i])
            if -math.pi<=p<=0:
                za+=a[j]
            if 0<=p<=math.pi:
                zb+=a[j]
        m=max([m,abs(za),abs(zb)])
        if i!=n-1 and a[i]+a[i+1]!=0:
            zc,zd=complex(0,0),complex(0,0)
            for j in range(n):
                p=cmath.phase(a[j]/((a[i]+a[i+1])/2))
                if -math.pi<=p<=0:
                    zc+=a[j]
                if 0<=p<=math.pi:
                    zd+=a[j]
            m=max([m,abs(zc),abs(zd)])

print(max([m,ma]))
```

### cluster 43: 1% of solutions | same approach? [ ]

`b:abs b:complex b:max b:sorted b:sum c:comprehension c:lambda c:maxmin c:sort c:ternary c:while f:math.atan2 m:math`

```python
# s165834271
import math
N=int(input())
engines = tuple((complex(*map(int, input().split())) for _ in range(N)))
engines = sorted(list((engine, math.atan2(engine.imag, engine.real))for engine in engines if engine != 0), key=lambda x:x[1])
N=len(engines)
if N == 0:
    print(0)
else:
    total = sum(engine[0] for engine in engines)
    head_index = max(i if engines[i][0].imag < 0 else -1 for i in range(N))
    tail_index = 0
    tmp = sum(engines[i][0] for i in range(tail_index,head_index+1))
    maximum = max(abs(tmp), abs(total - tmp))

    while True:
        if head_index < N-1:
            if (engines[head_index+1][0]/engines[tail_index][0]).imag >= 0:
                head_index += 1
            else:
                tail_index += 1
        else:
            if (engines[0][0]/engines[tail_index][0]).imag < 0:
                tail_index += 1
            else:
                break
        tmp = sum(engines[i][0] for i in range(tail_index,head_index+1))
        maximum = max(maximum, abs(tmp), abs(total - tmp))

    print(maximum)
```

### cluster 44: 1% of solutions | same approach? [ ]

`b:enumerate b:max b:sorted c:comprehension c:for c:maxmin c:nested_loop c:slice c:sort f:math.atan2 f:math.sqrt m:math`

```python
# s399561081
import math

n = int(input())
xy = [list(map(int, input().split())) for i in range(n)]
args = sorted([(math.atan2(y,x),x,y) for x,y in xy])
ans = 0
for key,(sarg,sx,sy) in enumerate(args):
  tmpx,tmpy = sx,sy
  dist = tmpx**2 + tmpy**2
  for arg,x,y in args[key+1:]:
    tmpx += x
    tmpy += y
    tmp = tmpx**2 + tmpy**2
    if tmp < dist:
      break
    else:
      dist = tmp
  for arg,x,y in args[:key]:
    tmpx += x
    tmpy += y
    tmp = tmpx**2 + tmpy**2
    if tmp < dist:
      break
    else:
      dist = tmp
  ans = max(ans,dist)
print(math.sqrt(ans))
```

```python
# s869395730
import math

n = int(input())
info = [list(map(int, input().split())) for i in range(n)]

for i in range(n):
    x, y = info[i]
    info[i] = (math.atan2(y, x), x, y)
info = sorted(info)

info = info + info
ans = 0
for i in range(n):
    x, y = 0, 0
    for j in range(i, i + n):
        _, xp, yp = info[j]
        x += xp
        y += yp
        ans = max(ans, (x ** 2 + y ** 2) ** 0.5)

print(ans)
```

### cluster 45: 1% of solutions | same approach? [ ]

`b:enumerate b:max c:comprehension c:for c:lambda c:maxmin c:nested_loop`

```python
# s656313619
import sys
input = lambda : sys.stdin.readline().rstrip()
sys.setrecursionlimit(max(1000, 10**9))
write = lambda x: sys.stdout.write(x+"\n")


n = int(input())
xy = [tuple(map(int, input().split())) for _ in range(n)]
def sub(x,y):
    xx = 0
    yy = 0
    for tx,ty in xy:
        if x*tx+y*ty>0:
            xx += tx
            yy += ty
    return (xx*xx+yy*yy)**0.5
ans = -1
for i,(x,y) in enumerate(xy):
    for x2,y2 in xy:
        ans = max(ans, sub((x+x2)/2,(y+y2)/2))
print(ans)
```

### cluster 46: 1% of solutions | same approach? [ ]

`b:enumerate b:max c:for c:maxmin c:nested_loop f:math.atan2 f:math.degrees m:math`

```python
# s704039785
import math

def f(a,b):
    if a+90 >= b and a-90 <= b:
        return True
    if a+270 <= b and b <= 180:
        return True
    if a-270 >= b and b >= -180:
        return True
    return False

n = int(input())

xy = []
ang = []
for _ in range(n):
    x,y = map(int,input().split())
    xy.append((x,y))
    ang.append(math.degrees(math.atan2(y,x)))




res = 0
p = -180.0
d = 360.0/1000
for _ in range(1000):
    xx = 0.0
    yy = 0.0
    for i,e in enumerate(ang):
        if f(p,e):
            xx += xy[i][0]
            yy += xy[i][1]
    p += d
    tmp = (xx**2+yy**2)**0.5

    res = max(tmp,res)
print(res)
```

### cluster 47: 1% of solutions | same approach? [ ]

`b:iter b:sorted b:zip c:for c:lambda c:sort f:itertools.combinations f:math.atan2 m:itertools m:math`

```python
# s341164306
import sys
from itertools import accumulate, combinations
from math import atan2
read = sys.stdin.read

N, *xy = map(int, read().split())
xy = sorted(zip(*[iter(xy)] * 2), key=lambda x: atan2(x[1], x[0]))
xy = [(0, 0)] + xy

xy *= 2
xy = list(zip(*map(list, map(accumulate, zip(*xy)))))
answer = 0

for i, j in combinations(range(2 * N + 2), 2):
    if j - i <= N:
        x1, y1 = xy[i]
        x2, y2 = xy[j]
        candidate = (x1 - x2) ** 2 + (y1 - y2) ** 2
        if candidate > answer:
            answer = candidate

print(answer ** 0.5)
```

### cluster 48: 1% of solutions | same approach? [ ]

`b:max b:pow c:for c:maxmin f:math.cos f:math.sin m:math`

```python
# s764788810
import sys
import math
input = sys.stdin.readline
N=int(input())
xys = []
for _ in range(N):
    xys.append(list(map(int, input().split())))

def z(mx,my):
    rx, ry = 0,0
    for x, y in xys:
        if x*mx + y*my > 0:
            rx, ry = (rx + x), (ry + y)
    return pow(pow(rx, 2) + pow(ry, 2), 1/2)

M = 1000
r = 0
for i in range(M):
    k = 2*(i/M)*math.pi
    r = max(r, z(math.cos(k), math.sin(k)))
print(r)
```

### cluster 49: 1% of solutions | same approach? [ ]

`b:max b:sorted c:comprehension c:for c:maxmin c:nested_loop c:sort f:functools.cmp_to_key m:functools`

```python
# s510060817
from functools import cmp_to_key

def argsort(arr):
    def cmp(p1, p2):
        x1, y1 = p1
        x2, y2 = p2
        if x1 >= y1 == 0:
            if y2 > 0: return -1
            if y2 < 0: return 1
            if x2 < 0: return -1
            return 0
        if x2 >= y2 == 0:
            if y1 > 0: return 1
            if y1 < 0: return -1
            if x1 < 0: return 1
            return 0
        if y1 == 0: return 1
        if y2 == 0: return -1
        if y1 > 0 and y2 < 0: return 1
        if y2 > 0 and y1 < 0: return -1
        if x1 * y2 > x2 * y1: return -1
        if x1 * y2 < x2 * y1: return 1
        return 0
    return sorted(arr, key=cmp_to_key(cmp))

def dist(x, y):
    return (x**2 + y**2)**0.5

N = int(input())

P = [tuple(map(int, input().split())) for _ in range(N)]
P = argsort(P)

C = [(0, 0)]
for i in range(N):
    C.append((C[-1][0] + P[i][0], C[-1][1] + P[i][1]))

res = 0

for i in range(N):
    for lt in range(N):
        for rt in range(N):
            if lt <= i <= rt:
                x = C[rt + 1][0] - C[lt][0]
                y = C[rt + 1][1] - C[lt][1]
            elif i <= rt < lt or rt < lt <= i:
                x = C[rt + 1][0] + C[N][0] - C[lt][0]
                y = C[rt + 1][1] + C[N][1] - C[lt][1]
            else:
                continue
            res = max(res, dist(x, y))

print(res)
```

### cluster 50: 1% of solutions | same approach? [ ]

`b:max b:sorted c:for c:maxmin c:nested_loop c:sort c:ternary`

```python
# s473068053
N = int(input())
X = []
for _ in range(N):
    x, y = map(int, input().split())
    s = 1 if x < 0 else 0
    r = y/(x+10**-100)
    X.append((s, r, x, y))

X = sorted(X) * 2
ma = 0
for i in range(N):
    sx, sy = 0, 0
    for j in range(i, i + N):
        sx += X[j][2]
        sy += X[j][3]
        d = sx ** 2 + sy ** 2
        ma = max(ma, d)

print(ma**0.5)
```

### cluster 51: 1% of solutions | same approach? [ ]

`b:max b:sum c:for c:maxmin c:nested_loop c:slice f:math.atan2 f:math.sqrt f:numpy.argsort f:numpy.zeros m:math m:numpy`

```python
# s707777553
import sys
import numpy as np
import math
def input(): return sys.stdin.readline().rstrip()


def main():
    n = int(input())
    engine = np.zeros((n, 3))
    for i in range(n):
        engine[i][0], engine[i][1] = map(int, input().split())
        engine[i][2] = math.atan2(engine[i][1], engine[i][0])
    engines = engine[np.argsort(engine[:, 2])]
    sumen = sum(engines)
    ans = sumen[0]**2+sumen[1]**2
    for i in range(n):
        for j in range(i, n):
            sump=sum(engines[i:j+1])
            ans=max(ans,sump[0]**2+sump[1]**2,(sump[0]-sumen[0])**2+(sump[1]-sumen[1])**2)
    print(math.sqrt(ans))


if __name__ == '__main__':
    main()
```

### cluster 52: 1% of solutions | same approach? [ ]

`b:max b:zip c:comprehension c:for c:maxmin c:nested_loop`

```python
# s127244033
L = 10**10

N = int(input())
x, y = zip(*(map(int, input().split()) for _ in range(N)))

result = 0
for i in range(N):
    for b in [-1, 1]:
        for s, t in [(y[i], -x[i]), (-y[i], x[i])]:
            s, t = L * s - b * t, b * s + L * t
            X = 0
            Y = 0
            for j in range(N):
                if x[j] * s + y[j] * t > 0:
                    X += x[j]
                    Y += y[j]
            result = max(result, (X**2 + Y**2)**0.5)
print(result)
```

### cluster 53: 1% of solutions | same approach? [ ]

`b:max c:comprehension c:for c:maxmin c:nested_loop f:math.cos f:math.sin m:bisect m:collections m:heapq m:math m:operator`

```python
# s112662088
import sys
from heapq import heappop, heappush
from operator import itemgetter
from collections import deque, defaultdict, Counter
from bisect import bisect_left, bisect_right
input = sys.stdin.readline
sys.setrecursionlimit(10 ** 7)
MOD = 10**9 + 7
INF = float('inf')

import math

def sol():
    N = int(input())
    engine = [tuple(map(int, input().split())) for _ in range(N)]

    ans = 0

    for direct in range(0, 1000):
        direct = 2 * math.pi / 999 * direct
        u, v = math.cos(direct), math.sin(direct)

        length = [0, 0]
        for x, y in engine:
            if u * x + v * y >= 0:
                length[0] += x
                length[1] += y

        ans = max(ans, length[0]**2 + length[1]**2)

    print(ans**0.5)

sol()
```

### cluster 54: 2% of solutions | same approach? [ ]

`b:max c:comprehension c:for c:maxmin c:nested_loop f:math.gcd f:math.sqrt m:math`

```python
# s997141091
import math
n = int(input())
a = [list(map(int,input().split())) for _ in range(n)]
ans = 0
for x in range(-20,21):
    for y in range(-20,21):
        sx = 0
        sy = 0
        for v in a:
            if v[0]*x+v[1]*y>0:
                sx+=v[0]
                sy+=v[1]
        ans = max(ans,math.sqrt(sx*sx+sy*sy))
print(ans)
```

```python
# s497984342
import sys
def I(): return int(sys.stdin.readline().rstrip())
def MI(): return map(int,sys.stdin.readline().rstrip().split())

N = I()
xy = [tuple(MI()) for i in range(N)]

from math import gcd,sqrt

ans = 0
for i in range(N):  # xy[i] から反時計・時計回りに π 以内の点たちを考える
    x,y = xy[i]
    X1,Y1 = 0,0
    X2,Y2 = 0,0
    X3,Y3 = 0,0
    X4,Y4 = 0,0
    if x == 0 and y == 0:
        continue
    else:
        for j in range(N):
            a,b = xy[j]
            if a == 0 and b == 0:
                continue
            elif x//gcd(x,y) == a//gcd(a,b) and y//gcd(x,y) == b//gcd(a,b):
                X1 += a
                Y1 += b
                X2 += a
                Y2 += b
            elif (-y)*a + x*b > 0:
                X1 += a
                Y1 += b
                X3 += a
                Y3 += b
            elif y*a + (-x)*b > 0:
                X2 += a
                Y2 += b
                X4 += a
                Y4 += b
        ans = max(ans,X1**2+Y1**2,X2**2+Y2**2,X3**2+Y3**2,X4**2+Y4**2)

print(sqrt(ans))
```

### cluster 55: 1% of solutions | same approach? [ ]

`b:max c:comprehension c:for c:maxmin c:nested_loop f:math.hypot m:math`

```python
# s875939298
import math

n = int(input())
xy = [list(map(int, input().split())) for _ in range(n)]

test_case = []
for i in range(n):
    x, y = xy[i]
    test_case.append((y, -x))
    test_case.append((-y, x))

ret = 0
for nx, ny in test_case:
    sx, sy = 0, 0
    for j in range(n):
        x, y = xy[j]
        if nx * x + ny * y > 0 or (nx * x + ny * y == 0 and -ny * x + nx * y >= 0):
            sx += x
            sy += y
    ret = max(ret, math.hypot(sx, sy))
print(ret)
```

### cluster 56: 1% of solutions | same approach? [ ]

`b:max c:comprehension c:for c:maxmin c:nested_loop f:numpy.array f:numpy.dot f:numpy.linalg.norm m:numpy`

```python
# s497147454
import numpy as np

n = int(input())
x,y = np.array([list(map(int,input().split())) for _ in range(n)]).T

# 内積が0以上かどうか
def isin90deg(v1, v2):
    if np.dot(v1, v2) >= 0 : return 1
    else: return 0

# 内積が0かどうか
def is90deg(v1, v2):
    if np.dot(v1, v2) == 0 : return 1
    else: return 0

ans = []
for i in range(n):
    # tangent-vector, normal-vector
    tv, nv1 = np.array([x[i],y[i]]), np.array([y[i],-x[i]])
    nv2 = - nv1
    # tvから時計回り180度エリアにおけるベクトル和を考える
    # ただし、tvに平行なベクトル群（posi/nega）だけ例外処理
    for nv in [nv1, nv2]:
        sum,posi,nega = np.array([0,0]), np.array([0,0]), np.array([0,0])
        for j in range(n):
            v = np.array([x[j],y[j]])
            if isin90deg(v,nv): sum += v
            if is90deg(v,nv) and isin90deg(v,tv): posi += v
            if is90deg(v,nv) and not isin90deg(v,tv): nega += v
        # ユークリッド距離
        ans.append(np.linalg.norm(sum, ord=2))
        ans.append(np.linalg.norm(sum - posi, ord=2))
        ans.append(np.linalg.norm(sum - nega, ord=2))

print(max(ans))
```

### cluster 57: 1% of solutions | same approach? [ ]

`b:max c:comprehension c:for c:maxmin f:math.atan2 f:math.sqrt f:os.getenv m:math m:os`

```python
# s301007211
import math
import os
import sys

if os.getenv("LOCAL"):
    sys.stdin = open("_in.txt", "r")

sys.setrecursionlimit(2147483647)
INF = float("inf")
IINF = 10 ** 18
MOD = 10 ** 9 + 7

N = int(sys.stdin.readline())
XY = [list(map(int, sys.stdin.readline().split())) for _ in range(N)]


def calc(bx, by):
    base = math.atan2(bx, by)

    d1 = []
    d2 = []
    for x, y in XY:
        deg = (math.atan2(x, y) - base) % (math.pi * 2)
        if deg < math.pi:
            d1.append((x, y))
        else:
            d2.append((x, y))

    x1 = 0
    y1 = 0
    x2 = 0
    y2 = 0
    for x, y in d1:
        x1 += x
        y1 += y
    for x, y in d2:
        x2 += x
        y2 += y

    return max(math.sqrt(x1 ** 2 + y1 ** 2), math.sqrt(x2 ** 2 + y2 ** 2))


ans = 0
for x, y in XY:
    ans = max(ans, calc(x, y))
print(ans)
```

### cluster 58: 1% of solutions | same approach? [ ]

`b:max c:for c:maxmin c:nested_loop f:math.acos f:math.cos f:math.degrees f:math.radians f:math.sin f:numpy.arange f:numpy.array f:numpy.dot f:numpy.linalg.norm m:math m:numpy`

```python
# s354062839
# 無理やり0.1度ずつ行先を回す。

import math
import numpy as np

n = int(input())

eng_list = []

for _ in range(n):
    a = np.array(list(map(int, input().split())))
    eng_list.append(a)

# 角度
angles = []

for i in range(n):
    cos = (np.dot(eng_list[i], np.array([0, 1]))/(np.linalg.norm(eng_list[i])))
    angle = math.degrees(math.acos(cos))
    if eng_list[i][0] < 0:
        angle = 360 - angle
    angles.append(angle)


def hantei(a, b):
    coss = np.dot(a, b)/(np.linalg.norm(a)*np.linalg.norm(b))
    if coss > 1:
        coss = 1.0
    elif coss < -1:
        coss = -1.0
    angg = math.degrees(math.acos(coss))
    if angg < 90.0001:
        return True
    else:
        return False


def distance(a):
    dis = np.linalg.norm(a)
    return dis

pitch = 1 # 角度
dist = []

for ikisaki in np.arange(0, 360, pitch):
    dist_location = np.array([0, 0])
    for j in eng_list:
        i = np.array([math.cos(math.radians(ikisaki)), math.sin(math.radians(ikisaki))])
        if hantei(i, j):
            dist_location = dist_location + j
    dist.append(distance(dist_location))

print(max(dist))
```

### cluster 59: 1% of solutions | same approach? [ ]

`b:max c:for c:maxmin c:nested_loop f:numpy.cos f:numpy.sin f:numpy.sqrt m:numpy`

```python
# s706334874
import numpy as np

n=int(input())
xy=[]
for i in range(n):
    xy.append(list(map(int,input().split())))

def naiseki(a,b):
    if (a[0]*b[0]+a[1]*b[1])>0.0:
        return True
    else:
        return False
    
ans=0

for i in range(1001):
    xl=np.cos(np.pi*2.0*i/1000.0)
    yl=np.sin(np.pi*2.0*i/1000.0)
    x=0
    y=0
    for j in range(n):
        if naiseki([xl,yl],xy[j]):
            x+=xy[j][0]
            y+=xy[j][1]
    ans=max(ans,np.sqrt(x**2+y**2))
print(ans)
```

### cluster 60: 1% of solutions | same approach? [ ]

`b:pow c:comprehension c:for c:nested_loop`

```python
# s839599383
# -*- coding: utf-8 -*-
"""
Created on Sun Sep  1 22:14:11 2019

@author: Yamazaki Kenichi
"""


N = int(input())
xy = [list(map(int,input().split())) for i in range(N)]

def dfs(c):
    return pow(pow(c[0],2)+pow(c[1],2),1/2)

Case = []
pn=[2];A=100
for L in range(3,A):
    for L2 in pn:
        if L % L2 == 0:
            break
    else:
        pn.append(L)
        if N % L != 0:
            Case.append(L)

ans = 0
res = 0
for i in range(N):
    now = [0,0]
    for j in range(i,i+N):
        j %= N
        tmp = [now[0]+xy[j][0],now[1]+ xy[j][1]]
        if dfs(tmp) > dfs(now):
            now = tmp
    if dfs(now) > res:
        res = dfs(now)
    for c in Case:
        now = [0,0]
        for j in range(i,i+N):
            j = (j*c)%N
            tmp = [now[0]+xy[j][0],now[1]+ xy[j][1]]
            if dfs(tmp) > dfs(now):
                now = tmp
        if dfs(now) > res:
            res = dfs(now)
print(res)
```

### cluster 61: 1% of solutions | same approach? [ ]

`b:sorted c:comprehension c:for c:lambda c:nested_loop c:sort f:math.atan2 f:math.hypot m:math`

```python
# s090292685
import sys
import math

n = int(sys.stdin.readline().rstrip())
point = []
for i in range(n):
    ax = list(map(int, sys.stdin.readline().rstrip().split()))
    if ax[0] != 0 or ax[1] != 0:
        point.append(ax)

result = 0
plen = len(point)
if plen == 0:
    print(0)
    exit()

point = sorted(point, key=lambda x: math.atan2(x[1], x[0]))

point = point + point
for i in range(plen):
    maxdig = 0
    maxp = [0, 0]
    for j in range(i, i + plen):
        tmpp = (maxp[0] + point[j][0]) ** 2 + (maxp[1] + point[j][1]) ** 2
        if maxdig > tmpp:
            if result < maxdig:
                result = maxdig
            break
        else:
            maxdig = tmpp
            maxp[0] += point[j][0]
            maxp[1] += point[j][1]
            if j == i + plen -1 and result < maxdig:
                result = maxdig


print(result ** 0.5)
```

```python
# s832127943
from math import hypot,atan2
N = int(input())
XY = [tuple(map(int,input().split())) for i in range(N)]
xy = sorted(XY, key=lambda x:atan2(x[1],x[0]))
xy += xy

ans = 0
for i in range(N):
    sx = sy = 0
    for j in range(N):
        x,y = xy[i+j]
        sx += x
        sy += y
        d = hypot(sx,sy)
        if d > ans:
            ans = d
print(ans)
```

### cluster 62: 1% of solutions | same approach? [ ]

`b:sorted c:for c:nested_loop c:sort f:math.atan m:math`

```python
# s842837729
import math
def arg(x,y):
  if x==0:
    if y>0:
      return math.pi/2
    else:
      return 3*math.pi/2
  else:
    if x>0:
      return math.atan(y/x)
    else:
      return math.atan(y/x)+math.pi
n=int(input())
A=[]
for i in range(n):
  x,y=map(int,input().split())
  if x==0 and y==0:
    continue
  A.append([arg(x,y),x,y])
  A.append([arg(x,y)+2*math.pi,x,y])
A=sorted(A)
n=len(A)//2
ans=0
for i in range(n):#始点
  for j in range(1,n+1):#連続数
    X=0
    Y=0
    for k in range(i,i+j):
      X=X+A[k][1]
      Y=Y+A[k][2]
    d=(X**2+Y**2)**(1/2)
    if d>ans:
      ans=d
print(ans)
```

## p03196 (296 solutions, 97 clusters)

### cluster 0: 25% of solutions | same approach? [ ]

`c:for c:nested_loop c:while`

```python
# s830449751
def prime_factorize(P):
    prime = list()
    for i in range(2, P + 1):
        if i**2 <= P:
            if P % i == 0:
                c = 0
                while P % i == 0:
                    P //= i
                    c += 1
                prime.append([i, c])
            else:
                continue
        else:
            break

    if P != 1:
        prime.append([P, 1])

    return prime

def main2():
    N, P = map(int, input().split())

    prime = prime_factorize(P)
    ans = 1
    for p in prime:
        n, c = p
        ans *= (n ** (c // N)) 

    print(ans)

if __name__ == "__main__":
    main2()
```

```python
# s093650315
N,P = map(int,input().split())

def factorization(n):
    arr = []
    temp = n
    for i in range(2, int(-(-n**0.5//1))+1):
        if temp%i==0:
            cnt=0
            while temp%i==0:
                cnt+=1
                temp //= i
            arr.append([i, cnt])

    if temp!=1:
        arr.append([temp, 1])

    if arr==[]:
        arr.append([n, 1])

    return arr

a = factorization(P) 
su = 1
for j,k in a:
 # print(j,k,a)
  if k>=N:
    su *= j**(k//N)
  #  print(j,k,su)
print(su)
```

### cluster 1: 17% of solutions | same approach? [ ]

`a:items c:dict c:for c:nested_loop c:while f:collections.Counter m:collections`

```python
# s517928147
import collections as cl

N, P = map(int, input().split())
if P == 1:
    print(1)
    exit()
P_prime = []
while P % 2 == 0:
    P_prime.append(2)
    P //= 2
odd = 3
while odd * odd <= P:
    if P % odd == 0:
        P_prime.append(odd)
        P //= odd
    else:
        odd += 2
if P != 1:
    P_prime.append(P)

ans = 1
dic_P = cl.Counter(P_prime)
for prime, num in dic_P.items():
    ans *= pow(prime, num // N)
print(ans)
```

```python
# s451036178
from collections import Counter
n,p = [int(i) for i in input().split()]
def prime_factorize(n):
    a = []
    while n % 2 == 0:
        a.append(2)
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            a.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        a.append(n)
        
    
    return a


c = Counter(prime_factorize(p))

ans = 1
for k,v in c.items():
    if v >= n:
        ans *= k ** (v//n)
        
print(ans)
```

### cluster 2: 4% of solutions | same approach? [ ]

`a:get a:items c:dict c:for c:nested_loop c:while`

```python
# s983238999
N, P = map(int, input().split())
res = {}


def pf(n):
    c = 2
    while c * c <= n:
        while not n % c:
            res[c] = res.get(c, 0) + 1
            n //= c
        c += 1

    if n != 1:
        res[n] = 1


def main():
    pf(P)

    ans = 1
    for d in res:
        ans *= pow(d, res[d]//N)

    print(ans)


if __name__ == '__main__':
    main()
```

```python
# s102655159
def inpl(): return [int(i) for i in input().split()]

N, P = inpl()
pf={}
for i in range(2,int(P**0.5)+1):
    while P%i==0:
        pf[i]=pf.get(i,0)+1
        P//=i
if P>1:pf[P]=1
ans = 1
for i , v in pf.items():
    ans *=  i**(v//N)
print(ans)
```

### cluster 3: 2% of solutions | same approach? [ ]

`c:nested_loop c:while`

```python
# s710358551
N, P = map(int, input().split())
i = 2
ans = 1
while P > 1:
  if i * i > P:
    if N == 1:
      ans *= P
    break
  x = 0
  while P % i == 0:
    x += 1
    P //= i
  ans *= i ** (x // N)
  i += 1
print(ans)
```

```python
# s009337720
N, X = map(int, input().split())

t = 1
p = 2
while p * p <= X: # 2からルートxの範囲で素因数分解する
    e = 0
    while X % p == 0:
        X //= p
        e += 1  # 素数のカウント
    t *= p ** (e // N)
    p += 1
t *= X ** (1 // N) # 1または最初に与えられたX（素数）の1乗が残っているので、N個の数に次数を分配する

print(t)
```

### cluster 4: 2% of solutions | same approach? [ ]

`c:for`

```python
# s042444371
n,p = map(int, input().split())

if n==1:
    print(p)
    exit()

if n>40:
    print(1)
    exit()

for i in range(10**6,0,-1):
    if p%(i**n)==0:
        print(i)
        exit()
```

```python
# s241113076
N,P=list(map(int,input().split()))

ans=1
if N==1:
    ans=P
elif N>10**6:
    pass
else:
    for i in range(1,P):
        if P % (i**N)==0:
            ans=i
        elif P < i**N:
            break
print(ans)
```

### cluster 5: 5% of solutions | same approach? [ ]

`c:for c:nested_loop c:while f:math.sqrt m:math`

```python
# s327415587
import math
def myFactorization(n):
    '''nを素因数分解する

    戻り値: factList = [[prime1, exp1], [prime2, exp2],...] 
           n=(prime1)**exp1 * (prime2)**exp2 * ...
    '''

    factList=[]
    temp=n
    cnt=0
    while(temp%2==0):
        temp=temp//2
        cnt+=1
    if(cnt>0):
        factList.append([2,cnt])

    m=int(math.sqrt(n))+1
    for i in range(3,m+1,2):
        cnt=0
        while(temp%i==0):
            temp=temp//i
            cnt+=1
        if(cnt>0):
            factList.append([i,cnt])
        if(temp==1):
            break
    if(temp>1):
        factList.append([temp,1])
    return factList

def readinput():
    n,p=list(map(int,input().split()))
    return n,p

def main(n,p):
    factList=myFactorization(p)
    gcd=1
    for fact in factList:
        gcd=gcd*fact[0]**(fact[1]//n)
    return gcd

if __name__=='__main__':
    n,p=readinput()
    ans=main(n,p)
    print(ans)
```

```python
# s732307353
import sys, math
n, p = map(int, input().split())

sqp = math.floor(math.sqrt(p)) + 1
if n == 1:
    print(p)
    sys.exit(0)
insu = {}
for i in range(2, sqp + 1):
    while p % i == 0:
        p //= i
        if i in insu:
            insu[i] += 1
        else:
            insu[i] = 1
ans = 1
for i in insu:
    while insu[i] >= n:
        insu[i] -= n
        ans *= i
print(ans)
```

### cluster 6: 1% of solutions | same approach? [ ]

`b:round c:for`

```python
# s008478081
N,P = map(int,input().split())

if N==1:
    print(P)
else:
    pmax = round(P **(1/N)) +1
    ans=1 
    for i in range(2,pmax):
 
        if P % (i**N) == 0:
            ans = i
 
    print(ans)
```

```python
# s973970321
n,p = map(int,input().split())
dum = round(p**(1/n))
for i in range(dum,-1,-1):
    if p%(i**n) == 0:
        print(i)
        break
```

### cluster 7: 1% of solutions | same approach? [ ]

`c:for c:while`

```python
# s407584731
def factorize(n):
    if n==1:
        return [1]
    a=[]
    while n%2==0:
        a.append(2)
        n//=2
    f=3
    while f*f<=n:
        if n%f==0:
            a.append(f)
            n//=f
        else:
            f+=2
    if n!=1:
        a.append(n)
    return a
def r(a):
    ll,l=[],1
    for i in range(len(a)-1):
        if a[i]==a[i+1]:
            l+=1
        else:
            ll.append([l,a[i]])
            l=1
    ll.append([l,a[-1]])
    return ll
n,p=map(int,input().split())
a=r(factorize(p))
b=1
for i in a:
    b*=i[1]**(i[0]//n)
print(b)
```

```python
# s448754552
def factorize(n):
    a=[]
    while n%2==0:
        a.append(2)
        n//=2
    f=3
    while f*f<=n:
        if n%f==0:
            a.append(f)
            n//=f
        else:
            f+=2
    if n!=1:
        a.append(n)
    return a
def rle(a): #圧縮された要素を保持
    ll,l=[],1
    for i in range(len(a)-1):
        if a[i]==a[i+1]:
            l+=1
        else:
            ll.append([l,a[i]])
            l=1
    ll.append([l,a[-1]])
    return ll
n,p=map(int,input().split())
if p==1:
    print(1)
    exit()
ans=1
for i,j in rle(factorize(p)):
    if i>=n:
        ans*=j**(i//n)
print(ans)
```

### cluster 8: 4% of solutions | same approach? [ ]

`a:items c:dict c:for c:nested_loop c:while f:collections.defaultdict f:math.sqrt m:collections m:math`

```python
# s782811005
from sys import stdin, stdout
from collections import defaultdict
import math

def chai(a):
    ans = defaultdict(int)
    i = 2
    while i <= int(math.sqrt(a)):
        while a % i == 0:
            ans[i] += 1
            a //= i
        i += 1
    if a != 1:
        ans[a] += 1
    return ans
    
n, p = map(int, stdin.readline().strip().split())

tmp = chai(p)
ans = 1
for key, value in tmp.items():
    while value >= n:
        ans *= key
        value -= n
stdout.writelines(str(ans) + '\n')
```

```python
# s815125508
from math import sqrt, floor
from collections import defaultdict


N, P = map(int, input().split())

X = defaultdict(int)
cnt = 2
for a in range(2, floor(sqrt(P)) + 1):
    while P % a == 0:
        X[a] += 1
        P = P // a
if P > 1:
    X[P] += 1

ans = 1
for k, v in X.items():
    ans *= k ** (v // N)
print(ans)
```

### cluster 9: 1% of solutions | same approach? [ ]

`a:keys b:dict c:dict c:for c:nested_loop c:while`

```python
# s113028813
n,p=map(int,input().split())
d=dict()
for i in range(2,int(p**0.5)+1):
    d[i]=0
    while p%i==0:
        d[i]+=1
        p//=i
if p!=1:d[p]=1
ans=1
for i in d.keys():
    ans*=i**(d[i]//n)
print(ans)
```

```python
# s410063712
def PF(P):
    PF = dict()
    Po, x = P, 2
    while x < Po ** 0.5:
        i = 0
        while P % x == 0:
            P //= x
            i += 1
        if i > 0:
            PF[x] = i
        x += 1
    return PF

N, P = map(int, input().split())
if N == 1:
    print(P)
elif P <= 3:
    print(1)
else:
    F, ans = PF(P), 1
    for x in list(F.keys()):
        ans *= x ** (F[x] // N)
    print(ans)
```

### cluster 10: 3% of solutions | same approach? [ ]

`a:keys c:dict c:for c:while f:collections.Counter m:collections`

```python
# s447949919
from collections import Counter

def prime(x):
    l = []
    while x%2 == 0:
        x //= 2
        l.append(2)
    f = 3
    while f**2 <= x:
        if x%f == 0:
            l.append(f)
            x //= f
        else:
            f += 2
    if x != 1:
        l.append(x)
    return l

n, p = map(int, input().split())
m = Counter(prime(p)).most_common()
ans = 1
for i in m:
    ans *= i[0]**(i[1]//n)
print(ans)
```

```python
# s121870421
def prime_factorize(n):
    a = []
    while n % 2 == 0:
        a.append(2)
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            a.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        a.append(n)
    return a


N,P = map(int,input().split())
from collections import Counter
aa = Counter(prime_factorize(P))
#print(aa)
ans = 1
for key in aa.keys():
    ans *= key**(aa[key]//N)
print(ans)
```

### cluster 11: 1% of solutions | same approach? [ ]

`a:pop c:comprehension c:for c:nested_loop c:recursion c:ternary c:while`

```python
# s718574172
def factorize(n):
    fct = []  # prime factor
    b, e = 2, 0  # base, exponent
    while b * b <= n:
        while n % b == 0:
            n = n // b
            e = e + 1
        if e > 0:
            fct.append((b, e))
        b, e = b + 1, 0
    if n > 1:
        fct.append((n, 1))
    return fct


def divisorize(fct):
    b, e = fct.pop()  # base, exponent
    pre_div = divisorize(fct) if fct else [[]]
    suf_div = [[(b, k)] for k in range(e + 1)]
    return [pre + suf for pre in pre_div for suf in suf_div]


n, p = map(int, input().split())

res = 1
maxcnt = 0

for m, cnt in factorize(p):
    while cnt >= n:
        res *= m
        cnt -= n
        

print(res)
```

```python
# s474464633
# coding: utf-8
# Your code here!

def usage(n):
    
    # print('# 素因数')
    fct = factorize(n)
    # print(fct, num(fct))
    return fct
    # print('# 約数')
    # for div in divisorize(fct):
    #     print(div, num(div))


def factorize(n):
    fct = []  # prime factor
    b, e = 2, 0  # base, exponent
    while b * b <= n:
        while n % b == 0:
            n = n // b
            e = e + 1
        if e > 0:
            fct.append((b, e))
        b, e = b + 1, 0
    if n > 1:
        fct.append((n, 1))
    return fct


def divisorize(fct):
    b, e = fct.pop()  # base, exponent
    pre_div = divisorize(fct) if fct else [[]]
    suf_div = [[(b, k)] for k in range(e + 1)]
    return [pre + suf for pre in pre_div for suf in suf_div]


def num(fct):
    a = 1
    for base, exponent in fct:
        a = a * base**exponent
    return a


if __name__ == '__main__':
    N,P = map(int,input().split())
    fct = usage(P)
    ans = 1
    for i,j in fct:
        if j >= N:
            ans *= i**(j//N)
    print(ans)
```

### cluster 12: 1% of solutions | same approach? [ ]

`a:sort c:for c:nested_loop c:sort c:while`

```python
# s529773204
def divisor(x):
    res = []
    for i in range(1, int(x ** 0.5) + 1):
        if x % i == 0:
            res.append(i)
            if i * i != x:
                res.append(x // i)
    res.sort()
    return res


def prime_factorization(x):
    N = x
    d = divisor(x)
    res = []
    for i in d:
        if i == 1:
            continue
        cnt = 0
        while N % i == 0:
            cnt += 1
            N //= i
        if cnt != 0:
            res.append((i, cnt))
    return res


if __name__ == "__main__":
    n, p = map(int, input().split())
    pf = prime_factorization(p)

    ans = 1
    for v, cnt in pf:
        if cnt >= n:
            ans *= v**(cnt//n)

    print(ans)
```

```python
# s282885377
def factorization(n):
    retlist = []
    temp = n
    for i in range(2, int(-(-n**0.5//1))+1):
        if temp%i==0:
            cnt=0
            while temp%i==0:
                cnt+=1
                temp //= i
            retlist.append([i, cnt])

    if temp!=1:
        retlist.append([temp, 1])

    if retlist==[]:
        retlist.append([n, 1])

    return retlist

def gcd(x, y):
    while y != 0:
        x, y = y, x % y
    return x

n,p=map(int,input().split())
l=factorization(p)
l.sort(key=lambda x: x[1])
ans=1
for ll in l:
    ans*=ll[0]**(ll[1]//n)
print(ans)
```

### cluster 13: 1% of solutions | same approach? [ ]

`c:for c:nested_loop c:slice c:slice_step c:while`

```python
# s287710445
# coding: utf-8
# Your code here!
# coding: utf-8
# Your code here!
N,P=map(int,input().split())
l=[0]*int(-(-P**0.5//1)+1)

if N==1:
    print(P)
    exit()

for i in range(2,int(-(-P**0.5//1)+1))[::-1]:
    p=P
    count=0
    while p%i==0:
        p/=i
        count+=1
        if count==N:
            print(i)
            exit()
print(1)
```

```python
# s036688033
n, p = map(int, input().split())


def factorization_in_prime_number(x):
    prime_factor = []
    degree = 0
    while x % 2 == 0:
        x //= 2
        degree += 1
    if degree:
        prime_factor.append((2, degree))
    m = int(x**.5) + 1
    for i in range(3, m, 2):
        degree = 0
        while x % i == 0:
            x //= i
            degree += 1
        if degree:
            prime_factor.append((i, degree))
    if x != 1:
        prime_factor.append((x, 1))
    return prime_factor


ans = 1
factor = factorization_in_prime_number(p)
for f, d in factor[::-1]:
    ans *= f ** (d//n)
print(ans)
```

### cluster 14: 1% of solutions | same approach? [ ]

`c:while`

```python
# s446945009
n, p = list(map(int, input().split()))
if(n == 1):
  print(p)
elif(p == 1):
  print(1)
elif(n > 64):
  print(1)
else:
  ans = 1
  tmp = 2
  while(tmp**n <= p):
    if((p%(tmp**n)) == 0): ans = tmp
    tmp+=1
  print(ans)
```

```python
# s292616011
import sys
input = sys.stdin.readline

def main():
    N,P = map(int,input().split())
    if N==1:
        print(P)
    elif N>50:
        print(1)
    else:
        ans = 1
        insuu = 2
        while insuu**N<=P:
            if P%(insuu**N)==0:
                ans *= insuu
                P //= insuu**N
            else:
                insuu += 1
        print(ans)

if __name__ == '__main__':
    main()
```

### cluster 15: 0% of solutions | same approach? [ ]

`a:__init__ a:bit_length a:setdefault b:chr b:ord b:pow b:super c:class c:for c:nested_loop c:ternary c:while f:functools.reduce m:bisect m:collections m:functools m:heapq m:itertools m:math`

```python
# s297332036
import sys
from sys import exit
from collections import deque
from bisect import bisect_left, bisect_right, insort_left, insort_right #func(リスト,値)
from heapq import heapify, heappop, heappush
from itertools import product, permutations, combinations, combinations_with_replacement
from functools import reduce
from math import sin, cos, tan, asin, acos, atan, degrees, radians

sys.setrecursionlimit(10**6)
INF = 10**20
eps = 1.0e-20
MOD = 10**9+7

def lcm(x,y):
    return x*y//gcd(x,y)
def lgcd(l):
    return reduce(gcd,l)
def llcm(l):
    return reduce(lcm,l)
def powmod(n,i,mod):
    return pow(n,mod-1+i,mod) if i<0 else pow(n,i,mod)
def div2(x):
    return x.bit_length()
def div10(x):
    return len(str(x))-(x==0)
def perm(n,mod=None):
    ans = 1
    for i in range(1,n+1):
        ans *= i
        if mod!=None:
            ans %= mod
    return ans
def intput():
    return int(input())
def mint():
    return map(int,input().split())
def lint():
    return list(map(int,input().split()))
def ilint():
    return int(input()), list(map(int,input().split()))
def judge(x, l=['Yes', 'No']):
    print(l[0] if x else l[1])
def lprint(l, sep='\n'):
    for x in l:
        print(x, end=sep)
def ston(c, c0='a'):
    return ord(c)-ord(c0)
def ntos(x, c0='a'):
    return chr(x+ord(c0))
class counter(dict):
    def __init__(self, *args):
        super().__init__(args)
    def add(self,x,d=1):
        self.setdefault(x,0)
        self[x] += d
class comb():
    def __init__(self, n, mod=None):
        self.l = [1]
        self.n = n
        self.mod = mod
    def get(self,k):
        l,n,mod = self.l, self.n, self.mod
        k = n-k if k>n//2 else k
        while len(l)<=k:
            i = len(l)
            l.append(l[i-1]*(n+1-i)//i if mod==None else (l[i-1]*(n+1-i)*powmod(i,-1,mod))%mod)
        return l[k]

N,P = mint()
ans = 1
p = 2
while P>1:
    if P%p==0:
        n = 0
        while P%p==0:
            n += 1
            P //= p
            if n==N:
                ans *= p
                n = 0
    p = p+1 if p*p<P else P
print(ans)
```

### cluster 16: 0% of solutions | same approach? [ ]

`a:__next__ c:dict c:for c:generator c:lambda c:nested_loop c:while f:clipboard.get f:collections.defaultdict m:clipboard m:collections`

```python
# s329022909
import sys
import collections

input_methods=['clipboard','file','key']
using_method=0
input_method=input_methods[using_method]

tin=lambda : map(int, input().split())
lin=lambda : list(tin())
mod=1000000007

#+++++

def main():
	#a = int(input())
	n, p = tin()
	#s = input()
	bb=collections.defaultdict(lambda : 0)
	tp = p
	for i in range(2, p):
		if tp % i == 0:
			while tp % i == 0:
				bb[i] += 1
				tp = tp // i
				
		if i * i > tp:
			bb[tp] += 1
			break
	
	rr = 1
	for k in bb:
		#pa((k, bb[k]))
		if bb[k] >= n:
			rr *= k**(bb[k]//n)
	print(rr)
		
	
#+++++
isTest=False

def pa(v):
	if isTest:
		print(v)
		
def input_clipboard():
	import clipboard
	input_text=clipboard.get()
	input_l=input_text.splitlines()
	for l in input_l:
		yield l

if __name__ == "__main__":
	if sys.platform =='ios':
		if input_method==input_methods[0]:
			ic=input_clipboard()
			input = lambda : ic.__next__()
		elif input_method==input_methods[1]:
			sys.stdin=open('inputFile.txt')
		else:
			pass
		isTest=True
	else:
		pass
		#input = sys.stdin.readline
			
	ret = main()
	if ret is not None:
		print(ret)
```

### cluster 17: 1% of solutions | same approach? [ ]

`a:add a:count b:pow b:set c:for c:nested_loop c:set c:while`

```python
# s563933756
def factorization(n):
    p=2
    fcr=[]
    while p*p<=n:
        while n%p==0:
            fcr.append(p)
            n//=p
        p+=1
    if n>1:
        fcr.append(n)
    return fcr

n,p=map(int,input().split())
fcr=factorization(p)
ans=1
for i in set(fcr):
  if fcr.count(i)//n>=1:
    ans*=i**(fcr.count(i)//n)
print(ans)
```

```python
# s821348877
import sys
input = sys.stdin.readline

N, P = map(int, input().split())
if N == 1:
  print(P)
  exit(0)
i = 2
x = P + 0
l = []
s = set()
while i * i <= P:
  while x % i == 0:
    x //= i
    l.append(i)
    s.add(i)
  i += 1
if x >= 2:
  l.append(x)
  s.add(x)
#print(l)
res = 1
for y in s:
  t = l.count(y)
  if t >= N:
    res *= pow(y, (t // N))
print(res)
```

### cluster 18: 0% of solutions | same approach? [ ]

`a:add_target a:get_result a:items b:dict b:pow c:class c:dict c:for c:nested_loop c:while f:collections.Counter m:collections`

```python
# s220404842
from collections import Counter

class Factorize:
    def __init__(self):
        self.primes = Counter()

    def add_target(self, n):
        for i in range(2, int(n**0.5)+1):
            while n%i==0:
                self.primes[i] += 1
                n //= i
            if not n:
                break
        if n>1:
            self.primes[n] += 1
    
    def get_result(self):
        return dict(self.primes)

N, P = map(int, input().split())
fact = Factorize()
fact.add_target(P)
d = fact.get_result()
ans = 1
for i, j in d.items():
    ans *= pow(i, j//N)
print(ans)
```

### cluster 19: 0% of solutions | same approach? [ ]

`a:count b:set c:for c:set c:while`

```python
# s375991190
n, p = map(int, input().split())
if n == 1:
    print(p)
    exit()
l = []
i = 2
while p > 1:
    if p % i == 0:
        p //= i
        l.append(i)
    else:
        i += 1
        if i > p ** (1/2):
            break
        
ans = 1

for i in set(l):
    m = l.count(i)
    if n <= m:
        ans *= i ** (m // n)

print(ans)
```

### cluster 20: 1% of solutions | same approach? [ ]

`a:difference_update a:keys b:pow b:set c:dict c:for c:nested_loop c:set c:while f:collections.Counter m:collections`

```python
# s774433100
def fact(A):
    c0 = A
    r = 2
    lis = []
    count = 1
    while A != 1:
        if A%r == 0:
            A = A//r
            lis.append(r)
            r = 2
        else:
            r += 1
        if r > int(pow(c0,0.5))+1:
            lis.append(A)
            break
    return(lis)
n,p = map(int,input().split())
lis = fact(p)
L = list(set(lis))
import collections
c = collections.Counter(lis)
ans = 1
for x in L:
    if c[x] >= n:
        ans *= x**(c[x]//n)
print(ans)
```

```python
# s358188937
from collections import Counter

N, P = map(int, input().split())

# n以下の全ての素数のセットを返す関数
def prime_set(n):
    primes = set(range(2, n+1))
    for i in range(2, int(n**0.5) + 1):
        primes.difference_update(range(i*2, n+1, i))
    return primes

# nを素因数分解して素因数の全リストを返す関数
def prime_factors(n):
    f = []
    for i in prime_set(int(n**0.5) + 1):
        while n % i == 0:
            f.append(i)
            n //= i
    if n > 1:
        f.append(n)
    return f

c = Counter(prime_factors(P))
ans = 1

for x in c.keys():
    ans *= pow(x, int(c[x]//N))

print(ans)
```

### cluster 21: 0% of solutions | same approach? [ ]

`a:factorint a:items c:class c:dict c:for c:nested_loop c:while`

```python
# s439668443
class Factorization:
  def __init__(self):
    self.F={}
    self.i=2
    self.c=0
    
  def factorint(self,x):
    while self.i**2<=x:
      if x%self.i==0:
        self.c=0
        while x%self.i==0:
          x=x//self.i
          self.c+=1
        self.F[self.i]=self.c
      self.i+=1
    if x!=1:
      self.F[x]=1
    return self.F
fac=Factorization()
N,P=map(int,input().split())
A=fac.factorint(P)
ans=1
for i,q in A.items():
  ans*=i**(q//N)
print(ans)
```

### cluster 22: 0% of solutions | same approach? [ ]

`a:get a:items c:dict c:for c:nested_loop c:while m:bisect m:collections m:copy m:heapq m:itertools m:math`

```python
# s796853904
def pff(m):
    pf = {}
    for i in range(2, int(m ** 0.5) + 1):
        while m % i == 0:
            pf[i] = pf.get(i, 0) + 1
            m //= i
    if m > 1: pf[m] = 1
    return pf
def examC():
    N, P = LI()
    d = pff(P)
#    print(d)
    ans = 1
    for key,i in d.items():
        ans *= key**(i//N)
    print(ans)
    return

import sys,copy,bisect,itertools,heapq,math
from heapq import heappop,heappush,heapify
from collections import Counter,defaultdict,deque
def I(): return int(sys.stdin.readline())
def LI(): return list(map(int,sys.stdin.readline().split()))
def LSI(): return list(map(str,sys.stdin.readline().split()))
def LS(): return sys.stdin.readline().split()
def SI(): return sys.stdin.readline().strip()
mod = 10**9 + 7
inf = float('inf')

if __name__ == '__main__':
    examC()
```

### cluster 23: 0% of solutions | same approach? [ ]

`a:get a:items c:dict c:for c:recursion`

```python
# s843214803
N,P = map(int,input().split())

def factoring(M,n=2):
    for i in range(n,int(M**0.5)+1):
        if M%i==0:
            ret = factoring(M//i,i)
            ret[i] = ret.get(i,0)+1
            return ret
    return {M:1}

ans = 1
for a,n in factoring(P).items():
    ans *= a**(n//N)
print(ans)
```

### cluster 24: 0% of solutions | same approach? [ ]

`a:get a:keys b:dict c:dict c:for c:while f:math.pow f:math.sqrt m:math`

```python
# s175844097
import math
a=input().split()
n=int(a[0])
p=int(a[1])
d=dict()
rest=p
i=2
while i<=math.sqrt(rest):
    if rest%i==0:
        rest=rest/i
        d[i]=d.get(i,0)+1
        continue
    i=i+1

d[rest]=d.get(rest,0)+1

res=1
for key in d.keys():
    if d[key]>=n:
        tmp=math.pow(key,int(d[key]/n))
        res=res*tmp
print(int(res))
```

### cluster 25: 1% of solutions | same approach? [ ]

`a:items a:setdefault b:dict c:dict c:for c:nested_loop c:while`

```python
# s027111321
n, p = map(int, input().split())

# 素因数分解
def factors_counts(n):
    facs = dict()
    while n%2 == 0:
        facs.setdefault(2, 0)
        facs[2] += 1
        n //=2

    for f in range(3, int(n**0.5)+ 1, 2):
        while n%f == 0:
            facs.setdefault(f, 0)
            facs[f] += 1
            n //= f
    if n != 1:
        facs.setdefault(n, 0)
        facs[n] += 1
    return facs

facs = factors_counts(p)

ans = 1
for f, c in facs.items():
    nn = c//n
    if nn > 0:
        ans *= (f**nn)
print(ans)
```

```python
# s064273973
def prime_factorize(n):
    cnt = {}
    f = 2
    while f * f <= n:
        if n%f != 0:
            f += 1
            continue
        cnt.setdefault(f, 0)
        cnt[f] += 1
        n //= f
    if n > 1:
        cnt.setdefault(n, 0)
        cnt[n] += 1
    return cnt
n, p = map(int, input().split())
cnt = prime_factorize(p)
ans = 1
for k, v in cnt.items():
    ans *= k ** (v//n)
print(ans)
```

### cluster 26: 0% of solutions | same approach? [ ]

`a:items a:sort c:dict c:for c:nested_loop c:sort c:while f:collections.Counter f:math.floor f:math.sqrt m:bisect m:collections m:heapq m:itertools m:math m:operator`

```python
# s566876617
#!/usr/bin/env python3
#CADDi C

import sys
import math
import bisect
sys.setrecursionlimit(1000000000)
from heapq import heappush, heappop
from collections import defaultdict
from itertools import accumulate
from collections import Counter
from collections import deque
from operator import itemgetter
from itertools import permutations
mod = 10**9 + 7
def I(): return int(sys.stdin.readline())
def LI(): return list(map(int,sys.stdin.readline().split()))

def trial_division(n):
    factor = []
    tmp = int(math.sqrt(n)) + 1
    for i in range(2,tmp):
        while n % i == 0:
            n //= i
            factor.append(i)
    if n != 1:
        factor.append(n)
    factor.sort()
    return factor
n,p = LI()
P = trial_division(p)
P = list(Counter(P).items())
ans = 1
for i,j in P:
    ans *= i**(math.floor(j/n))
print(ans)
```

### cluster 27: 0% of solutions | same approach? [ ]

`a:items b:pow c:comprehension c:dict c:for c:lambda c:nested_loop c:slice c:while f:collections.defaultdict m:bisect m:collections m:heapq m:itertools m:math`

```python
# s547420898
#!usr/bin/env python3
from collections import defaultdict, deque
from heapq import heappush, heappop
from itertools import permutations, accumulate
import sys
import math
import bisect
def LI(): return [int(x) for x in sys.stdin.buffer.readline().split()]
def I(): return int(sys.stdin.buffer.readline())
def LS():return [list(x) for x in sys.stdin.readline().split()]
def S():
    res = list(sys.stdin.readline())
    if res[-1] == "\n":
        return res[:-1]
    return res
def IR(n):
    return [I() for i in range(n)]
def LIR(n):
    return [LI() for i in range(n)]
def SR(n):
    return [S() for i in range(n)]
def LSR(n):
    return [LS() for i in range(n)]

sys.setrecursionlimit(1000000)
mod = 1000000007

def solve():
    def f(n):
        res = defaultdict(lambda : 0)
        i = 2
        m = n
        while i*i <= n:
            while m%i == 0:
                res[i] += 1
                m //= i
            i += 1
        res[m] += 1
        return res

    n,p = LI()
    f = f(p)
    ans = 1
    for i,j in f.items():
        ans *= pow(i,j//n)
    print(ans)
    return

#Solve
if __name__ == "__main__":
    solve()
```

### cluster 28: 0% of solutions | same approach? [ ]

`a:items b:pow c:comprehension c:dict c:for c:lambda c:nested_loop c:while f:collections.defaultdict f:math.floor f:math.sqrt m:collections m:math`

```python
# s072712875
from sys import stdin
from collections import defaultdict
from math import sqrt, floor
N, P = [int(_) for _ in stdin.readline().rstrip().split()]
m = int(sqrt(P)+2)
d = defaultdict(lambda: 0)

for i in range(2, m):
    if P % i == 0:
        a = 0
        while P % i == 0:
            a += 1
            P //= i
        d[i] = a
if P != 1:
    d[P]=1

ans = 1
for p, n in d.items():
    ans *= pow(p, floor(n/N))
print(ans)
```

### cluster 29: 0% of solutions | same approach? [ ]

`a:items b:pow c:dict c:for c:nested_loop c:slice c:slice_step c:while f:collections.defaultdict f:math.sqrt f:numpy.ones m:collections m:math m:numpy`

```python
# s390267742
import numpy as np
from collections import defaultdict
from math import sqrt


def sieve(x):
    primes = []
    is_prime = np.ones(x + 1, bool)
    is_prime[0] = is_prime[1] = False
    for i in range(x + 1):
        if is_prime[i]:
            primes.append(i)
            is_prime[2*i::i] = False

    return primes


def prime_fact(x):
    mx = int(sqrt(x)) + 5
    primes = sieve(mx)
    pf = defaultdict(int)
    for e in primes:
        while x % e == 0:
            x //= e
            pf[e] += 1

    if x != 1:
        pf[x] += 1

    return pf


n, p = map(int, input().split())

pf = prime_fact(p)
ans = 1
for k, v in pf.items():
    ans *= pow(k, v // n)

print(ans)
```

### cluster 30: 0% of solutions | same approach? [ ]

`a:items b:zip c:comprehension c:dict c:for c:nested_loop c:slice c:while f:collections.defaultdict m:collections m:functools m:math`

```python
# s257941640
import sys, math
from functools import lru_cache
from collections import defaultdict
sys.setrecursionlimit(500000)
MOD = 10**9+7

def input():
    return sys.stdin.readline()[:-1]

def mi():
    return map(int, input().split())

def ii():
    return int(input())

def i2(n):
    tmp = [list(mi()) for i in range(n)]
    return [list(i) for i in zip(*tmp)]

# 素因数分解
def prime_decomposition(n):
    i = 2
    table = defaultdict(int)
    while i * i <= n:
        while n % i == 0:
            n //= i
            table[i] += 1
        i += 1
    if n > 1:
        table[n] += 1
    return table


def main():
    N, P = mi()
    ans = 1
    for k, v in prime_decomposition(P).items():
        ans *= k**(v//N)
    print(ans)

if __name__ == '__main__':
    main()
```

### cluster 31: 0% of solutions | same approach? [ ]

`a:items c:comprehension c:dict c:for c:lambda c:nested_loop c:while f:collections.Counter m:bisect m:collections m:copy m:heapq m:itertools m:math m:string`

```python
# s465578624
import bisect, collections, copy, heapq, itertools, math, string, sys
input = lambda: sys.stdin.readline().rstrip() 
sys.setrecursionlimit(10**7)
INF = float('inf')
def I(): return int(input())
def F(): return float(input())
def SS(): return input()
def LI(): return [int(x) for x in input().split()]
def LI_(): return [int(x)-1 for x in input().split()]
def LF(): return [float(x) for x in input().split()]
def LSS(): return input().split()

def primeFactorization(n):
    ans = []
    temp = n
    while temp%2 == 0:
        ans.append(2)
        temp //= 2
    for i in range(3, int(n**0.5)+1, 2):
        while temp%i == 0:
            ans.append(i)
            temp //= i
    if temp > 1:
        ans.append(temp)
    return collections.Counter(ans)

def resolve():
    N, P = LI()

    pf = primeFactorization(P)
    ans = 1
    for k, v in pf.items():
        ans *= k ** (v // N)

    print(ans)

if __name__ == '__main__':
    resolve()
```

### cluster 32: 0% of solutions | same approach? [ ]

`a:items c:comprehension c:dict c:for c:nested_loop c:while f:collections.Counter f:math.sqrt m:array m:bisect m:collections m:copy m:fractions m:functools m:heapq m:itertools m:math m:random m:re m:string m:time`

```python
# s618423547
import math,string,itertools,fractions,heapq,collections,re,array,bisect,sys,random,time,copy,functools
from collections import deque

sys.setrecursionlimit(10**7)
inf = 10**20
mod = 10**9 + 7

DR = [1, -1, 0, 0]
DC = [0, 0, 1, -1]

def LI(): return [int(x) for x in sys.stdin.readline().split()]
def LI_(): return [int(x)-1 for x in sys.stdin.readline().split()]
def LF(): return [float(x) for x in sys.stdin.readline().split()]
def LS(): return sys.stdin.readline().split()
def I(): return int(sys.stdin.readline())
def F(): return float(sys.stdin.readline())
def S(): return input()

def integer_factorization(n):
    prime_count = collections.Counter()
    for i in range(2, int(math.sqrt(n)) + 2):
        while n % i == 0:
            n //= i
            prime_count[i] += 1
    if n > 1:
        prime_count[n] += 1
    return prime_count

def main():
    N, P = LI()
    d = integer_factorization(P)
    ans = 1
    for k, v in d.items():
        if v // N >= 1:
            ans *= k ** (v // N)
    print(ans)

main()
```

### cluster 33: 0% of solutions | same approach? [ ]

`a:items c:comprehension c:dict c:for c:nested_loop c:while f:collections.Counter m:bisect m:collections m:itertools m:math m:re`

```python
# s300025982
import sys
import collections
import itertools
import math
import re
from collections import Counter
from collections import deque
from collections import defaultdict
import bisect

N, P = [int(x) for x in input().split()]


def prime_decomposition(n):
    i = 2
    table = []
    while i * i <= n:
        while n % i == 0:
            n //= i
            table.append(i)
        i += 1
    if n > 1:
        table.append(n)
    return table


t = prime_decomposition(P)
c = collections.Counter(t)

ret = 1
for k,v in c.items():
    v2 = v
    while v2 >= N:
        ret *= k
        v2 -= N

print(ret)
```

### cluster 34: 0% of solutions | same approach? [ ]

`a:items c:comprehension c:dict c:for c:nested_loop c:while f:collections.defaultdict m:bisect m:collections m:copy m:functools m:heapq m:itertools m:math m:operator m:pprint m:random m:string`

```python
# s813947494
from collections import defaultdict, deque, Counter
from heapq import heappush, heappop, heapify
import math
import bisect
import random
from itertools import permutations, accumulate, combinations, product
import sys
from pprint import pprint
from copy import deepcopy
import string
from bisect import bisect_left, bisect_right
from math import factorial, ceil, floor
from operator import mul
from functools import reduce
from pprint import pprint


sys.setrecursionlimit(2147483647)
INF = 10 ** 13
def LI(): return list(map(int, sys.stdin.readline().split()))
def I(): return int(sys.stdin.readline())
def LS(): return sys.stdin.buffer.readline().rstrip().decode('utf-8').split()
def S(): return sys.stdin.buffer.readline().rstrip().decode('utf-8')
def IR(n): return [I() for i in range(n)]
def LIR(n): return [LI() for i in range(n)]
def SR(n): return [S() for i in range(n)]
def LSR(n): return [LS() for i in range(n)]
def SRL(n): return [list(S()) for i in range(n)]
def MSRL(n): return [[int(j) for j in list(S())] for i in range(n)]
mod = 1000000007

def prime_decomposition(n):
    D = defaultdict(int)
    for i in range(2, int(n ** 0.5) + 1):
        while n % i == 0:
            D[i] += 1
            n //= i
        if n == 1:
            break
    if n != 1:
        D[n] += 1
    return D

n, p = LI()
D = prime_decomposition(p)
ans = 1
for k, v in D.items():
    ans *= (k ** (v // n))

print(ans)
```

### cluster 35: 0% of solutions | same approach? [ ]

`a:items c:comprehension c:dict c:for c:nested_loop c:while f:math.floor f:math.sqrt m:math`

```python
# s449725538
import sys
sys.setrecursionlimit(10 ** 5 + 10)


def input(): return sys.stdin.readline().strip()


def resolve():
    n, p = map(int, input().split())
    import math

    # cf. https://qiita.com/suecharo/items/14137fb74c26e2388f1f

    def make_prime_list_2(num):
        if num < 2:
            return []

        # 0のものは素数じゃないとする
        prime_list = [i for i in range(num + 1)]
        prime_list[1] = 0  # 1は素数ではない
        num_sqrt = math.sqrt(num)

        for prime in prime_list:
            if prime == 0:
                continue
            if prime > num_sqrt:
                break

            for non_prime in range(2 * prime, num, prime):
                prime_list[non_prime] = 0

        return [prime for prime in prime_list if prime != 0]

    def prime_factorization_2(num):
        """numの素因数分解
        素因数をkeyに乗数をvalueに格納した辞書型dict_counterを返す"""

        if num <= 1:
            # 例えば1を食ったときの対処の仕方は問題によって違うと思うのでそのつど考える。
            # cf. https://atcoder.jp/contests/abc110/submissions/12688244
            return False
        else:
            num_sqrt = math.floor(math.sqrt(num))
            prime_list = make_prime_list_2(num_sqrt)

            dict_counter = {}  # 何度もこの関数を呼び出して辞書を更新したい時はこれを引数にして
            # cf. https://atcoder.jp/contests/arc034/submissions/12251452

            for prime in prime_list:
                while num % prime == 0:
                    if prime in dict_counter:
                        dict_counter[prime] += 1
                    else:
                        dict_counter[prime] = 1
                    num //= prime
            if num != 1:
                if num in dict_counter:
                    dict_counter[num] += 1
                else:
                    dict_counter[num] = 1

            return dict_counter
    if p != 1:
        d = prime_factorization_2(p)
        ans = 1
        for k, v in d.items():
            if v >= n:
                ans *= k**(v//n)
        print(ans)
    else:
        print(1)


resolve()
```

### cluster 36: 0% of solutions | same approach? [ ]

`a:items c:dict c:for c:nested_loop c:while f:collections.defaultdict m:collections m:heapq m:itertools m:math m:time`

```python
# s559584115
import sys
import itertools
# import numpy as np
import time
import math
import heapq
from collections import defaultdict
from collections import Counter
sys.setrecursionlimit(10 ** 7)
 
INF = 10 ** 18
MOD = 10 ** 9 + 7
read = sys.stdin.buffer.read
readline = sys.stdin.buffer.readline
readlines = sys.stdin.buffer.readlines

# map(int, input().split())
N, P = map(int, input().split())

i = 2
facts = defaultdict(int)
while i ** 2 <= P:
    while P % i == 0:
        facts[i] += 1
        P //= i
    i += 1
if P > 1:
    facts[P] += 1
ans = 1
for k, v in facts.items():
    ans *= k ** (v // N)
print(ans)
```

### cluster 37: 1% of solutions | same approach? [ ]

`a:items c:dict c:for c:while`

```python
# s019202907
def prime_factorize(n):
    a = []
    while n % 2 == 0:
        a.append(2)
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            a.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        a.append(n)
    return a

n, p = map(int, input().split())

factors = prime_factorize(p)

factor = {}

for i in factors:
    if i not in factor:
        factor[i]=1
    else:
        factor[i]+=1
ans = 1
for i in factor:
    if factor[i]>=n:
        ans *= i**(factor[i]//n)
print(ans)
```

```python
# s772976513
def prime_factorize(n):
    a = []
    while n % 2 == 0:
        a.append(2)
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            a.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        a.append(n)
    return a


N, P = map(int, input().split())
res = prime_factorize(P)

cnt = {}
for r in res:
    if r not in cnt:
        cnt[r] = 1
    else:
        cnt[r] += 1

ans = 1
for k, v in cnt.items():
    ans *= k ** (v // N)
print(ans)
```

### cluster 38: 0% of solutions | same approach? [ ]

`a:items c:dict c:generator c:lambda c:while f:collections.Counter f:functools.reduce m:collections m:functools`

```python
# s241581696
from collections import Counter
from functools import reduce

N,P = list(map(int,input().split()))
def prime_factorize(n):
    while n % 2 == 0:
        yield 2
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            yield f
            n //= f
        else:
            f += 2
    if n != 1:
        yield n

counter = Counter(prime_factorize(P))

ans = reduce(lambda total, x: total * x[0] ** (x[1]//N), counter.items(), 1)
print(ans)
```

### cluster 39: 0% of solutions | same approach? [ ]

`a:join b:sorted c:for c:lambda c:nested_loop c:sort c:while f:fractions.gcd f:itertools.combinations f:itertools.permutations f:math.factorial m:bisect m:collections m:copy m:decimal m:fractions m:heapq m:itertools m:math m:string`

```python
# s079845391
import math
import fractions
import bisect
import collections
import itertools
import heapq
import string
import sys
import copy
from decimal import *
from collections import deque
sys.setrecursionlimit(10**7)
MOD = 10**9+7
INF = float('inf') #無限大
def gcd(a,b):return fractions.gcd(a,b) #最大公約数
def lcm(a,b):return (a*b) // fractions.gcd(a,b) #最小公倍数
def iin(): return int(sys.stdin.readline()) #整数読み込み
def ifn(): return float(sys.stdin.readline()) #浮動小数点読み込み
def isn(): return sys.stdin.readline().split() #文字列読み込み
def imn(): return map(int, sys.stdin.readline().split()) #整数map取得
def imnn(): return map(lambda x:int(x)-1, sys.stdin.readline().split()) #整数-1map取得
def fmn(): return map(float, sys.stdin.readline().split()) #浮動小数点map取得
def iln(): return list(map(int, sys.stdin.readline().split())) #整数リスト取得
def iln_s(): return sorted(iln()) # 昇順の整数リスト取得
def iln_r(): return sorted(iln(), reverse=True) # 降順の整数リスト取得
def fln(): return list(map(float, sys.stdin.readline().split())) # 浮動小数点リスト取得
def join(l, s=''): return s.join(l) #リストを文字列に変換
def perm(l, n): return itertools.permutations(l, n) # 順列取得
def perm_count(n, r): return math.factorial(n) // math.factorial(n-r) # 順列の総数
def comb(l, n): return itertools.combinations(l, n) # 組み合わせ取得
def comb_count(n, r): return math.factorial(n) // (math.factorial(n-r) * math.factorial(r)) #組み合わせの総数
def two_distance(a, b, c, d): return ((c-a)**2 + (d-b)**2)**.5 # 2点間の距離
def m_add(a,b): return (a+b) % MOD
def print_list(l): print(*l, sep='\n')
def Yes(): print('Yes')
def No(): print('No')
def YES(): print('YES')
def No(): print('No')

def sieves_of_e(n):
    is_prime = [True] * (n+1)
    is_prime[0] = False
    is_prime[1] = False
    for i in range(2, int(n**0.5)+1):
        if not is_prime[i]: continue
        for j in range(i * 2, n+1, i): is_prime[j] = False
    return is_prime


def prime_factorize(n):
    res = []
    for i in range(2, int(n**0.5)+1):
        if n % i != 0: continue
        ex = 0

        while (n % i == 0):
            ex += 1
            n //= i
        res.append((i, ex))
    if n != 1: res.append((n, 1))
    return res

N,P = imn()

pf = prime_factorize(P)

ans = 1
for p in pf:
    for i in range(p[1]//N):
        ans *= p[0]
print(ans)
```

### cluster 40: 1% of solutions | same approach? [ ]

`a:keys b:TypeError b:isinstance c:comprehension c:dict c:for c:nested_loop c:while f:collections.defaultdict m:collections`

```python
# s129207689
import collections
def main():
    N, P = (int(_) for _ in input().split())

    def bunkai_suru(n):
        ary = collections.defaultdict(int)
        p = 2
        while p * p <= n:
            while n%p == 0:
                n //= p
                ary[p] += 1
            p += 1
        if n != 1:
            ary[n] += 1
        return ary

    output = 1
    x = bunkai_suru(P)
    for p in x.keys():
        ex = x[p]//N
        output *= p ** ex
    print(output)
    return

if __name__ == '__main__':
    main()
```

```python
# s860163826
def getprime(n):
    if not isinstance(n, int):
        raise TypeError("Input int")
    prime = []
    # 約数はsqrt(N)まで調べればOK
    data = [i+1 for i in range(1,n)]
    while True:
        p = data[0]
        if p >= int(n**0.5):
            return prime+data
        prime.append(p)
        # pで割り切れないものだけを残す
        data = [d for d in data if d%p != 0]

from collections import defaultdict
def factorization(n):
    # n >= 1を想定
    factors = defaultdict(int)
    if n == 1:
        return {}
    if int(n**0.5) == 1:
        return {n:1} 
    primes = getprime(int(n**0.5))
    for prime in primes:
        while n % prime == 0:
            factors[prime] += 1
            n //= prime
    if n != 1:
        factors[n] += 1
    return factors
n,p = map(int, input().split())
if p == 1:
    print(1)
    exit()
ans = 1
d = factorization(p)
for k in d.keys():
    if d[k] >= n:
        ans *= (k**(d[k]//n))
print(ans)
```

### cluster 41: 0% of solutions | same approach? [ ]

`a:keys b:dict b:zip c:comprehension c:dict c:for c:nested_loop c:while f:math.sqrt m:math`

```python
# s997147218
import math
n, p = map(int ,input().split())
#引数　n, 返り値nまでの素数をリストで返す
def primes(n):
    is_prime = [True] * (n + 1)
    is_prime[0] = False
    is_prime[1] = False
    #根号
    for i in range(2, int(n**0.5) + 1):
        if not is_prime[i]:
            continue
        for j in range(i * 2, n + 1, i):
            is_prime[j] = False
    return [i for i in range(n + 1) if is_prime[i]]
ff = primes(int(math.sqrt(p) + 1))
ans = 1
factorized = dict(zip(ff, [0 for i in range(len(ff))]))
if n == 1:
    print(p)
    exit()
for i in factorized.keys():
    while p % i == 0:
        p /= i
        factorized[i] += 1
    
for i in factorized.keys():
    if factorized[i] >= n :
        ans *= i**(factorized[i] // n)
print(ans)
```

### cluster 42: 0% of solutions | same approach? [ ]

`a:keys b:reversed c:dict c:for c:nested_loop c:slice c:slice_step c:while f:collections.Counter m:collections`

```python
# s718249558
from collections import Counter

N,P=map(int,input().split())

if N == 1:
  print(P)
  exit()
  
if P == 1:
  print(1)
  exit()

def make_divisors(n):
    lower_divisors , upper_divisors = [], []
    i = 1
    while i*i <= n:
        if n % i == 0:
            lower_divisors.append(i)
            if i != n // i:
                upper_divisors.append(n//i)
        i += 1
    return lower_divisors, upper_divisors[::-1]

def factorize(n):
    out=[]
    i = 2
    while 1:
        if n%i==0:
            out.append(i)
            n //= i
        else:
            i += 1
        if n == 1:break
        if i > int(n**.5+3):
            out.append(n)
            break
    
    return out

F,_ = make_divisors(P)
C = Counter(factorize(P))
for f in reversed(F):
  if (P//f) % f == 0:
    c = Counter(factorize(f))
    ok=1
    for k in c.keys():
      if c[k]*N>C[k]:
        ok=0
        break
    if ok:
      print(f)
      exit()
```

### cluster 43: 0% of solutions | same approach? [ ]

`a:keys b:sorted c:dict c:for c:lambda c:nested_loop c:sort c:while f:collections.Counter m:collections`

```python
# s374523796
import sys
stdin = sys.stdin
 
sys.setrecursionlimit(10**5) 
 
def li(): return map(int, stdin.readline().split())
def li_(): return map(lambda x: int(x)-1, stdin.readline().split())
def lf(): return map(float, stdin.readline().split())
def ls(): return stdin.readline().split()
def ns(): return stdin.readline().rstrip()
def lc(): return list(ns())
def ni(): return int(stdin.readline())
def nf(): return float(stdin.readline())

from collections import Counter

def factorize(n: int):
    d = Counter()
    m= 2
    
    while m*m <= n:
        while n%m == 0:
            n //= m
            d[m] += 1
            
        m += 1
        
    if n > 1:
        d[n] += 1
        
    return d

n,p = li()

facs = factorize(p)

ans = 1
for k in sorted(facs.keys()):
    if facs[k] >= n:
        ans = ans * k**(facs[k]//n)
        
print(ans)
```

### cluster 44: 1% of solutions | same approach? [ ]

`a:keys c:dict c:for c:nested_loop c:while f:collections.Counter m:bisect m:collections m:copy m:functools m:heapq m:itertools m:math`

```python
# s706131094
import bisect,collections,copy,itertools,math,string
import sys
def I(): return int(sys.stdin.readline().rstrip())
def LI(): return list(map(int,sys.stdin.readline().rstrip().split()))
def S(): return sys.stdin.readline().rstrip()
def LS(): return list(sys.stdin.readline().rstrip().split())
def main():
    def prime_factor(n):
        lst = []
        while n%2 == 0:
            n //= 2
            lst.append(2)
        f = 3
        while f**2 <= n:
            if n%f == 0:
                n //= f
                lst.append(f)
            else:
                f += 2
        if n != 1:
            lst.append(n)
        return lst

    n, p = LI()
    count = collections.Counter(prime_factor(p))

    ans = 1

    for key in count.keys():
        ans *= key**(count[key]//n)

    print(ans)

main()
```

```python
# s281108123
from itertools import accumulate
import math
from collections import deque
from collections import defaultdict
from itertools import permutations
import heapq
import bisect
from collections import Counter
from itertools import*
from bisect import bisect_left,bisect_right
from copy import deepcopy
inf = 10**10
from functools import reduce

n,p = map(int,input().split())
ans = 1
def prime_decomposition(n):
  i = 2
  table = []
  while i * i <= n:
    while n % i == 0:
      n //= i
      table.append(i)
    i += 1
  if n > 1:
    table.append(n)
  return table
d = Counter(prime_decomposition(p))
for k in d.keys():
    if d[k] >= n:
        ans =ans*(k**(d[k]//n))
print(ans)
```

### cluster 45: 0% of solutions | same approach? [ ]

`a:most_common b:next c:bitwise c:dict c:for c:generator c:nested_loop c:while f:collections.Counter m:collections`

```python
# s042309721
#!/usr/bin/env python3
import sys
sys.setrecursionlimit(10000000)
INF = 1<<32


def solve(N: int, P: int):
    def primeFactorize(n: int):
        a = []
        while n % 2 == 0:
            a.append(2)
            n //= 2
        f = 3
        while f * f <= n:
            if n % f == 0:
                a.append(f)
                n //= f
            else:
                f += 2
        if n != 1:
            a.append(n)
        return a

    # print(primeFactorize(P))
    from collections import Counter
    c = Counter(primeFactorize(P))

    ans = 1
    for k, v in c.most_common():
        if v >= N:
            ans *= k**(v//N)


    print(ans)

    return



def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    P = int(next(tokens))  # type: int
    solve(N, P)

if __name__ == '__main__':
    main()
```

### cluster 46: 0% of solutions | same approach? [ ]

`a:most_common b:zip c:dict c:for c:nested_loop c:while f:collections.Counter m:collections`

```python
# s079458203
import collections

#nの素因数分解(O(n**0.5))
#-------------------------------------------------------------------------
def prime_factor(n):
    ass = []
    for i in range(2,int(n**0.5)+1):
        while n % i==0:
            ass.append(i)
            n = n//i
    if n != 1:
        ass.append(n)
    return ass
#-------------------------------------------------------------------------
# テスト
N, P  = map(int,input().split())
#print(prime_factor(P))

Prime = collections.Counter([1] + prime_factor(P))
values, counts = zip(*Prime.most_common())

#print("values = ", values)
#print("counts = ", counts)

ans = 1
for i in values:
    ans *= i**(Prime[i] // N)
print(ans)
```

### cluster 47: 0% of solutions | same approach? [ ]

`a:most_common c:comprehension c:dict c:for c:nested_loop c:while f:array.array f:collections.Counter f:math.ceil f:math.sqrt m:array m:collections m:math`

```python
# s569292842
#!/usr/bin/env python3


import array
import collections
import math


def sieve_of_eratosthenes(end, typecode="L"):
    assert end > 1
    is_prime = array.array("B", (True for i in range(end)))
    is_prime[0] = False
    is_prime[1] = False
    primes = array.array(typecode)
    for i in range(2, end):
        if is_prime[i]:
            primes.append(i)
            for j in range(2 * i, end, i):
                is_prime[j] = False
    return primes


def factorize_trial_division(n, typecode="Q"):
    factors = array.array(typecode)
    if n < 2:
        return factors
    for p in sieve_of_eratosthenes(math.ceil(math.sqrt(n)) + 1):
        if p * p > n:
            break
        while n % p == 0:
            factors.append(p)
            n //= p
    if n > 1:
        factors.append(n)
    return factors


def solve(n, p):
    factors_counter = collections.Counter(factorize_trial_division(p))
    res = 1
    for k, v in factors_counter.most_common():
        d = v // n
        if d == 0:
            break
        else:
            res *= k ** d
    return res


def main():
    n, p = (int(z) for z in input().split())
    print(solve(n, p))


if __name__ == "__main__":
    main()
```

### cluster 48: 0% of solutions | same approach? [ ]

`a:most_common c:dict c:while f:collections.Counter m:bisect m:collections m:copy m:heapq m:itertools m:math m:operator m:string m:time`

```python
# s201470602
from math import ceil,floor,comb,factorial,gcd,pow,sqrt,log2,cos,sin,tan,acos,asin,atan,degrees,radians,pi,inf
from itertools import accumulate,permutations,combinations,product,combinations_with_replacement
from collections import deque,defaultdict,Counter
from bisect import bisect_left,bisect_right
from operator import itemgetter
from heapq import heappop,heappush
from copy import deepcopy
from time import time
import string
import sys
sys.setrecursionlimit(10 ** 7)
def input() : return sys.stdin.readline().strip()
def INT()   : return int(input())
def MAP()   : return map(int,input().split())
def LIST()  : return list(MAP())

def prime_factorize(n):
    a = []
    while n % 2 == 0:
        a.append(2)
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            a.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        a.append(n)
    return a

n, p = MAP()
c = Counter(prime_factorize(p))

if len(c) == 0:
    ans = 1
else:
    i = 0
    ans = 1
    while c.most_common()[i][1] >= n:
        ans *= c.most_common()[i][0]**(c.most_common()[i][1]//n)
        if i != len(c) - 1:
            i += 1
        else:
            break
print(ans)
```

### cluster 49: 0% of solutions | same approach? [ ]

`a:sort b:pow c:for c:sort f:math.sqrt m:math`

```python
# s068565964
from math import sqrt


def Calc_Divisors(num):
    divisors = []
    for i in range(1, int(sqrt(num)) + 1):
        if num % i == 0:
            divisors.append(i)
            if i != num // i:
                divisors.append(num//i)
    divisors.sort()
    return divisors

if __name__ == "__main__":
    N, P = map(int, input().split())

    A = Calc_Divisors(P)

    ans = 1
    for i in A:
        tmp = P % (pow(i, N))
        if N > 40:
            print(ans)
            exit()
        if pow(i, N) > P:
            print(ans)
            exit()
        if tmp == 0:
            ans = i

    print(ans)
```

### cluster 50: 0% of solutions | same approach? [ ]

`a:sort b:round c:for c:slice c:slice_step c:sort`

```python
# s181414089
def make_divisors(n):
    divisors = []
    for i in range(1, int(n**0.5)+1):
        if n % i == 0:
            divisors.append(i)
            if i != n // i:
                divisors.append(n//i)

    divisors.sort()
    return divisors[::-1]

n,p=map(int,input().split())
divisors=make_divisors(p)
maxi=round(p**(1/n),10)

for i in divisors:
    if i<=maxi and p%i**n==0:
        print(i)
        exit()
```

### cluster 51: 0% of solutions | same approach? [ ]

`a:sort c:dict c:for c:nested_loop c:sort c:while f:collections.Counter m:collections`

```python
# s016240615
from collections import Counter

N, P = map(int, input().split())

def factorization(n):
    factor = []
    tmp = int(n ** 0.5) + 1
    for num in range(2,tmp):
        while n % num == 0:
            n //= num
            factor.append(num)
    factor.append(n)
    factor.sort()
    return factor

lP = factorization(P)
clP = Counter(lP)

ans = 1
for key in clP:
    if clP[key] >= N:
        ans *= key ** (clP[key] // N)
    # print(key, clP[key])

# print(N, lP)
print(ans)
```

### cluster 52: 0% of solutions | same approach? [ ]

`a:sort c:for c:nested_loop c:slice c:sort c:while f:math.floor f:math.sqrt m:math`

```python
# s383292007
from math import sqrt
from math import floor
n,p = map(int,input().split())
l = [p]
for i in range(2,floor(sqrt(p))+1):
    if p % i == 0:
        l.append(i)
        l.append(p//i)
l.sort()
s = [1]
i = 0
while p > 1:
    if p % l[i] == 0:
        s.append(l[i])
        p = p // l[i]
    else:
        i += 1
ans = 1
x = s[0]
y = 1
for i in s[1:]:
    if x == i:
        y += 1
    else:
        while y >= n:
            ans *= x
            y -= n
        x = i
        y = 1
while y >= n:
    ans *= x
    y -= n
print(ans)
```

### cluster 53: 0% of solutions | same approach? [ ]

`a:sort c:for c:sort c:while m:statistics`

```python
# s620396742
from statistics import mean, median,variance,stdev
# S = input()
#n = int(input())
N, P = map(int, input().split())
#a = list(map(int, input().split()))
# LR = [list(map(int, input().split())) for _ in range(M)]

def prime_factors(n):
    i = 2
    factors = []
    while i * i <= n:
        if n % i:
            i += 1
        else:
            n //= i
            factors.append(i)
    if n > 1:
        factors.append(n)
    return factors

ans = 1
innsuu = prime_factors(P)

innsuu.sort()

if (N == 1):
    print(P)
else:
    count = 1
    count_num = 0
    for i in innsuu:
        if (count_num == i):
            count += 1
        else:
            count_num = i
            count = 1

        if (count == N):
            ans *= count_num
            count = 1
            count_num = 0

    print(ans)
```

### cluster 54: 0% of solutions | same approach? [ ]

`b:dict c:dict c:for c:while`

```python
# s796084174
N,P=map(int,input().split())
D=dict()
k=2
Q=P
while(True):
    if k*k>P:
        break
    if Q%k==0:
        if k in D:
            D[k]+=1
        else:
            D[k]=1
        Q=Q//k
    else:
        k+=1
if Q in D:
    D[Q]+=1
else:
    D[Q]=1
ans=1
for p in D:
    ans=ans*(p**(D[p]//N))
print(ans)
```

### cluster 55: 1% of solutions | same approach? [ ]

`b:enumerate b:sorted c:for c:lambda c:nested_loop c:sort c:while`

```python
# s122989789
#!/usr/bin/env python
# coding: utf-8

# In[34]:


N,P = map(int, input().split())


# In[35]:


def factorization(n):
    arr = []
    temp = n
    for i in range(2, int(-(-n**0.5//1))+1):
        if temp%i==0:
            cnt=0
            while temp%i==0:
                cnt+=1
                temp //= i
            arr.append([i, cnt])

    if temp!=1:
        arr.append([temp, 1])

    if arr==[]:
        arr.append([n, 1])

    return arr


# In[37]:


mylist = factorization(P)
mylist = sorted(mylist, key=lambda x:x[1], reverse=True)
ans = 1
for i,item in enumerate(mylist):
    if item[1] >= N:
        ans *= item[0]**(item[1]//N)
    else:
        break
print(ans)


# In[ ]:
```

```python
# s290283647
n,p = map(int,input().split())
def factorization(n):
    arr = []
    temp = n
    for i in range(2, int(-(-n**0.5//1))+1):
        if temp%i==0:
            cnt=0
            while temp%i==0:
                cnt+=1
                temp //= i
            arr.append([i, cnt])

    if temp!=1:
        arr.append([temp, 1])

    if arr==[]:
        arr.append([n, 1])

    return arr

lst = factorization(p)
lst = sorted(lst,reverse=True,key=lambda x:x[1])
ans = 1
for i in lst:
  tmp=i[1]
  while tmp>=n:
      if tmp>=n:
        ans *= i[0]
        tmp -= n
      
print(ans)
```

### cluster 56: 0% of solutions | same approach? [ ]

`b:enumerate c:for c:lambda c:while`

```python
# s315749120
N,P=map(int,input().split())
Q=[0]*(10**6+1)

i=2

if N==1:
  print(P)
  exit()

while 1:
  if P==1 or i>=10**6:
    break
  if P%i==0:
    P//=i
    Q[i]+=1
    i=2
  else:
    i+=1
#print(Q[:20])
#print(list(map(lambda x: x//N,Q)))
Q=list(map(lambda x: x//N,Q))

ans=1
for i,q in enumerate(Q):
  if q:
    ans*=i**q
print(ans)
```

### cluster 57: 0% of solutions | same approach? [ ]

`b:max b:pow c:for c:maxmin f:numpy.sqrt m:numpy`

```python
# s051386104
from numpy import sqrt
N,P = map(int,input().split(" "))
lm = pow(P,1/N) + 0.5
if N == 1:
    print(P)
    exit(0)

ans = 1
for i in range(1,int(sqrt(P))+10):
    if P % i == 0:
        if i <= lm and P % pow(i,N) == 0:
            ans = max(i,ans)
        if (P//i) <= lm and P % pow((P//i),N) == 0:
            ans = max(P//i,ans)

print(ans)
```

### cluster 58: 1% of solutions | same approach? [ ]

`b:max c:comprehension c:for c:maxmin c:nested_loop c:while`

```python
# s092921422
N,P = map(int,input().split())
#素因数分解
def factorization(n):
    arr = []
    temp = n
    for i in range(2, int(-(-n**0.5//1))+1):
        if temp%i==0:
            cnt=0
            while temp%i==0:
                cnt+=1
                temp //= i
            arr.append([i, cnt])

    if temp!=1:
        arr.append([temp, 1])

    if arr==[]:
        arr.append([n, 1])

    return arr
X = factorization(P)
ans = 1
for i in X:
    ans *= max(1,i[0]**(i[1]//N))
print(ans)
```

```python
# s343360345
#template
def inputlist(): return [int(j) for j in input().split()]
#template
def factorization(n):
    arr = []
    temp = n
    for i in range(2, int(-(-n**0.5//1))+1):
        if temp%i==0:
            cnt=0
            while temp%i==0:
                cnt+=1
                temp //= i
            arr.append([i, cnt])

    if temp!=1:
        arr.append([temp, 1])

    if arr==[]:
        arr.append([n, 1])

    return arr
N,P = inputlist()
li = factorization(P)
ans = 1
n = len(li)
for i in range(n):
    k = li[i][1]
    ans *= max(1,li[i][0]**(k//N))
print(ans)
```

### cluster 59: 1% of solutions | same approach? [ ]

`b:max c:dict c:for c:maxmin c:nested_loop c:while f:collections.Counter f:math.sqrt m:collections m:math`

```python
# s140858725
n,p = map(int,input().split())
def prime_factorize(n):
    a = []
    while n % 2 == 0:
        a.append(2)
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            a.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        a.append(n)
    return a


a = prime_factorize(p)

from collections import Counter
c = Counter(a)

ans = 1
for i in c:
    ans *= max(1,i**(c[i]//n))

print(ans)
```

```python
# s426593940
import math
from collections import Counter

N, P = map(int, input().split())
primes = []
mx =int(math.sqrt(P)+2)
for i in range(2,mx):
  while P%i == 0:
      primes +=[i]
      P = P//i
if P>1: primes+=[P]

c = Counter(primes) 
ans = 1
for key in c:
  ans *= max(key** (c[key]//N),1)
print(ans)
```

### cluster 60: 1% of solutions | same approach? [ ]

`b:max c:for c:maxmin`

```python
# s242217802
n,p=map(int,input().split())
ans=[]
if n==1:
  print(p)
elif n>=40:
  print(1)
else:
  for i in range(int(p**(1/n))+1):
    if p%(i+1)**n==0:
      ans.append((i+1))
  print(max(ans))
```

```python
# s144080134
N, P = map(int, input().split())

if N == 1:
    print(P)
else:
    prime = [0] * (10**6+1)
    index = 2
    tmp = 0
    while P > 1 and index < 10**6+1:
        if P % index == 0:
            tmp += 1
            P //= index
            if P == 1:
                prime[index] = tmp
        else:
            prime[index] = tmp
            tmp = 0
            if index == 2:
                index += 1
            else:
                index += 2
    
    
    if prime[2] >= N:
        ans = 2 ** (prime[2]//N)
    else:
        ans = 1
    for i in range(3, 10**6+1, 2):
        ans *= max(1, i ** (prime[i]//N))
    
    print(ans)
```

### cluster 61: 0% of solutions | same approach? [ ]

`b:min c:for c:maxmin`

```python
# s986946887
n,p=map(int,input().split())
if n==1:
  print(p)
else:
  n=min(50,n)
  ans=1
  for i in range(2,int(p**0.5)+1):
    if i**n>p:
      break
    else:
      if p%(i**n)==0:
        ans=i
  print(ans)
```

### cluster 62: 0% of solutions | same approach? [ ]

`b:pow b:reversed c:for c:while f:math.sqrt m:math`

```python
# s829699445
from math import sqrt
N, P = map(int, input().split())
def prime_factorize(n):
    a = []
    N = n
    while n % 2 == 0:
        a.append(2)
        n //= 2
    f = 3
    while f * f <= N:
        if n % f == 0:
            a.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        a.append(n)
    return a

lis = prime_factorize(P)
#print(lis)
if N == 1:
    print(P)
    exit()

else:
    d = [0] * (10 ** 7)
    sq = sqrt(P) + 1
    for i in lis:
        if i < sq:
            d[i] += 1
    #print(d[:24])
    #print(d[103])
    lis2 = []
    for i in reversed(range(10 ** 6 + 5)):
        if d[i] >= N:
            val = d[i] // N
            lis2.append(pow(i,val))
    ans = 1
    for i in lis2:
        ans *= i
    print(ans)
```

### cluster 63: 0% of solutions | same approach? [ ]

`b:pow c:comprehension c:for`

```python
# s234909524
n, p = [int(i) for i in input().split()]
tmp = p**(1/n)
if tmp - int(tmp) > 0.999:
    max_x = int(tmp) + 1
else:
    max_x = int(tmp)
ans = 1
for i in range(max_x, 1, -1):
    if p % pow(i,n) == 0:
        ans = i
        break
print(ans)
```

### cluster 64: 0% of solutions | same approach? [ ]

`b:pow c:comprehension c:for c:nested_loop c:while`

```python
# s924444412
import sys
input = sys.stdin.buffer.readline

def main():
    N,P = map(int,input().split())
    
    is_prime = [True for i in range(int(P**(1/2))+1)]
    is_prime[0] = is_prime[1] = False
    
    for i in range(2,int(P**(1/2)+1)):
        if not is_prime[i]:
            continue
        j = 2*i
        while j<=int(P**(1/2)):
            is_prime[j] = False
            j += i

    ans = 1
    for i in range(1,int(P**(1/2)+1)):
        count = 0
        if is_prime[i]:
            while P%i == 0:
                count += 1
                P//=i
            z = pow(i,count//N)
            ans *= z
    
    z = pow(P,1//N)
    print(ans*z)
    
if __name__ == "__main__":
    main()
```

### cluster 65: 0% of solutions | same approach? [ ]

`b:pow c:dict c:for c:while`

```python
# s364458514
# Enter your code here. Read input from STDIN. Print output to STDOUT

def find(x):
    dic={}
    
    def fact(t):
        T=int(t**0.5)+1
        for i in range(2,T):
            if t%i==0:
                if i in dic:
                    dic[i]+=1
                else:
                    dic[i]=1
                return i
        if t in dic:
            dic[t]+=1
        else:
            dic[t]=1            
        return t

    while x>1:
        #print(x)
        x=int(x/fact(x))
        #print(x)
    return dic

def find_ans(N,P):
    dic=find(P)
    ans=1
    for x in dic:
        ans*=pow(x,dic[x]//N)
    return ans    

N,P=list(map(int,input().split(" ")))
print(find_ans(N,P))
```

### cluster 66: 0% of solutions | same approach? [ ]

`b:pow c:for`

```python
# s552845269
n, p = map(int, input().split())
if n == 1:
    print(p)
else:
    ans = 1
    for i in range(1, 10**6+1):
        if pow(i, n, 10**20) > p:
            break

        if p % pow(i, n, 10**20) == 0:
            ans = i
    print(ans)
```

### cluster 67: 0% of solutions | same approach? [ ]

`b:reversed b:round c:for m:math`

```python
# s546937447
import math
N, P = map(int, input().split())
p = P**(1/N)
ans = 1
flag=False
if N==1:
  print(P)
  exit(0)


divisors=[]

for i in range(2,round(P**(1/N))+1):
  if P%i==0:
    divisors.append(i)
for i in reversed(divisors):
    if P % (i ** N) == 0:
        ans = i
        break
print(ans)
```

### cluster 68: 0% of solutions | same approach? [ ]

`b:round c:dict c:for c:nested_loop c:while`

```python
# s293822693
N,P=map(int,input().split())
ans=1
pf={}
if N==1:
    print(P)
else:
    M=P
    for p in range(2,round(M**0.5)+1):
        pf[p]=0
        while P%p==0:
            P//=p
            pf[p]+=1
        if P==1:
            break
    for p in pf:
        if pf[p]>=N:
            ans*=p**(pf[p]//N)
    print(ans)
```

### cluster 69: 0% of solutions | same approach? [ ]

`b:round c:for c:nested_loop c:slice c:while`

```python
# s778257204
N, P = map(int, input().split())
if N == 1:
  print(P)
else:
  A, n = [], N
  while n != 0:
    A = [n%2] + A[:]
    n //= 2
  M = int(round(P ** (1/N)))
  g = 1
  for i in range(1, M+1):
    t = 1
    for j in range(len(A)):
      if A[j] == 1:
        t *= i
      if j != len(A) - 1:
        t *= t
    if P % t == 0:
      g = i
  print(g)
```

### cluster 70: 0% of solutions | same approach? [ ]

`b:set b:sorted c:dict c:for c:set c:sort c:while`

```python
# s243186202
n,p=map(int,input().split())
def prime_factors(n):
    i = 2
    factors = []
    while i * i <= n:
        if n % i:
            i += 1
        else:
            n //= i
            factors.append(i)
    if n > 1:
        factors.append(n)
    return factors
a=prime_factors(p)
dic={}
for x in a:
    if x in dic:
        dic[x]+=1
    else:
        dic[x]=1
a=sorted(set(a))
ans=1
for y in a:
    z=dic[y]//n
    if dic[y]>=n:
        ans*=y**z
print(ans)
```

### cluster 71: 0% of solutions | same approach? [ ]

`b:set c:dict c:for c:set c:while f:collections.Counter m:collections`

```python
# s314611514
N,P = map(int,input().split())

def prime_factorize(n):
    a = []
    while n % 2 == 0:
        a.append(2)
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            a.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        a.append(n)
    return a

import collections
A = prime_factorize(P)
B = collections.Counter(A)

ans = 1
for i in set(A):
    ans *= i**(B[i]//N)
print(ans)
```

### cluster 72: 0% of solutions | same approach? [ ]

`b:sorted c:for c:recursion c:sort`

```python
# s749655784
n, p = map(int, input().split())

def calc(p):
    for i in range(2, int(p ** 0.5) + 1):
        if p % i == 0:
            return calc(p // i) + [i]
    return [p]

prims = sorted(calc(p))
result = 1
now_target = -1
cnt = 0
for i in prims:
    if i != now_target:
        cnt = 1
        now_target = i
    else:
        cnt += 1
    if cnt >= n:
        now_target = -1
        result *= i
print(result)
```

### cluster 73: 0% of solutions | same approach? [ ]

`b:sorted c:for c:sort c:while f:math.floor m:math`

```python
# s067206735
import math
n, p = map(int, input().split())

def factorize(m):
    a = []
    while m % 2 == 0:
        a.append(2)
        m //= 2
    f = 3
    while f*f <= m:
        if m%f == 0:
            a.append(f)
            m //= f
        else:
            f += 2
    if m != 1:
        a.append(m)
    return sorted(a)


if n == 1:
    print(p)
elif p != 1:
    a = factorize(p)
    count, ans = 1, 1
    for i in range(len(a)-1):
        if a[i] == a[i+1]:
            count += 1
        else:
            ans *= a[i]**math.floor(count/n)
            count = 1
    if count != 1:
        ans *= a[-1]**math.floor(count/n)
    print(ans)
            
else:
    print(1)
```

### cluster 74: 0% of solutions | same approach? [ ]

`c:bitwise c:for c:lambda c:nested_loop c:while m:bisect m:collections m:fractions m:heapq m:math m:pprint`

```python
# s877164049
# input()
# int(input())
# map(int, input().split())
# list(map(int, input().split()))
# list(map(int, list(input()))) # スペースがない数字リストを読み込み
import math
import fractions
import sys
import bisect
import heapq  # 優先度付きキュー(最小値取り出し)
import collections
from collections import Counter
from collections import deque
import pprint

sr = lambda: input()
ir = lambda: int(sr())
lr = lambda: list(map(int, sr().split()))

"""nを素因数分解"""
"""2以上の整数n => [[素因数, 指数], ...]の2次元リスト"""
def factorization(n):
    arr = []
    temp = n
    if n == 1:
        return arr

    for i in range(2, int(-(-n**0.5//1))+1):
        if temp%i==0:
            cnt=0
            while temp%i==0:
                cnt+=1
                temp //= i
            arr.append([i, cnt])

    if temp!=1:
        arr.append([temp, 1])

    if arr==[]:
        arr.append([n, 1])

    return arr

# a^n
def power(a,n,mod):
    x = 1
    while n:
        if n & 1:
            x *= a % mod
        n >>= 1
        a *= a % mod
    return x % mod

# n*(n-1)*...*(l+1)*l
def kaijo(n, l, mod):
    if n == 0:
        return 1
    a = n
    tmp = n-1
    while(tmp >= l):
        a = a*tmp%mod
        tmp -= 1
    return a

inf = 10**18
mod = 10**9+7

n,p = lr()
f = factorization(p)
ans=1
for k,v in f:
    if v//n!=0:
        ans*=(k**(v//n))
print(ans)
```

### cluster 75: 0% of solutions | same approach? [ ]

`c:comprehension c:for`

```python
# s844548102
N, P = [int(_c) for _c in input().split(" ")]

if N == 1:
    print(P)
else:
    _max = 1
    M = int(P ** (1 / N) + 1.0 * 1e-9)
    for i in range(1, M + 1):
        if P % (i ** N) == 0:
            _max = i

    print(_max)
```

### cluster 76: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:nested_loop c:while f:math.sqrt m:collections m:enum m:functools m:itertools m:math`

```python
# s323009319
import functools
import itertools
import math
import sys
import collections
import enum


def primefac(x):
    fac = []
    for i in range(2, int(math.sqrt(x)) + 1 + 1):
        if x % i != 0:
            continue
        ex = 0
        while x % i == 0:
            ex += 1
            x = x // i
        fac.append((i, ex))

    if x != 1:
        fac.append((x, 1))
    return fac


if __name__ == "__main__":
    N, P = [int(x) for x in input().split(" ")]
    fac = primefac(P)

    def f(x, y):
        return x[0] * y[0]

    ans = 1
    for val, ex in fac:
        if ex >= N:
            ans *= val ** (ex // N)
    print(ans)
```

### cluster 77: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:nested_loop c:while f:numpy.log2 m:numpy`

```python
# s543137944
import numpy as np
N,P = map(int,input().split(' '))
#N=3
#P=24


def primes(n):
	f = [True]*(n+1)
	f[0] = False
	f[1] = False
	m = int(n**0.5+1)
	for i in range(2,m):
		if f[i]:
			for j in range(i*i,n+1, i):
				f[j] = False
	return f


if N == 1:
	print(P)
	exit()

thres = int(np.log2(P))+1
if N > thres:
	print(1)
	exit()

s = 1/N
sP=int(P**s)+1
f = primes(sP)
prime = [x for x in range(1,sP+1) if f[x]]

ans = 1
	
for p in prime:
	q = p**N
	if P < q:
		break
	if P % q == 0:
		ans*=p
		q*= p**N
		while(P % q == 0):
			ans*=p
			q*=p**N

print(ans)
```

### cluster 78: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:nested_loop c:while m:collections`

```python
# s662643615
import sys
from collections import Counter
n, p = [int(i) for i in sys.stdin.readline().split()]
def factorization(n):
    arr = []
    temp = n
    for i in range(2, int(-(-n**0.5//1))+1):
        if temp%i==0:
            cnt=0
            while temp%i==0:
                cnt+=1
                temp //= i
            arr.append([i, cnt])

    if temp!=1:
        arr.append([temp, 1])

    if arr==[]:
        arr.append([n, 1])

    return arr


facs = factorization(p)
res = 1
for k, v in facs:
    res *= k ** (v // n)
print(res)
```

### cluster 79: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:while f:itertools.groupby m:itertools`

```python
# s262987583
from sys import stdin
from itertools import groupby
n,p = [int(x) for x in stdin.readline().rstrip().split()]
def prime_factorize(n):
    a = []
    while n % 2 == 0:
        a.append(2)
        n //= 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            a.append(f)
            n //= f
        else:
            f += 2
    if n != 1:
        a.append(n)
    return a
li = prime_factorize(p)
lin = []
for key, value in groupby(li):
    lin.append((key,len(list(value))))
point = 1
for i in lin:
    if i[1] >= n:
        point *= i[0]**(i[1]//n)
print(point)
```

### cluster 80: 0% of solutions | same approach? [ ]

`c:comprehension c:while f:math.log m:array m:bisect m:collections m:copy m:fractions m:functools m:heapq m:itertools m:math m:random m:re m:string m:time`

```python
# s737850841
import math,string,itertools,fractions,heapq,collections,re,array,bisect,sys,random,time,copy,functools

sys.setrecursionlimit(10**7)
inf = 10**20
eps = 1.0 / 10**10
mod = 10**9+7
dd = [(-1,0),(0,1),(1,0),(0,-1)]
ddn = [(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1)]

def LI(): return [int(x) for x in sys.stdin.readline().split()]
def LI_(): return [int(x)-1 for x in sys.stdin.readline().split()]
def LF(): return [float(x) for x in sys.stdin.readline().split()]
def LS(): return sys.stdin.readline().split()
def I(): return int(sys.stdin.readline())
def F(): return float(sys.stdin.readline())
def S(): return input()
def pf(s): return print(s, flush=True)


def main():
    n,p = LI()
    if n == 1:
        return p
    if math.log(p) / math.log(2) < n - 1:
        return 1
    r = 1
    i = 2
    while 1:
        t = i**n
        if p < t:
            break
        if p % t == 0:
            r *= i
            p //= t
        elif i == 2:
            i += 1
        else:
            i += 2
    return r


print(main())
```

### cluster 81: 0% of solutions | same approach? [ ]

`c:dict c:for c:global c:nested_loop c:while`

```python
# s045829590
#import math
#import copy
#import sys
#import bisect
#input = sys.stdin.readline
mod=10**9+7
div={}
def div2(x): #素因数分解配列
    global div
    check=2
    while(x!=1 and check <= int(x**0.5)+2):
        while x%check==0:
            if check not in div:
                div[check]=1
            else:
                div[check]+=1
            x/=check
        check+=1
    if x != 1:
      div[x]=1
    return div

def main():
    # x,y = map(int,input().split())           x=1,y=2
    # a = input().split()                      a=['1','2','3',...,'n']
    # a = list(map(int,input().split()))       a=[1,2,3,4,5,...,n]
    # li = input().split('T')	              FFFTFTTFF => li=['FFF', 'F', '', 'FF']
    # 複数行の「1 2 3 4」型の入力を一配列に
    # x = sorted([list(map(int, input().split())) for _ in range(n)])
    # ソート x.sort(key=lambda y:y[1])
    # [chr(i) for i in range(97, 97+26)] 英語小文字リスト
    # [chr(i) for i in range(65, 65+26)] 英語大文字リスト atcoder
    # ord(c) chr(2) alphabet <=> number
    n,p = map(int,input().split())
    div2(p)
    ans=1
    for i in div:
        if div[i]>=n:
            ans*=i**(div[i]//n)
    print(int(ans))
main()
```

### cluster 82: 1% of solutions | same approach? [ ]

`c:dict c:for c:nested_loop c:while f:collections.defaultdict m:collections`

```python
# s110224134
from collections import defaultdict as dd
primes = dd(int)
n,p = map(int, input().split())
gcd = 1
for i in range(2,int(p**.5)+1):
  while p%i == 0:
    p //= i
    primes[i] += 1
if p > 1:
  primes[p] += 1
for fac in primes:
  gcd *= fac**(primes[fac]//n)
print(gcd)
```

```python
# s203359889
from collections import defaultdict

def factorize(N):
    p = 2
    PRIME = []
    while p * p <= N:
        if N % p == 0:
            N //= p
            PRIME.append(p)
        else:
            p += 1
    if N > 1:
        PRIME.append(N)
    return PRIME


n, p = map(int, input().split())

prime = factorize(p)
cnt = defaultdict(int)
for i in prime:
    cnt[i] += 1
ans = 1
for j in cnt:
    if cnt[j] >= n:
        ans *= j**(cnt[j]//n)
print(ans)
```

### cluster 83: 0% of solutions | same approach? [ ]

`c:dict c:for c:nested_loop c:while f:time.time m:time`

```python
# s186422174
import time

n,p = map(int,input().split())

if n >= 40 or p == 1:
    print("1")
elif n == 1:
    print(p)
else:
    s = 0
    fact = {}
    start = time.time()
    check = False
    while s == 0:
        for i in range(2,p+1):
            now = time.time()
            if now > start+1.9:
                s = 1
                check = True
                break
            if p%i == 0:
                p = p//i
                if p == 1:
                    s = 1
                if i not in fact:
                    fact[i] = 1
                else:
                    fact[i] += 1
                break
    ans = 1
    for i in fact:
        if fact[i] >= n:
            ans = ans*i**(fact[i]//n)
    print(ans)
```

### cluster 84: 0% of solutions | same approach? [ ]

`c:dict c:for c:recursion c:while`

```python
# s893139102
def so(x, i):
  if x % i == 0:
    return 1 + so(x // i, i)
  else:
    return 0

n, p = map(int, input().split())
soinsu = {}
i = 2
while i * i <= p:
  if so(p, i) != 0:
    soinsu[i] = so(p, i)
    p //= i ** so(p, i)
  i += 1
if p > i:
  soinsu[p] = 1
r = 1
for k in soinsu:
  r *= k ** (soinsu[k] // n)

print(r)
```

### cluster 85: 0% of solutions | same approach? [ ]

`c:for c:global c:recursion`

```python
# s736659041
N, P = map(int, input().split())
ans = 1
def main(n, p):
  if n == 1:
    return P
  global ans
  for i in range(2, int(p**(2/n))):
    t = i**n
    if p % t == 0:
      ans *= i
      return main(n, p//t)
  return ans

print(main(N, P))
```

### cluster 86: 1% of solutions | same approach? [ ]

`c:for c:lambda c:nested_loop c:ternary c:while m:collections m:heapq m:itertools m:math`

```python
# s887158861
#!/usr/bin/env python3
import sys, math, itertools, heapq, collections, bisect
input = lambda: sys.stdin.buffer.readline().rstrip().decode('utf-8')
sys.setrecursionlimit(10**8)
inf = float('inf')
ans = 1
count = 0

n,p=map(int,input().split())
def prime_factor(n):
    ass = []
    for i in range(2,int(n**0.5)+1):
        count=0
        while n % i==0:
            count+=1
            n = n//i
        if count!=0:
            ass.append((i,count))
    if n != 1:
        ass.append((n,1))
    return ass

P=prime_factor(p)
for pi,amount in P:
    ans*=pi**(amount//n)
    # print((amount//n),pi)
print(ans)
        
# print(P)
```

```python
# s465844221
ma = lambda :map(int,input().split())
lma = lambda :list(map(int,input().split()))
tma = lambda :tuple(map(int,input().split()))
ni = lambda:int(input())
yn = lambda fl:print("Yes") if fl else print("No")
import collections
import math
import itertools
import heapq as hq
ceil = math.ceil
n,p = ma()

def factorize(n):
    b = 2
    fct = [(1,1)]
    while b * b <= n:
        cnt =0
        while n % b == 0:
            n //= b
            cnt +=1
        if cnt >=1:
            fct.append((b,cnt))
        b = b + 1
    if n > 1:
        fct.append((n,1))
    return fct

fct = factorize(p)
tmp = 1
for num,cnt in fct:
    tmp*= num**(cnt//n)
print(tmp)
```

### cluster 87: 0% of solutions | same approach? [ ]

`c:for c:lambda c:nested_loop c:try c:while f:atexit.register f:sys.stdout.close m:atexit m:bisect m:collections m:math m:numpy`

```python
# s300755710
#      
import collections, atexit, math, sys, bisect 

sys.setrecursionlimit(1000000)
def getIntList():
    return list(map(int, input().split()))    

try :
    #raise ModuleNotFoundError
    import numpy
    def dprint(*args, **kwargs):
        #print(*args, **kwargs, file=sys.stderr)
        # in python 3.4 **kwargs is invalid???
        print(*args,  file=sys.stderr)
    dprint('debug mode')
except Exception:
    def dprint(*args, **kwargs):
        pass



inId = 0
outId = 0
if inId>0:
    dprint('use input', inId)
    sys.stdin = open('input'+ str(inId) + '.txt', 'r') #标准输出重定向至文件
if outId>0:
    dprint('use output', outId)
    sys.stdout = open('stdout'+ str(outId) + '.txt', 'w') #标准输出重定向至文件
    atexit.register(lambda :sys.stdout.close())     #idle 中不会执行 atexit
    
N, P = getIntList()
#print(N)
if N==1:
    print(P)
    sys.exit()
r = 1
for  t in range(2,1000003):
    if P%t!=0: continue
    c = 0
    while P%t==0:
        P//=t;
        c+=1
    r *= t ** (c//N)

print(r)
```

### cluster 88: 0% of solutions | same approach? [ ]

`c:for c:nested_loop`

```python
# s955071934
n, p = map(int, input().split())

if n == 1:
    print(p)
    exit()

ans = 1

for i in range(2, 1000001):
    x = 1
    for _ in range(n):
        x *= i
        if x > p:
            break
    if p % x == 0:
        ans = i
    if i == 2 and x > p:
        break

print(ans)
```

### cluster 89: 0% of solutions | same approach? [ ]

`c:for c:nested_loop c:slice c:slice_step c:while f:numpy.ones f:numpy.where m:numpy`

```python
# s458063583
# C
import numpy as np
N, P = map(int, input().split())

primes = np.ones(10**6)
primes[:2] = 0
for p in range(2, 10**3):
    if primes[p] == 1:
        primes[2*p::p] = 0

prim = np.where(primes == 1)[0]

if N == 1:
    res = P
    print(res)
else:
    res = 1
    for p in prim:
        k = 0
        while P % p == 0:
            k += 1
            P = P // p
        res *= p ** (k//N)
    print(res)
```

### cluster 90: 0% of solutions | same approach? [ ]

`c:for c:nested_loop c:ternary c:while f:copy.deepcopy m:copy m:math`

```python
# s699191246
from copy import deepcopy
from math import ceil
n, p = map(int, input().split())
ans = 1
q = deepcopy(p)
for i in range(2, int(p ** 0.5) + 2):
    cnt = 0
    while p % i == 0:
        p //= i
        cnt += 1
    if cnt > 0:
        ans *= i ** (cnt // n)

print(ans if p != q and n != 1 else q)
```

### cluster 91: 0% of solutions | same approach? [ ]

`c:for c:nested_loop c:while f:math.gcd f:math.sqrt m:bisect m:collections m:copy m:decimal m:functools m:itertools m:math m:re`

```python
# s881987530
import re
import sys
import math
import itertools
import bisect
from copy import copy
from collections import deque,Counter
from decimal import Decimal
import functools
def v(): return input()
def k(): return int(input())
def S(): return input().split()
def I(): return map(int,input().split())
def X(): return list(input())
def L(): return list(input().split())
def l(): return list(map(int,input().split()))
def lcm(a,b): return a*b//math.gcd(a,b)
sys.setrecursionlimit(10 ** 9)
mod = 10**9+7
cnt = 0
ans = 1
inf = float("inf")
al = "abcdefghijklmnopqrstuvwxyz"

def facto(n):
    arr = []
    temp = n
    for i in range(2, int(math.sqrt(n))+1):
        if temp%i==0:
            cnt = 0
            while temp%i==0:
                cnt +=1
                temp //= i
            arr.append([cnt, i])
    if temp != 1:
        arr.append([1, temp])
    
    if arr == []:
        arr.append([1, n])
    
    return arr

k, p=I()

for i in facto(p):
    if i[0] >= k:
        ans *= i[1]**(i[0]//k)

if k == 1:
    print(p)
elif p == 1:
    print(1)
else:
    print(ans)
```

### cluster 92: 0% of solutions | same approach? [ ]

`c:for c:nested_loop c:while f:math.log m:math`

```python
# s014692818
import sys
from math import log
def main():
    n, p = map(int, input().split())
    if n == 1:
        print(p)
    else:
        ans = 1
        if n > int(log(p, 2))+2:
            print("1")
            sys.exit()
        if p % (2**n) == 0:
            while p % (2**n) == 0:
                ans *= 2
                p //= (2**n)
        for i in range(3, 10**6+1, 2):
            while p % (i**n) == 0:
                ans *= i
                p //= (i**n)
        print(ans)

if __name__ == "__main__":
    main()
```

### cluster 93: 0% of solutions | same approach? [ ]

`c:for c:slice c:slice_step`

```python
# s474326745
n, p = map(int, input().split())
if n==1:
  print(p)
  exit()
elif p==1 or n>=60:
  print(1)
  exit()
for i in range(int(p**(1/n))+2)[::-1]:
  if p%(i**n)==0:
    print(i)
    exit()
```

### cluster 94: 0% of solutions | same approach? [ ]

`c:for f:bisect.bisect_right m:bisect`

```python
# s739122790
#CADDi2018 C
'''
問題
N個の自然数の積がPであるとき,それらの最大公約数としてありうるものの最大値を求めよ
ただしNとPはともに1以上10**12以下

考察:O(log(N))解法
公約数をgとするとPはg**Nで割り切れなければならない
よってPがg**Nで割り切れるようなgの最大値を求めればよい
gを1から順に試していくO(N)解法では間に合わない
そこでPを素因数分解し,Pの因数のうちN乗以上であるものを探す
10**12 = 2**39.8... なのでPの因数はたかだか39乗である
10**12 = 3**25.1...
10**12 = 4**19.9...
10**12 = 5**17.1...
10**12 = 6**15.4...
10**12 = 7**14.1...
10**12 = 8**13.2...
10**12 = 9**12.5...
N=1のときはg=P
N=2のときはg<=10**6
N=3のときはg<=10**4
N=4のときはg<=1000
N=5のときはg<=251
N=6のときはg<=100
N=7のときはg<=51
N=8のときはg<=31
N=9のときはg<=21
N=10のときはg<=15
N=11のときはg<=12
N>=12のときはg=1,2,3,4,5,6,7,8,9,10のいずれか
N>=13のときはg=1,2,3,4,5,6,7,8のいずれか
N>=14のときはg=1,2,3,4,5,6,7のいずれか
N>=15のときはg=1,2,3,4,5,6のいずれか
N>=16のときはg=1,2,3,4,5のいずれか
N>=18のときはg=1,2,3,4のいずれか
N>=20のときはg=1,2,3のいずれか
N>=26のときはg=1,2のいずれか
N>=40のときはg=1
'''
N,P=map(int,input().split())
if N==1:
	print(P)
elif N<=11:
	ans=[]
	magicnum=[10**6,10**4,1000,251,100,51,31,21,15,12][N-2]
	for g in range(1,magicnum+1):
		if g**N > P:
			break
		elif P%(g**N)==0:
			ans.append(g)
	print(ans[-1])
else:
	import bisect
	ans=[]
	magicnum=[12,13,14,15,16,18,20,26,40]
	maximum=10-bisect.bisect_right(magicnum,N)
	if maximum==9:
		maximum+=1
	for g in range(1,maximum+1):
		if P%(g**N)==0:
			ans.append(g)
	print(ans[-1])
```

### cluster 95: 1% of solutions | same approach? [ ]

`c:for f:math.ceil f:math.sqrt m:math`

```python
# s656797204
from math import ceil
N, P = map(int,input().split())
if N >= 40: print(1)
elif N == 1: print(P)  
else:
  ans = 1
  for i in range(1,ceil(P ** (1 / N))):
    if P % ((i + 1) ** N) == 0:
      ans = i + 1
  print(ans)
```

```python
# s257755220
from math import sqrt, ceil, log2
n, p = map(int, input().split())
if n == 1:
    print(p)
elif n >= 40:
    print(1)
else:
    ret = 1
    for i in range(2, ceil(sqrt(p)) + 1):
        if p % (i ** n) == 0:
            ret = i
    print(ret)
```

### cluster 96: 0% of solutions | same approach? [ ]

`c:for m:math`

```python
# s724338630
from math import*
n,p=map(int,input().split())
for i in range(int(p**(1/n)+(log2(p)>n)),0,-1):
  if p%i**n==0:exit(print(i))
```

## p03000 (299 solutions, 44 clusters)

### cluster 0: 60% of solutions | same approach? [ ]

`c:for`

```python
# s692154938
import sys

n, x = input().split()
n = int(n)
x = int(x)
l = input().split()
a = 0

for i in range(n):
  a += int(l[i])
  if a > x:
    print(i+1)
    sys.exit()
    
print(n+1)
```

```python
# s485856059
N, X = list(map(int, input().split()))
L = list(map(int, input().split()))
ret = 1
xi = 0
for li in L:
  xi += li
  if xi<=X:
    ret += 1
print(ret)
```

### cluster 1: 17% of solutions | same approach? [ ]

`c:comprehension c:for`

```python
# s996622487
a = input().split()
N, X = [int(num) for num in a]
L = input().split()
L = [int(num) for num in L]
D = []
d = 0
for i in range(N):
  d += L[i]
  if d <= X:
    D.append(d)  
print(len(D)+1)
```

```python
# s407471515
n,x = map(int,input().split())
l = [int(s) for s in input().split()]
ans = 1
height = 0
for i in range(n):
    height += l[i] 
    if height <= x:
        ans += 1
print(ans)
```

### cluster 2: 2% of solutions | same approach? [ ]

`c:while`

```python
# s060803731
n,x=input().split()
L = list(input().split())
d = 0
i = 0
while d <= int(x) and i<int(n):
    d+=int(L[i])
    i+=1
if d > int(x):
    print(i)
else:
    print(i+1)
```

```python
# s479798492
n,x=map(int,input().split())
a=list(input().split())
count=0
d=0
i=0

while d<=x:
    if i==0:
        d=0
        count=1
        i+=1
    elif count<=n+1 and i<n+1:
        d=d+int(a[i-1])
        if d<=x:
            count+=1
            i+=1
        else:
            break;
    else:  
        break;
print(count)
```

### cluster 3: 2% of solutions | same approach? [ ]

`b:sum c:for c:slice`

```python
# s923053669
N, X = map(int, input().split())
L = list(map(int, input().split()))

ans = 0

for i in range(N + 1):
    if sum(L[:i]) <= X:
        ans += 1
    else:
        break

print(ans)
```

```python
# s939597489
N,X = map(int,input().split())
L = list(map(int,input().split()))
ans = 1

for i in range(N):
    if sum(L[:i+1]) <= X:
        ans += 1
    else:
        break
    
print(ans)
```

### cluster 4: 1% of solutions | same approach? [ ]

`b:enumerate c:for`

```python
# s471369563
N, X = map(int, input().split())
L = list(map(int, input().split()))

d = 0
for i, l in enumerate(L):
  d += l
  if d > X:
    print(i+1)
    exit()
print(i+2)
```

```python
# s179015859
n,x = map(int,input().split())
L = list(map(int,input().split()))
cnt = 0
d = 0
for i,l in enumerate(L):
    if d +L[i]<=x:
        d += L[i]
    else:
        print(i+1);exit()
    
print(n+1)
```

### cluster 5: 2% of solutions | same approach? [ ]

`c:for f:itertools.accumulate m:itertools`

```python
# s781049996
from itertools import accumulate

N,X = [int(i) for i in input().split()]
L = [int(i) for i in input().split()]
L = [0] + L
L = list(accumulate(L))

ans = 0
for i in range(len(L)):
    if X < L[i]:
        ans = i
        print(ans)
        exit()

print(N+1)
```

```python
# s345468235
import sys
import itertools
def IL(): return map(int,sys.stdin.readline().rstrip().split())

def Main():
    n,x = IL()
    l = [0]+list(IL())
    l = list(itertools.accumulate(l))
    ans = 0
    for rep in l:
        if x<rep:   break
        ans += 1
    print(ans)
    return

if __name__=='__main__':
    Main()
```

### cluster 6: 1% of solutions | same approach? [ ]

`b:enumerate c:comprehension c:for`

```python
# s853011566
N, X = [int(x) for x in input().split(' ')]
L = [int(x) for x in input().split(' ')]

D = [0]
for i, l in enumerate(L):
  D.append(D[i] + L[i])

i = 0
for d in D:
  if d <= X:
    i = i + 1
    
print(i)
```

```python
# s750716504
n, x = map(int, input().split())
L = [l for l in map(int, input().split())]

dist = 0
num = 1

for (i, v) in enumerate(L):
  dist += v
  if dist <= x:
    num += 1
    continue
  else:
    break
    
print(num)
```

### cluster 7: 1% of solutions | same approach? [ ]

`b:filter c:for c:lambda`

```python
# s305398901
#!/usr/bin/env python
# -*- coding: utf-8 -*-

NX = input().split(' ')
N = int(NX[0])
X = int(NX[1])
L = map(int, input().split(' '))

LL = list()
LL.append(0)
n = 0
for l in L:
    n += l
    LL.append(n)

LL = list(filter(lambda x: x <= X, LL))
print(len(LL))
```

```python
# s303805763
n, x = list(map(int, input().split(" ")))
l_list = list(map(int, input().split(" ")))
points = [0]
p = 0
for l in l_list:
  p += l
  points.append(p)
result = list(filter(lambda i : i <= x, points))
print (len(result))
```

### cluster 8: 1% of solutions | same approach? [ ]

`b:sum c:comprehension c:for c:ternary`

```python
# s257893433
n, x = (int(x) for x in input().split())
l = list(map(int, input().split()))
d = 0
num = 0
for i in range(n + 1):
    d = 0 if i == 0 else d + l[i-1]

    if d <= x:
        num = num + 1

print(num)
```

```python
# s072127404
n,x = map(int, input().split())
l = list(map(int, input().split()))


d=[0]*(n+1)
for i in range(1,n+1):
  d[i] = d[i-1]+l[i-1]

tmp = [1 if di<=x else 0 for di in d]
ret=sum(tmp)

print(ret)
```

### cluster 9: 1% of solutions | same approach? [ ]

`c:comprehension c:while`

```python
# s301539516
N,X = (int(x) for x in input().split())
L = [int(x) for x in input().split()]
s = 0
i = 0
while (s <= X):
  if i >= N:
    print(N+1)
    quit()
  else:
    s = s + L[i]
    i = i + 1
print(i)
```

```python
# s869815390
def iread():
    return int(input())


def sread():
    return input()


def aread_int():
    tmp = input().split()
    ret = [int(i) for i in tmp]
    return ret


def aread_str():
    return input().split()

if __name__ == '__main__':
    n, x = map(int, input().split())
    l = aread_int()
    current = 0
    cnt = 0
    while cnt < n and current + l[cnt] <= x :
        current += l[cnt]
        cnt += 1
    
    print(cnt + 1)
```

### cluster 10: 1% of solutions | same approach? [ ]

`c:for c:ternary`

```python
# s956109565
# ABC130B - Bounding
n, x = list(map(int, input().rstrip().split()))
lst = list(map(int, input().rstrip().split()))
cur, ans = 0, 0
for i in lst:
    if cur <= x:
        ans += 1
    cur += i
print(ans + 1 if cur <= x else ans)
```

```python
# s952221562
N,X = map(int,input().split())
L = list(map(int,input().split()))

x_ball = 0
out_flg = 0

for t in range(N):
    x_ball += L[t]
    if x_ball > X:
        out_flg = 1
        break

print(t+1 if out_flg == 1 else t+2)
```

### cluster 11: 0% of solutions | same approach? [ ]

`a:count c:comprehension c:for`

```python
# s122928931
import sys
sys.setrecursionlimit(100000)

def intinput(): return map(int,sys.stdin.readline().split())

n,x=intinput()
l=list(intinput())
d=[0]
for i in range(n):
    d.append(d[i]+l[i])
print([d[i]<=x for i in range(n+1)].count(True))
```

### cluster 12: 0% of solutions | same approach? [ ]

`a:cumsum f:bisect.bisect_right f:numpy.array m:bisect m:numpy`

```python
# s665993262
import numpy as np
import bisect

N, X = map(int, input().split())
L = list(map(int,input().split()))

L_cumsum = np.array(L).cumsum()
ans = 1 + bisect.bisect_right(L_cumsum, X)

print(ans)
```

### cluster 13: 0% of solutions | same approach? [ ]

`a:format c:comprehension c:for`

```python
# s102783317
N, X = map(int, input().split())
distance = [int(x) for x in input().split()]
from0 = 0
ans = 1
for i in range(N):
    if from0 + distance[i] <= X:
        ans += 1
    from0 += distance[i]

print("{}".format(ans))
```

### cluster 14: 0% of solutions | same approach? [ ]

`a:insert c:for`

```python
# s999788039
def resolve():
    (N, X) = list(map(int, input().split(" ")))
    Ls = list(map(int, input().split(" ")))
    cur = 0
    cnt = 0
    Ls.insert(0, 0)
    for l in Ls:
        cur += l
        if cur > X:
            print(cnt)
            break
        cnt += 1

    else:
        print(cnt)

    

if '__main__' == __name__:
    resolve()
```

### cluster 15: 0% of solutions | same approach? [ ]

`a:pop c:comprehension c:for c:while`

```python
# s596156811
N,X = [int(i) for i in input().split()]
W = []
for j in input().split():
    W.append(j)

count = 1
Sum = 0
while Sum <= X and count < N + 2:
    if count < N + 1:
        Sum += int(W.pop(0))
    count += 1
print(count-1)
```

### cluster 16: 0% of solutions | same approach? [ ]

`a:pop c:while`

```python
# s408036012
n,Xmax=map(int,input().split())
L=list(map(int,input().split()))
x=0
count=1
while x+L[0]<=Xmax:
  count+=1
  x+=L.pop(0)
  if len(L)==0:
    break
print(count)
```

### cluster 17: 0% of solutions | same approach? [ ]

`a:sort b:max c:for c:maxmin c:sort f:itertools.accumulate m:itertools`

```python
# s368638178
import itertools 
n,x = list(map(int,input().split()))
l = list(map(int,input().split()))
k = list(itertools.accumulate(l))
k.append(0)
k.sort()
ii = 0
for i in k:
    if(i<=x):
        ii+=1
        continue
    else:
        break
print(max(1,ii))
```

### cluster 18: 0% of solutions | same approach? [ ]

`a:values c:dict c:for f:collections.defaultdict m:collections`

```python
# s230878757
from collections import defaultdict


def mapt(fn, *args):
    return tuple(map(fn, *args))


def Input():
    return mapt(int, input().split(" "))


def main():
    n, x = Input()
    l = Input()
    d = defaultdict(int)
    d[0] = 0
    ans = 0

    for i in range(1, n+1):
        d[i] = d[i-1] + l[i-1]

    for i in d.values():
        if i <= x: ans += 1

    print(ans)

main()
```

### cluster 19: 1% of solutions | same approach? [ ]

`b:enumerate b:next c:comprehension c:for c:generator c:nested_loop`

```python
# s267179290
#!/usr/bin/env python3
import sys


def solve(N: int, X: int, L: "List[int]"):
    d = 0
    ret = 1
    for l in L:
        d += l
        if d <= X:
            ret += 1
    print(ret)
    return


def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    X = int(next(tokens))  # type: int
    L = [ int(next(tokens)) for _ in range(N) ]  # type: "List[int]"
    solve(N, X, L)

if __name__ == '__main__':
    main()
```

```python
# s354849008
#!/usr/bin/env python3
import sys


def solve(N: int, X: int, L: "List[int]"):
    x = 0
    pos = [0]
    for i,l in enumerate(L):
        x += l
        pos.append(x)

    for i,p in enumerate(pos):
        if p > X:
            print(i)
            return
    print(N+1)





# Generated by 1.1.4 https://github.com/kyuridenamida/atcoder-tools  (tips: You use the default template now. You can remove this line by using your custom template)
def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    X = int(next(tokens))  # type: int
    L = [ int(next(tokens)) for _ in range(N) ]  # type: "List[int]"
    solve(N, X, L)

if __name__ == '__main__':
    main()
```

### cluster 20: 0% of solutions | same approach? [ ]

`b:enumerate b:sum c:for`

```python
# s003645503
n, x = map(int, input().split())
l = list(map(int, input().split()))

if sum(l) <= x:
    print(n+1)
    exit()

len = 0
for ind, ll in enumerate(l):
    len += ll
    if len > x:
        print(ind + 1)
        exit()
```

### cluster 21: 0% of solutions | same approach? [ ]

`b:enumerate c:comprehension c:for f:numpy.array f:numpy.sum m:numpy`

```python
# s006339975
import numpy as np

N,X = (int(i) for i in input().split())  
L = [int(i) for i in input().split()]
 
D=[0]
for i,Li in enumerate(L):
  D.append(D[-1]+Li)
D=np.array(D)
print(np.sum(D<=X))
```

### cluster 22: 0% of solutions | same approach? [ ]

`b:min c:for c:maxmin`

```python
# s332192491
n,x=map(int,input().split());c=0
for i in input().split():
  x-=int(i);c+=1
  if x<=0:c+=(x==0);break
  c+=(c==n)
print(min(n+1,c))
```

### cluster 23: 0% of solutions | same approach? [ ]

`b:pow c:comprehension c:for c:while f:fractions.gcd f:math.factorial m:copy m:fractions m:math m:numpy`

```python
# s732980174
import math
import fractions
import copy
import numpy as np
def j(q):
    if q==1: print("POSSIBLE")
    elif q == 0:print("IMPOSSIBLE")
    exit(0)
rem = pow(10,9)+7
"""
def ct(x,y):
    if (x>y):print("+")
    elif (x<y): print("-")
    else: print("?")
"""

def ip():
    return int(input())
def iprow():
    return [int(i) for i in input().split()]
def printrow(a):
    for i in a:
        print(i)
def combinations(n,r):
    if n<r:return 0
    return math.factorial(n) // (math.factorial(n - r) * math.factorial(r))
def permutations(n,r):
    if n<r:return 0
    return math.factorial(n) // math.factorial(n - r)
def lcm(x, y):
    return (x * y) // fractions.gcd(x, y)

#n = ip()                                     #入力整数1つ
x,y= (int(i) for i in input().split())       #入力整数横2つ以上
#a = [int(i) for i in input().split()]        #入力整数配列
#a = input()                                  #入力文字列
#a = input().split()                          #入力文字配列
#n = ip()                      #入力セット(整数改行あり)(1/2)
#a=[ip() for i in range(m)]    #入力セット(整数改行あり)(2/2)
#a=[input() for i in range(n)]    #入力セット(整数改行あり)(2/2)
#jの変数はしようできないので注意
#a.pop(0)は10^5あるときTLEしやすい!注意!抜くなら逆ソート!

a = iprow()

dp = [0]
for i in range(1,x+1):
    dp.append(dp[i-1]+a[i-1])
s = 0
while dp[s] <= y and s<=x-1 :s+=1
if s == x and dp[s]<=y :s+=1
print(s)
```

### cluster 24: 0% of solutions | same approach? [ ]

`b:sum c:comprehension c:slice`

```python
# s340353217
def LI(): return list(map(int, input().split()))

n, x = LI()
l = LI()

s = [sum(l[0:i]) for i in range(n+1)]
count = sum([x >= i for i in s])

print(count)
```

### cluster 25: 1% of solutions | same approach? [ ]

`b:sum c:comprehension f:itertools.accumulate m:itertools`

```python
# s285325034
from itertools import accumulate
n,x = map(int, input().split())
a = [0] + list(map(int, input().split()))
print(len([i for i in accumulate(a) if i < x+1]))
```

```python
# s097996483
"""
author : halo2halo
date : 9, Jan, 2020
"""

import sys

# import numpy as np
import itertools

read = sys.stdin.buffer.read
readline = sys.stdin.buffer.readline
readlines = sys.stdin.buffer.readlines
sys.setrecursionlimit(10 ** 7)

N, X, *L = map(int, read().split())

Lcum = itertools.accumulate(L)

answer = sum(i <= X for i in Lcum)
print(answer + 1)
```

### cluster 26: 0% of solutions | same approach? [ ]

`b:sum c:for`

```python
# s725404121
N,X=map(int,input().split())
A=list(map(int,input().split()))
D=0
cnt=1
if sum(A)<= X:
  print(N+1)
  exit()
else:
  for i in range(X+1):
    D+=A[i]
    if D <= X:
      cnt+=1
    else:
      print(cnt)
      exit()
```

### cluster 27: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:recursion`

```python
# s881294475
# -*- coding: utf-8 -*-
N,X = [int(i) for i in input().split()]
L = list(map(int, input().split()))

def D(i):
        if i == 0:
                return 0
        return D(i - 1)+ L[i - 1]

ans = 0
for i in range(N + 1):
    if D(i) <= X:
        ans += 1
print(ans)
```

### cluster 28: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:slice`

```python
# s096044182
N, X  = map(int, input().split())
L = [0]+[int(i) for i in input().split()]
D = [0, 0]
for i in range(2, N+2):
    D.append(D[i-1] + L[i-1])

ans = 0
for i in D[1:]:
    if i <= X:
        ans += 1

print(ans)
```

### cluster 29: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:try m:copy m:functools m:itertools m:re m:string`

```python
# s906656200
# -*- coding: utf-8 -*-
import sys;
import string;
sys.setrecursionlimit(20000) # 再起呼び出しの最大数をセット

import copy
import itertools

from functools import lru_cache
#@lru_cache(maxsize = None)

PPP = 1000000007

# 整数の入力
#n = int(input())

# スペース区切りの整数の入力
#a = [int(x) for x in input().split()]
n, x = map(int, input().split())
#print("sp", n, k, file=sys.stderr)
#p, q, r = map(int, input().split())
l = [int(x) for x in input().split()]

# 改行区切りの整数の入力
#a = []
#for x in range(n):
#  a.append(int(input()))
#  a.append([int(x) for x in input().split()])
#p = [int(x) for x in input().split()]
#a.sort()
#print(l, file=sys.stderr)

# 文字列の入力
#s = input()

# 出力
#print("{} {}".format(a+b+c, s))
#a.sort()
#print(set(a), file=sys.stderr)
#print(len(set(a)))

#cache = dict()

import re

def doit():
  p = 0
  res = 1
  for lx in l:
    p += lx
    if x < p:
      break
    res += 1
  
  return res

#print(doit([0] * 4))
#doit(s)
try:
  print(doit())
except Exception as e:
  print("e", e, file=sys.stderr)
```

### cluster 30: 1% of solutions | same approach? [ ]

`c:comprehension c:for f:bisect.bisect_right m:bisect`

```python
# s957595368
import bisect
n, x = map(int, input().split())
l = [int(i) for i in input().split()]
a = [0]
a.append(l[0])
for i in range(0, n - 1):
    a.append(a[i+1] + l[i+1])
ans = bisect.bisect_right(a, x)
print(ans)
```

```python
# s600702766
import bisect
N, X = map(int, input().split())
L = list(map(int, input().split()))
H = [0]

for i in range(N):
    H.append(H[-1]+L[i])

print(bisect.bisect_right(H, X))
```

### cluster 31: 0% of solutions | same approach? [ ]

`c:comprehension c:for f:logging.basicConfig f:logging.disable f:logging.info m:logging`

```python
# s825944588
import logging

logging.basicConfig(level=logging.INFO, format="%(message)s")
logging.disable(logging.CRITICAL)

N, X  = (int(x) for x in input().split())
L = list(int(x) for x in input().split())

logging.info(L)

length = 0
counter = 1

for i in L:
    length += i
    if length <= X:
        counter += 1
    
print(counter)
```

### cluster 32: 1% of solutions | same approach? [ ]

`c:comprehension c:for f:numpy.array m:numpy`

```python
# s895354495
import numpy as np
 
N,X = [int(v) for v in input().rstrip('\n').split()]
distance = np.array([int(v) for v in input().rstrip('\n').split()])

count = 1
pos = 0
 
for n in range(N):
  pos += distance[n]
  if pos <= X :
    count += 1 
 
print(count)
```

```python
# s117331956
import numpy as np

A = input()
B = input()

N,X = map(int,A.split())
L = np.array(list(map(int, B.strip().split())))

L_sum = 0
jump = 1

for i in range(N):
  L_sum += L[i]
  if(L_sum>X):
    jump += 0
  else:
    jump += 1

print(jump)
```

### cluster 33: 0% of solutions | same approach? [ ]

`c:comprehension c:for m:collections`

```python
# s747478646
import sys
from collections import Counter, deque, defaultdict

# from itertools import accumulate, permutations, combinations, takewhile, compress, cycle
# from functools import reduce
# from math import ceil, floor, log10, log2, factorial

sys.setrecursionlimit(1000000)
MOD = 10 ** 9 + 7

# N = int(input())
# A = [int(x) for x in input().split()]
# V = [[0] * 100 for _ in range(100)]
# A = [int(input()) for _ in range(N)]

N, X = [int(x) for x in input().split()]
L = [int(x) for x in input().split()]

cnt = 0
d = 0
for i in range(N):
    if d <= X:
        cnt += 1
    d = d + L[i]

if d <= X:
    cnt += 1

print(cnt)
```

### cluster 34: 0% of solutions | same approach? [ ]

`c:for c:lambda`

```python
# s490918045
import sys
input = lambda: sys.stdin.readline().rstrip()

def main():
    n, x = map(int, input().split())
    l = list(map(int, input().split()))
    ans = 0
    cumsum = [0] * (n + 1)
    for i in range(len(l)):
        cumsum[i+1] = cumsum[i] + l[i]
    for i in cumsum:
        if i <= x:
            ans += 1
        else:
            break
    print(ans)
    
if __name__ == '__main__':
    main()
```

### cluster 35: 0% of solutions | same approach? [ ]

`c:for c:slice`

```python
# s339941318
def cumsum(xs):
    result = [0,xs[0]]
    for x in xs[1:]:
        result.append(result[-1] + x)
    return result
a,b=map(int,input().split())
c=list(map(int,input().split()))
n=cumsum(c)
ans=[]
for i in range(len(n)):
    if n[i]<=b:
        ans.append(n[i])
print(len(ans))
```

### cluster 36: 0% of solutions | same approach? [ ]

`c:for c:while`

```python
# s444186658
N, X = map(int, input().split())
L = list(map(int, input().split()))

lenL = 0

for i in range(len(L)):
    lenL += L[i]
    i += 1

if lenL <= X:
    print(N+1)
else:
    j = 1
    sumL = L[0]

    while sumL <= X:
        sumL += L[j]
        j += 1
    print(j)
```

### cluster 37: 0% of solutions | same approach? [ ]

`c:for f:bisect.bisect m:bisect`

```python
# s350368141
# -*- coding: utf-8 -*-


def main():
    from bisect import bisect

    n, x = map(int, input().split())
    ls = list(map(int, input().split()))
    dist = [0]

    for i in range(1, n + 1):
        dist.append(dist[i - 1] + ls[i - 1])

    print(bisect(dist, x))


if __name__ == '__main__':
    main()
```

### cluster 38: 0% of solutions | same approach? [ ]

`c:for f:numpy.array f:numpy.count_nonzero m:numpy`

```python
# s790854256
import numpy as np
n,x=map(int,input().split())
l = list(map(int,input().split()))
y = [0]
for i in range(n):
  y.append(y[i]+l[i])
y = np.array(y)
print(np.count_nonzero(y<=x))
```

### cluster 39: 0% of solutions | same approach? [ ]

`c:for f:sys.gettrace`

```python
# s420482822
def input_from_console():
    n, x = map(int, input().split())
    l_list = list(map(int, input().split()))
    return n, x, l_list


def solve(n, x, l_list):
    result = 0
    position = 0
    for i in range(n):
        if position > x:
            return result
        result +=1
        position += l_list[i]
    if position > x:
        return result 
    else:
        return result + 1



def main():
    n, x, l_list = input_from_console()
    print(solve(n, x, l_list))


if __name__ == "__main__":
    import sys

    if sys.gettrace():  # Check if the python interpreter is in debug mode or not.
        check_cases()
    else:
        main()
```

### cluster 40: 0% of solutions | same approach? [ ]

`c:for m:collections m:fractions m:itertools m:math`

```python
# s747152783
import math
import collections
import fractions
import itertools

def solve():
    n, x = map(int, input().split())
    l = list(map(int, input().split()))
    d = 0
    ans = 1
    for i in range(n):
        d = d + l[i]
        if d > x:
            break
        ans += 1
    print(ans)
    return 0

if __name__ == "__main__":
    solve()
```

### cluster 41: 0% of solutions | same approach? [ ]

`c:lambda c:while`

```python
# s182859065
N, X = list(map(lambda a: int(a), input().split(" ")))
L = list(map(lambda b: int(b), input().split(" ")))

i = 0
s = 0
while(s <= X and i < len(L)):
  s += L[i]
  i += 1

if s <= X:
  i += 1

print(i)
```

### cluster 42: 0% of solutions | same approach? [ ]

`c:while m:copy m:functools m:heapq m:itertools m:math`

```python
# s457486617
import sys
import heapq, math
from itertools import zip_longest, permutations, combinations, combinations_with_replacement
from itertools import accumulate, dropwhile, takewhile, groupby
from functools import lru_cache
from copy import deepcopy

N, X = map(int, input().split())
A = list(map(int, input().split()))

D = 0
cnt = 0
while D <= X and cnt <= N:
    if cnt != N:
        D += A[cnt]
    cnt += 1

print(cnt)
```

### cluster 43: 0% of solutions | same approach? [ ]

`f:bisect.bisect f:itertools.accumulate m:bisect m:itertools`

```python
# s023156626
from itertools import accumulate
from bisect import bisect
n,x = map(int,input().split())

L = list(map(int,input().split()))

D = [0]+list(accumulate(L))
i = bisect(D, x)
print(i)
```

## p03964 (295 solutions, 48 clusters)

### cluster 0: 56% of solutions | same approach? [ ]

`b:max c:for c:maxmin`

```python
# s564434424
N = int( input())
bridge, blue = map( int, input().split())
for _ in range(N-1):
    t, a = map( int, input().split())
    k = max((bridge+t-1)//t, (blue+a-1)//a)
    bridge, blue = k*t, k*a
print( bridge + blue)
```

```python
# s517856008
n=int(input())
A=[1,1]
for i in range(n):
  t,a=map(int,input().split())
  tt=(A[0]+t-1)//t
  aa=(A[1]+a-1)//a
  A[0]=max(tt,aa)*t
  A[1]=max(tt,aa)*a
print(A[0]+A[1])
```

### cluster 1: 8% of solutions | same approach? [ ]

`b:max c:comprehension c:for c:maxmin m:math`

```python
# s242872299
import math
n = int(input())
c_t = 0
c_a = 0
for i in range(n):
    t, a = [int(x) for x in input().split(" ")]
    #print(min(c_t / t, c_a / a))
    init = int(max(c_t // t, c_a // a, 1))
    for j in range(init,10**18):
        if t*j >= c_t and a*j >= c_a:
            c_t = t*j
            c_a = a*j
            #print("->" + str(j))
            break
print(c_t + c_a)
```

```python
# s616391656
import math
from decimal import *

n = int(input())
l = [[int(i) for i in input().split()] for j in range(n)]

def newT(t, ratio):
    if t[0] <= ratio[0] and t[1] <= ratio[1]:
        return ratio
    else:
        #切り上げ (x+p-1)//p
        c = max((t[0]+ratio[0]-1)//ratio[0], (t[1]+ratio[1]-1)//ratio[1])
        return [i*c for i in ratio]

to = l[0]
for li in l[1:]:
    to = newT(to, li)

print(to[0]+to[1])
```

### cluster 2: 4% of solutions | same approach? [ ]

`c:for`

```python
# s039305156
n=int(input())
a,b=map(int,input().split())
for i in range(n-1):
    c,d=map(int,input().split())
    if a<=c and b<=d:
        a,b=c,d
    elif c<a and b<=d:
        a,b=c*(-(-a//c)),d*(-(-a//c))
    elif a<=c and d<b:
        a,b=c*(-(-b//d)),d*(-(-b//d))
    elif c<a and d<b:
        if -(-a//c) > -(-(b//d)):
            a,b=c*(-(-a//c)),d*(-(-a//c))
        elif -(a//c) < -(-(b//d)):
            a,b=c*(-(-b//d)),d*(-(-b//d))
print(a+b)
```

```python
# s149157965
N = int(input())
T =[0]*N
A =[0]*N
Cnt=[1]*N
Cnt_pre =1
for i in range(N):
	T[i],A[i] = map(int,input().split())

for i in range(1,N):
	Cnt_pre = Cnt[i-1]
	if T[i]<T[i-1]*Cnt_pre:
		if (T[i-1]*Cnt_pre)%T[i]==0:
			Cnt[i] = (T[i-1]*Cnt_pre)//T[i]
		else:Cnt[i]= (T[i-1]*Cnt_pre)//T[i] + 1
	if A[i]*Cnt[i]<A[i-1]*Cnt_pre:
		if (A[i-1]*Cnt_pre)%A[i]==0:
			Cnt[i]=(A[i-1]*Cnt_pre)//A[i]
		else:Cnt[i]=(A[i-1]*Cnt_pre)//A[i]+1
print(Cnt[N-1]*(T[N-1]+A[N-1]))
```

### cluster 3: 4% of solutions | same approach? [ ]

`b:max c:for c:maxmin c:nested_loop c:while`

```python
# s250315883
n = int(input())
ans = 0
max_t = 0
max_a = 0
for _ in range(n):
    t, a = map(int, input().split())
    x = max(max_t//t, max_a//a, 1)
    while 1:
        if max_t <= t*x and max_a <= a*x:
            max_t = t * x
            max_a = a * x
            break
        else:
            x += 1
print(max_t + max_a)
```

```python
# s620435339
n=int(input())
sumt=1
suma=1
for i in range(n):
    t,a=map(int,input().split())
    check=0
    k=int(max(sumt//t,suma//a))
    while check==0:
        if sumt<=t*k and suma<=a*k:
            check+=1
            sumt=t*k
            suma=a*k
        k+=1
print(sumt+suma)
```

### cluster 4: 5% of solutions | same approach? [ ]

`b:max c:for c:maxmin f:fractions.Fraction f:math.ceil m:fractions m:math`

```python
# s406785714
from math import ceil
from fractions import Fraction
n = int(input())

t = 1
a = 1

for i in range(n):
    ti, ai = map(int, input().split())
    si = ceil(max(Fraction(t,ti),Fraction(a,ai)))
    t = ti*si
    a = ai*si

print(a+t)
```

```python
# s111259969
import math
from fractions import Fraction
n = int(input())
# t0, a0 = map(int, input().split())
anst = 1
ansa = 1
for _ in range(n):
    ti, ai = map(int, input().split())
    anst = ti * math.ceil(max(Fraction(anst, ti), Fraction(ansa, ai)))
    ansa = ai * math.ceil(max(Fraction(anst, ti), Fraction(ansa, ai)))
    # p
    # if math.ceil(anst/ti) < math.ceil(ansa/ai):
    #     # if math.ceil(anst/ti)*ai >= ansa:
    #     #     anst = ti * math.ceil(anst/ti)
    #     #     ansa = ai * math.ceil(anst/ti)
    #     # else:
    #     ansa = ai * math.ceil(ansa/ai)
    #     anst = ti * math.ceil(ansa/ai)
    # else:
    #     # if math.ceil(ansa/ai)*ti >= anst:
    #     #     ansa = ai * math.ceil(ansa/ai)
    #     #     anst = ti * math.ceil(ansa/ai)
    #     # else:
    #     ansa = ai * math.ceil(anst/ti)
    #     anst = ti * math.ceil(anst/ti)
    # # print("anst", anst,"ansa = ", ansa)
        
print(int(anst + ansa))
```

### cluster 5: 3% of solutions | same approach? [ ]

`b:max b:sum c:comprehension c:for c:maxmin`

```python
# s420444344
N=int(input())
TA=[list(map(int, input().split())) for i in range(N)]

nums=TA[0]

def f(points, rate):
  if points[0]%rate[0]>0:
    a=1
  else:
    a=0
  if points[1]%rate[1]>0:
    b=1
  else:
    b=0
    
  tmp=max(points[0]//rate[0]+a, points[1]//rate[1]+b)
  return [rate[0]*tmp, rate[1]*tmp]

for i in range(1, N):
  nums=f(nums, TA[i])
  
print(sum(nums))
```

```python
# s299288568
import sys
n=int(input())
l=[[int(i) for i in l.split()] for l in sys.stdin]
for i in range(n-1):
  if l[i]==l[i+1]:
    continue
  x=max((l[i][0]+l[i+1][0]-1)//l[i+1][0],(l[i][1]+l[i+1][1]-1)//l[i+1][1])
  l[i+1][0]*=x
  l[i+1][1]*=x
print(sum(l[-1]))
```

### cluster 6: 1% of solutions | same approach? [ ]

`b:max c:comprehension c:for c:maxmin c:slice`

```python
# s220572172
n = int(input())
ls = [list(map(int, input().split())) for _ in range(n)]
x, y = ls[0]
for a, b in ls[1:]:
    if a == b == 1:
        x = y = max(x, y)
    else:
        switch = a < b
        if switch:
            a, b = b, a
            x, y = y, x
        xx = (x + a - 1) // a * a
        yy = b * xx // a
        if yy > y:
            x = xx
            y = yy
        else:
            y = (y + b - 1) // b * b
            x = a * y // b
        if switch:
            x, y = y, x
print(x + y)
```

```python
# s796145597
n=int(input())
TA=[list(map(int,input().split())) for _ in range(n)]

nowt,nowa=TA[0]
for t,a in TA[1:]:
  c=max(-(-nowt//t),-(-nowa//a))
  nowt,nowa=c*t,c*a
print(nowt+nowa)
```

### cluster 7: 2% of solutions | same approach? [ ]

`b:max c:comprehension c:for c:maxmin f:decimal.Decimal f:math.ceil m:decimal m:math`

```python
# s245702021
# coding: utf-8
import math
from decimal import Decimal

N = int(input())

votes = []

for _ in range(N):
    votes.append([Decimal(n) for n in input().split()])

befa = 1
befb = 1

for a, b in votes:
    kakeru = Decimal(max(math.ceil(befa / a), math.ceil(befb / b)))
    befa = a * kakeru
    befb = b * kakeru

print(int(befa)+int(befb))
```

```python
# s623576324
import math
from decimal import Decimal

N = int(input())
T, A = [Decimal(x) for x in input().split()]

for i in range(1,N):
        T2, A2 = [Decimal(x) for x in input().split()]
        n = Decimal(max(math.ceil(T/T2),math.ceil(A/A2)))
        T = T2 * n
        A = A2 * n

print(T+A)
```

### cluster 8: 1% of solutions | same approach? [ ]

`c:for c:nested_loop c:while`

```python
# s746128495
n=int(input())
t0,a0=1,1
for i in range(n):
  t,a=map(int,input().split())
  if t0/a0>t/a:
    while t0%t != 0:
      t0+=1
    a0=t0*a//t
  elif t0/a0<t/a:
    while a0%a != 0:
      a0+=1
    t0=a0*t//a
print(t0+a0)
```

```python
# s432525862
N = int(input())
A = list()
T = list()

for i in range(N):
    x, y = map(int, input().split())
    A.append(x)
    T.append(y)

x = T[0]
y = A[0]

for i in range(1, N):
    k1 = T[i] - x
    k2 = A[i] - y
    if k1 == 0 and k2 == 0:
        continue

    l = 0
    r = 1000000000000000000
    mid = 0
    t1 = k1
    t2 = k2
    while r - l > 1:
        mid = (r + l) // 2
        k1 = T[i] * mid - x
        k2 = A[i] * mid - y
        if k1 == 0 and k2 == 0:
            t1 = 0
            t2 = 0
            break
        if k1 >= 0 and k2 >= 0:
            t1 = k1
            t2 = k2
            r = mid
        else:
            l = mid
    x += t1
    y += t2
    # print("%d %d" % (x, y))

print(x + y)
```

### cluster 9: 1% of solutions | same approach? [ ]

`b:max c:comprehension c:for c:maxmin c:nested_loop`

```python
# s175521500
from sys import stdin

n = int(stdin.readline())

m = 10 ** 18 + 7


t_votes, a_votes = (int(x) for x in stdin.readline().split())

p_t, p_a = t_votes, a_votes

for _ in range(n-1):
    t, a = (int(x) for x in stdin.readline().split())
    if (t, a) == (p_t, p_a):
        continue
    for i in range(max(t_votes // t, a_votes // a) - 1, m):
        t_v, a_v = t * i, a * i
        if t_v >= t_votes and a_v >= a_votes:
            break
    t_votes, a_votes = t_v, a_v
    p_t, p_a = t, a

print(t_votes + a_votes)
```

```python
# s554173304
n = int(input())
t = []
a = []

for i in range(0, n):
    ti, ai = [int(_) for _ in input().split()]
    t.append(ti)
    a.append(ai)

newest_t = t[0]
newest_a = a[0]

for i in range(0, n):
    div_t = newest_t // t[i]
    div_a = newest_a // a[i]

    for j in range(max(div_t, div_a)-1, max(div_t, div_a)+2):
        if j * t[i] >= newest_t and j * a[i] >= newest_a:
            newest_t = j * t[i]
            newest_a = j * a[i]
            break

print(newest_t + newest_a)
```

### cluster 10: 1% of solutions | same approach? [ ]

`b:max c:comprehension c:for c:maxmin c:ternary`

```python
# s180268047
def ceil(a, b):
    return a//b+(1 if a % b else 0)


n = int(input())
x, y = 1, 1
for _ in range(n):
    t, a = [int(i) for i in input().split()]
    k = max(ceil(x, t), ceil(y, a))
    x, y = t * k, a * k
print(x+y)
```

```python
# s049508373
N = int(input())
L = [list(map(int, input().split())) for _ in range(N)]

tmp1 = 1
tmp2 = 1

for l in L:
    i = max(1, tmp1//l[0] if tmp1%l[0] == 0 else tmp1//l[0] + 1, tmp2//l[1] if tmp2%l[1] == 0 else tmp2//l[1] + 1)
    tmp1 = i * l[0] 
    tmp2 = i * l[1] 
            
print(tmp1 + tmp2)
```

### cluster 11: 1% of solutions | same approach? [ ]

`b:min c:for c:maxmin m:math`

```python
# s545667148
import math
n = int(input())
T = [0]*n
A = [0]*n
Tvote = [0]*n
Avote = [0]*n

for i in range(n):
    T[i], A[i] = map(int,input().split())

for k in range(n):
    if k == 0:
        Tvote[k] = T[k]
        Avote[k] = A[k]
    else:
        '''
        j = math.ceil(max(Tvote[k-1]/T[k],Avote[k-1]/A[k]))
        print(Tvote[k-1]/T[k])
        print(Avote[k-1]/A[k])
        print(max(Tvote[k-1]/T[k],Avote[k-1]/A[k]))
        print(j)
        print(Avote[k-1], A[k]*j)
        print(bool(Avote[k-1]<A[k]*j))
        print(bool(j>Avote[k-1]/A[k]))
        '''
        j = int(min(Tvote[k-1]//(-T[k]),Avote[k-1]//(-A[k])))*-1
        #普通に割り算やると誤差で死ぬ（floatがむずい。）
        # // は整数の除算で常に負の無限大方向に丸められる
        #一度も float になることがないはずなので、正しい計算結果が出る
        #https://paiza.hatenablog.com/entry/2017/08/01/Python3%E3%81%A7%E5%B7%A8%E5%A4%A7%E3%81%AA%E6%B5%AE%E5%8B%95%E5%B0%8F%E6%95%B0%E8%A8%88%E7%AE%97%E3%81%AE%E7%B5%90%E6%9E%9C%E3%81%8C%E5%A4%89%E3%81%A0%E3%81%A3%E3%81%9F%E3%81%AE%E3%81%A7%E7%90%86
        #正の無限大方向に丸めたいので-1かけてから計算して（丸めて）あとで-1かける。その際Av/AとTv/Tの比較も逆をとるのに注意
#        j = 1
#        while Tvote[k-1]>j*T[k] or Avote[k-1]>j*A[k]:
#            j += 1
#これは投票数が多すぎるのでTLE
        Tvote[k] = j*T[k]
        Avote[k] = j*A[k]
#    print("---input:{}:{}--vote{}:{}--diff{}".format(T[k],A[k],Tvote[k],Avote[k],bool(T[k]/A[k]==Tvote[k]/Avote[k])))   

#print("---Tvote:{}".format(Tvote))
#print("---Avote:{}".format(Avote))
#print('hoge')
#for i in range(n):
#    print(Tvote[i],Avote[i])
print(Tvote[n-1]+Avote[n-1])
```

```python
# s539119520
import math
n = int(input())
ans = 0
t_1, a_1 = map(int, input().split())
pret = t_1
prea = a_1
for x in range(n - 1):
    t, a = map(int, input().split())
    m = -min(-pret//t,-prea//a)
    pret = m * t
    prea = m * a
print(pret + prea)
```

### cluster 12: 1% of solutions | same approach? [ ]

`c:comprehension c:for`

```python
# s689497684
import sys

def read():
	return tuple([int(d) for d in sys.stdin.readline().rstrip().split(" ")])

N, = read()

cur_T = 1
cur_A = 1

for i in range(N):
	T, A = read()

	current = cur_T + cur_A
	sum = T + A

	mult1 = (current + sum - 1) // sum
	mult2 = (cur_T + T - 1) // T
	mult3 = (cur_A + A - 1) // A

	mult = mult1
	if mult2 > mult: mult = mult2
	if mult3 > mult: mult = mult3

	cur_T = T * mult
	cur_A = A * mult

print(cur_T + cur_A)
```

```python
# s012216784
def main():
    N = int(input())
    TA = [[int(_) for _ in input().split()] for __ in range(N)]
    x, y = TA[0] #初期値
    for i in range(1, N):
        T, A = TA[i]
        if x%T != 0:
            x += T - x%T
        if A * x // T < y:
            if y%A != 0:
                y += A - y%A
            x = T * y // A
        else:
            y = A * x // T
    print(x+y)
    return

if __name__ == '__main__':
    main()
```

### cluster 13: 0% of solutions | same approach? [ ]

`a:__next__ b:max c:for c:generator c:lambda c:maxmin f:clipboard.get m:clipboard`

```python
# s582988057
import sys

input_methods=['clipboard','file','key']
using_method=0
input_method=input_methods[using_method]

IN=lambda : map(int, input().split())
mod=1000000007

#+++++

def ww(a,b):
	return (a+b-1)//b

def main():
	n = int(input())
	a, t = IN()
	for _ in range(n-1):
		ap, tp = IN()
		aa=ww(a,ap)
		ta=ww(t,tp)
		rr=max(aa,ta)
		a,t=ap*rr, tp*rr
	return a+t
	
	
	
	
#+++++
isTest=False

def pa(v):
	if isTest:
		print(v)
		
def input_clipboard():
	import clipboard
	input_text=clipboard.get()
	input_l=input_text.splitlines()
	for l in input_l:
		yield l

if __name__ == "__main__":
	if sys.platform =='ios':
		if input_method==input_methods[0]:
			ic=input_clipboard()
			input = lambda : ic.__next__()
		elif input_method==input_methods[1]:
			sys.stdin=open('inputFile.txt')
		else:
			pass
		isTest=True
	else:
		pass
		#input = sys.stdin.readline
			
	ret = main()
	if ret is not None:
		print(ret)
```

### cluster 14: 0% of solutions | same approach? [ ]

`a:assertEqual a:assertIO b:max c:class c:comprehension c:for c:maxmin c:slice f:io.StringIO f:sys.stdout.read f:sys.stdout.seek m:io m:unittest`

```python
# s692546344
#
# abc046 c
#

import sys
from io import StringIO
import unittest


class TestClass(unittest.TestCase):
    def assertIO(self, input, output):
        stdout, stdin = sys.stdout, sys.stdin
        sys.stdout, sys.stdin = StringIO(), StringIO(input)
        resolve()
        sys.stdout.seek(0)
        out = sys.stdout.read()[:-1]
        sys.stdout, sys.stdin = stdout, stdin
        self.assertEqual(out, output)

    def test_入力例_1(self):
        input = """3
2 3
1 1
3 2"""
        output = """10"""
        self.assertIO(input, output)

    def test_入力例_2(self):
        input = """4
1 1
1 1
1 5
1 100"""
        output = """101"""
        self.assertIO(input, output)

    def test_入力例_3(self):
        input = """5
3 10
48 17
31 199
231 23
3 2"""
        output = """6930"""
        self.assertIO(input, output)


def resolve():
    N = int(input())
    R = [list(map(int, input().split())) for _ in range(N)]

    t = R[0][0]
    a = R[0][1]
    for i in range(1, N):
        n = max((t+R[i][0]-1)//R[i][0], (a+R[i][1]-1)//R[i][1])
        t = n*R[i][0]
        a = n*R[i][1]

    print(t+a)


if __name__ == "__main__":
    # unittest.main()
    resolve()
```

### cluster 15: 0% of solutions | same approach? [ ]

`a:get a:items a:join b:bin b:enumerate b:id b:max b:min b:repr c:class c:comprehension c:dict c:for c:global c:maxmin c:nested_loop c:recursion c:slice c:ternary c:while f:inspect.currentframe m:array m:collections m:inspect m:itertools m:math`

```python
# s512659746
import sys
import math
import collections
import itertools
import array
import inspect

# Set max recursion limit
sys.setrecursionlimit(1000000)


# Debug output
def chkprint(*args):
    names = {
        id(v): k
        for k, v in inspect.currentframe().f_back.f_locals.items()
    }
    print(', '.join(
        names.get(id(arg), '???') + ' = ' + repr(arg) for arg in args))


# Binary converter
def to_bin(x):
    return bin(x)[2:]


def li_input():
    return [int(_) for _ in input().split()]


def gcd(n, m):
    if n % m == 0:
        return m
    else:
        return gcd(m, n % m)


def gcd_list(L):
    v = L[0]

    for i in range(1, len(L)):
        v = gcd(v, L[i])

    return v


def lcm(n, m):
    return (n * m) // gcd(n, m)


def lcm_list(L):
    v = L[0]

    for i in range(1, len(L)):
        v = lcm(v, L[i])

    return v


# Width First Search (+ Distance)
def wfs_d(D, N, K):
    """
    D: 隣接行列(距離付き)
    N: ノード数
    K: 始点ノード
    """

    dfk = [-1] * (N + 1)
    dfk[K] = 0

    cps = [(K, 0)]
    r = [False] * (N + 1)
    r[K] = True
    while len(cps) != 0:
        n_cps = []
        for cp, cd in cps:
            for i, dfcp in enumerate(D[cp]):
                if dfcp != -1 and not r[i]:
                    dfk[i] = cd + dfcp
                    n_cps.append((i, cd + dfcp))
                    r[i] = True

        cps = n_cps[:]

    return dfk


# Depth First Search (+Distance)
def dfs_d(v, pre, dist):
    """
    v:  現在のノード
    pre: １つ前のノード
    dist: 現在の距離

    以下は別途用意する
    D: 隣接リスト(行列ではない)
    D_dfs_d: dfs_d関数で用いる，始点ノードから見た距離リスト
    """

    global D
    global D_dfs_d

    D_dfs_d[v] = dist

    for next_v, d in D[v]:
        if next_v != pre:
            dfs_d(next_v, v, dist + d)

    return


def sigma(N):
    ans = 0
    for i in range(1, N + 1):
        ans += i
    return ans


class Combination:
    def __init__(self, n, mod):

        g1 = [1, 1]
        g2 = [1, 1]
        inverse = [0, 1]
        for i in range(2, n + 1):
            g1.append((g1[-1] * i) % mod)
            inverse.append((-inverse[mod % i] * (mod // i)) % mod)
            g2.append((g2[-1] * inverse[-1]) % mod)
        self.MOD = mod
        self.N = n
        self.g1 = g1
        self.g2 = g2
        self.inverse = inverse

    def __call__(self, n, r):
        if (r < 0 or r > n):
            return 0
        r = min(r, n - r)
        return self.g1[n] * self.g2[r] * self.g2[n - r] % self.MOD


# --------------------------------------------

dp = None


def main():
    N = int(input())
    D = [li_input() for _ in range(N)]

    t, a = 1, 1

    # t = t_rate * x
    # a = a_rate * x
    for t_rate, a_rate in D:
        x = t // t_rate if t % t_rate == 0 else t // t_rate + 1
        y = a // a_rate if a % a_rate == 0 else a // a_rate + 1

        t = t_rate * max(x, y)
        a = a_rate * max(x, y)

    print(a + t)


main()
```

### cluster 16: 0% of solutions | same approach? [ ]

`a:pop a:quantize b:max c:comprehension c:for c:maxmin f:decimal.Decimal m:decimal`

```python
# s252800909
from decimal import Decimal, ROUND_CEILING

n = int(input())
ta_array = [[int(x) for x in input().split()] for y in range(n)]
res = 1
prev_t, prev_a = ta_array.pop(0)
for t, a in ta_array:
    res_a = Decimal(prev_a*res/a).quantize(Decimal(0.0), rounding=ROUND_CEILING)
    res_t = Decimal(prev_t*res/t).quantize(Decimal(0.0), rounding=ROUND_CEILING)
    res = max(res_a, res_t)
    prev_t = t
    prev_a = a
print(prev_t*res+prev_a*res)
```

### cluster 17: 0% of solutions | same approach? [ ]

`a:pop c:comprehension c:for`

```python
# s846252450
N = int(input())
TA = [[int(_) for _ in input().split()] for _ in range(N)]
x, y = TA.pop(0)
for ta in TA:
    if ta[1] * x - ta[0] * y < 0:
        y = ta[1] * (1 + (y - 1) // ta[1])
        x = y * ta[0] // ta[1]
    elif ta[1] * x - ta[0] * y > 0:
        x = ta[0] * (1 + (x - 1) // ta[0])
        y = x * ta[1] // ta[0]
print(x + y)
```

### cluster 18: 1% of solutions | same approach? [ ]

`a:replace b:max c:comprehension c:for c:maxmin m:bisect m:collections m:copy m:heapq m:itertools m:math`

```python
# s591793860
#coding: utf-8
import math
import heapq
import bisect
import numpy as np
from collections import Counter, deque
import itertools
#from scipy.misc import comb

N = int(input())
L = [list(map(int, input().split())) for i in range(N)]

A, B = 1, 1
for x,y in L:
    n = max(0-(-A//x), 0-(-B//y))
    A, B = n*x, n*y

print(A+B)
```

```python
# s233824774
#
# 　　  ⋀_⋀　 
#　　  (･ω･)  
# .／ Ｕ ∽ Ｕ＼
#  │＊　合　＊│
#  │＊　格　＊│ 
#  │＊　祈　＊│ 
#  │＊　願　＊│ 
#  │＊　　　＊│ 
#      ￣
#
import sys
sys.setrecursionlimit(10**6)
input=sys.stdin.readline
from math import floor,ceil,sqrt,factorial,log #log2ないｙｐ
from heapq import heappop, heappush, heappushpop
from collections import Counter,defaultdict,deque
from itertools import accumulate,permutations,combinations,product,combinations_with_replacement
from bisect import bisect_left,bisect_right
from copy import deepcopy
inf=float('inf')
mod = 10**9+7
def pprint(*A): 
    for a in A:     print(*a,sep='\n')
def INT_(n): return int(n)-1
def MI(): return map(int,input().split())
def MF(): return map(float, input().split())
def MI_(): return map(INT_,input().split())
def LI(): return list(MI())
def LI_(): return [int(x) - 1 for x in input().split()]
def LF(): return list(MF())
def LIN(n:int): return [I() for _ in range(n)]
def LLIN(n: int): return [LI() for _ in range(n)]
def LLIN_(n: int): return [LI_() for _ in range(n)]
def LLI(): return [list(map(int, l.split() )) for l in input()]
def I(): return int(input())
def F(): return float(input())
def ST(): return input().replace('\n', '')
def main():
    N=I()
    TA=LLIN(N)
    C=1
    D=1
    for t,a in TA:
        n = max((C+t-1)//t , (D+a-1)//a)
        # n = (max(int(ceil(C/t)),int(ceil(D/a))))
        C,D = n*t,n*a
    ans = C+D
    print(int(ans))
if __name__ == '__main__':
    main()
```

### cluster 19: 0% of solutions | same approach? [ ]

`a:reshape b:max c:comprehension c:for c:maxmin f:numpy.frombuffer f:numpy.fromstring m:bisect m:collections m:decimal m:functools m:itertools m:math m:numpy m:random m:re`

```python
# s376264991
import sys
import numpy as np
import random
import math
from decimal import Decimal
import itertools
import re
import bisect
from collections import deque, Counter
from functools import lru_cache

sys.setrecursionlimit(10**9)
INF = 10**13
def LI(): return list(map(int, sys.stdin.buffer.readline().split()))
def I(): return int(sys.stdin.buffer.readline())
def LS(): return sys.stdin.buffer.readline().rstrip().decode('utf-8').split()
def S(): return sys.stdin.buffer.readline().rstrip().decode('utf-8')
def IR(n): return [I() for i in range(n)]
def LIR(n): return [LI() for i in range(n)]
def SR(n): return [S() for i in range(n)]
def LSR(n): return [LS() for i in range(n)]
def SRL(n): return [list(S()) for i in range(n)]
def MSRL(n): return [[int(j) for j in list(S())] for i in range(n)]
def SERIES(n): return np.fromstring(sys.stdin.buffer.read(), dtype=np.int32, sep=' ')
def GRID(h,w): return np.fromstring(sys.stdin.buffer.read(), dtype=np.int32, sep=' ').reshape(h,-1)[:,:w]
def GRIDfromString(h,w): return np.frombuffer(sys.stdin.buffer.read(), 'S1').reshape(h,-1)[:,:w]
MOD = 1000000007

def main():
	n = I()
	x, y = 1, 1
	for _ in range(n):
		t, a = LI()
		m = max((x+t-1)//t,(y+a-1)//a)
		x, y = m*t, m*a
	print(x+y)


if __name__ == '__main__':
    main()
```

### cluster 20: 0% of solutions | same approach? [ ]

`b:bool c:comprehension c:for`

```python
# s758527454
n = int(input())
info = [list(map(int,input().split())) for i in range(n)]

cnt_l = info[0][0]
cnt_r = info[0][1]
#print(cnt_l,cnt_r)
for i in range(1,n):
  tmpcnt_l = info[i][0]
  tmpcnt_r = info[i][1]
  
  if cnt_l > tmpcnt_l and cnt_l/tmpcnt_l >= cnt_r/tmpcnt_r:
    cnt_l = (cnt_l//tmpcnt_l+int(bool(cnt_l%tmpcnt_l))) * tmpcnt_l
    cnt_r = (cnt_l//tmpcnt_l+int(bool(cnt_l%tmpcnt_l))) * tmpcnt_r
  elif cnt_r > tmpcnt_r and cnt_l/tmpcnt_l <= cnt_r/tmpcnt_r:
    cnt_l = (cnt_r//tmpcnt_r+int(bool(cnt_r%tmpcnt_r))) * tmpcnt_l
    cnt_r = (cnt_r//tmpcnt_r+int(bool(cnt_r%tmpcnt_r))) * tmpcnt_r
  else:
    cnt_l = tmpcnt_l
    cnt_r = tmpcnt_r
#  print(cnt_l,cnt_r)
print(cnt_l+cnt_r)
```

### cluster 21: 0% of solutions | same approach? [ ]

`b:exec`

```python
# s393399413
t=a=1;exec('u,b=map(int,input().split());x=0-min(-t//u,-a//b);t,a=u*x,b*x;'*int(input()));print(t+a)
```

### cluster 22: 0% of solutions | same approach? [ ]

`b:iter b:max b:next b:type c:comprehension c:for c:maxmin c:recursion c:slice f:decimal.Decimal f:math.ceil m:bisect m:collections m:decimal m:math m:operator`

```python
# s180041963
import sys
from math import factorial, ceil, floor
from bisect import bisect_right as bsr
from operator import itemgetter as ig
from collections import defaultdict as dd
from collections import deque

# お約束
args = None
INF = float("inf")
MOD = int(1e9 + 7)
def input(*ps):
    if type(ps[0]) is list:
        return [input(*ps[0][:-1]) for _ in range(ps[0][-1])]
    elif len(ps) == 1:
        return ps[0](next(args))
    else:
        return [p(next(args)) for p in ps]

from decimal import Decimal

# エントリーポイント
def main():
    N = input(int)
    TA = input([int, int, N])

    a, b = 1, 1
    for x, y in TA:
        n = max(ceil(Decimal(a) / Decimal(x)), ceil(Decimal(b) / Decimal(y)))
        a, b = n * x, n * y
    print(a + b)

if __name__ == '__main__':
    args = iter(sys.stdin.read().split())
    main()
```

### cluster 23: 0% of solutions | same approach? [ ]

`b:iter b:max b:zip c:bitwise c:for c:maxmin`

```python
# s753254240
import sys

read = sys.stdin.read
readline = sys.stdin.readline
readlines = sys.stdin.readlines
sys.setrecursionlimit(10 ** 9)
INF = 1 << 60
MOD = 1000000007


def main():
    N, *TA = map(int, read().split())

    x, y = 1, 1

    for t, a in zip(*[iter(TA)] * 2):
        m1 = (x + t - 1) // t
        m2 = (y + a - 1) // a
        m = max(m1, m2)
        x, y = t * m, a * m

    print(x + y)
    return


if __name__ == '__main__':
    main()
```

### cluster 24: 0% of solutions | same approach? [ ]

`b:max b:next c:for c:generator c:maxmin c:nested_loop`

```python
# s491729457
#!/usr/bin/env python3
import sys
sys.setrecursionlimit(300000)


def solve(N: int, T: "List[int]", A: "List[int]"):
    t, a = 1, 1
    for i in range(N):
        if T[i] == A[i]:
            tmp = max(t, a)
            t = tmp
            a = tmp
        elif t <= a / A[i] * T[i]:
            a = ((a - 1) // A[i] + 1) * A[i]
            t = (a // A[i]) * T[i]
        else:
            t = ((t - 1) // T[i] + 1) * T[i]
            a = (t // T[i]) * A[i]
        #print(T[i], A[i], t, a)
    ret = a + t
    print(ret)
    return


def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    T = [int()] * (N)  # type: "List[int]" 
    A = [int()] * (N)  # type: "List[int]" 
    for i in range(N):
        T[i] = int(next(tokens))
        A[i] = int(next(tokens))
    solve(N, T, A)

if __name__ == '__main__':
    main()
```

### cluster 25: 0% of solutions | same approach? [ ]

`b:max b:next c:for c:generator c:maxmin c:nested_loop m:fractions m:itertools m:math`

```python
# s137251413
#!/usr/bin/env python3
import sys, math, fractions, itertools


def solve(N: int, T: "List[int]", A: "List[int]"):
    tmpT = 1
    tmpA = 1
    for i in range(N):
        d = max((tmpT-1)//T[i]+1, (tmpA-1)//A[i]+1)
        tmpT = T[i] * d
        tmpA = A[i] * d
    print(tmpT+tmpA)
    return

def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    T = [int()] * (N)  # type: "List[int]" 
    A = [int()] * (N)  # type: "List[int]" 
    for i in range(N):
        T[i] = int(next(tokens))
        A[i] = int(next(tokens))
    solve(N, T, A)

if __name__ == '__main__':
    main()
```

### cluster 26: 0% of solutions | same approach? [ ]

`b:max b:sum c:comprehension c:for c:lambda c:maxmin f:math.ceil m:math`

```python
# s696579743
import math

n = int(input())
t_a = [tuple(map(int, input().split())) for _ in range(n)]

tmp_tuple = t_a[0]
ans = sum(tmp_tuple)
# ans = sum(tmp_tuple)
for i in range(1, n):
    if (tmp_tuple[0] / t_a[i][0]) == (tmp_tuple[1] / t_a[i][1]):
        continue
    else:
        # to prevent error
        factor = max(math.ceil((tmp_tuple[0] + t_a[i][0] - 1) // t_a[i][0]), math.ceil((tmp_tuple[1] + t_a[i][1] - 1) // t_a[i][1]))

    tmp_tuple = tuple(map(lambda x: x * factor, t_a[i]))
    # print(tmp_tuple)
    # print(sum(tmp_tuple) - ans)
    ans = sum(tmp_tuple)
    
print(sum(tmp_tuple))
```

### cluster 27: 0% of solutions | same approach? [ ]

`b:max b:sum c:for c:maxmin m:copy`

```python
# s327805058
N=int(input())
import copy
inp=[]
for i in range(N):
    inp.append(list(map(int,input().split(" "))))

def compare(A,B):
    if A[0]>=B[0] and A[1]>=B[1]:
        return A
    else:
        if B[0]%A[0]!=0:
            i=B[0]//A[0]+1
        else:
            i=B[0]//A[0]
        if B[1]%A[1]!=0:
            j=B[1]//A[1]+1 
        else:
            j=B[1]//A[1]
        m=max(i,j)
        return [A[0]*m,A[1]*m]
st=inp[0]
for i in range(1,N):
    st=compare(inp[i],st)
print(sum(st))
```

### cluster 28: 0% of solutions | same approach? [ ]

`b:max b:sum c:for c:maxmin m:math`

```python
# s114088154
from math import ceil 
N = int(input())
votes = [1,1]
rate = 1
for i in range(N):
    t,a = map(int,input().split())
    rate = max((votes[0] - 1) // t, (votes[1] - 1) // a) + 1
    # if t * rate >= votes[0] and a * rate >= votes[1]:
    votes = [t * rate, a * rate]

print(sum(votes))
```

### cluster 29: 0% of solutions | same approach? [ ]

`b:max b:zip c:for c:maxmin m:math`

```python
# s657267755
import math
n = int(input())
T = [0]*n
A = [0]*n
for i in range(n):
    T[i], A[i] = map(int,input().split())

a = 1
b = 1
for ti, ai in zip(T,A):
    #n = max(math.ceil(a/ti),math.ceil(b/ai))
    n = max((a+ti-1)//ti,(b+ai-1)//ai)
    a = n*ti
    b = n*ai
    #print(a,b)
print(a+b)
```

### cluster 30: 0% of solutions | same approach? [ ]

`b:max c:comprehension c:for c:maxmin f:decimal.Decimal f:math.ceil m:bisect m:copy m:decimal m:fractions m:math m:random`

```python
# s456438502
# encoding:utf-8
import copy
import random
import bisect #bisect_left　これで二部探索の大小検索が行える
import fractions #最小公倍数などはこっち
import math
import sys
from decimal import Decimal

mod = 10**9+7
sys.setrecursionlimit(mod) # 再帰回数上限はでdefault1000

N = int(input())
TA = [[] for i in range(N)]
for i in range(N):
    TA[i] = [int(i) for i in input().split()]

min_T,min_A = 1,1
for i in range(N):
    t,a = TA[i]
    # if min_T >= t or min_A>= a:
    multi = max(math.ceil(Decimal(min_T) / Decimal(t)),math.ceil(Decimal(min_A)/Decimal(a)),1)
    min_T,min_A = t*multi, a*multi

print(min_A+min_T)
```

### cluster 31: 0% of solutions | same approach? [ ]

`b:max c:comprehension c:for c:maxmin f:fractions.gcd m:array m:bisect m:collections m:copy m:fractions m:functools m:heapq m:itertools m:math m:random m:re m:string m:time`

```python
# s646864150
import math,string,itertools,fractions,heapq,collections,re,array,bisect,sys,random,time,copy,functools
from collections import deque

sys.setrecursionlimit(10**7)
inf = 10**20
mod = 10**9 + 7

DR = [1, -1, 0, 0]
DC = [0, 0, 1, -1]

def LI(): return [int(x) for x in sys.stdin.readline().split()]
def LI_(): return [int(x)-1 for x in sys.stdin.readline().split()]
def LF(): return [float(x) for x in sys.stdin.readline().split()]
def LS(): return sys.stdin.readline().split()
def I(): return int(sys.stdin.readline())
def F(): return float(sys.stdin.readline())
def S(): return input()

def lcm(a, b):
    n = fractions.gcd(a, b)
    return a * b // n

def main():
    N = I()
    curT, curA = 1, 1
    for i in range(N):
        newT, newA = LI()
        # if newT >= curT and newA >= curA:
        #     curT, curA = newT, newA
        #     continue
        r1 = (curT-1)//newT + 1
        r2 = (curA-1)//newA + 1
        curT = newT * max(r1, r2)
        curA = newA * max(r1, r2)
    print(curT + curA)
main()
```

### cluster 32: 0% of solutions | same approach? [ ]

`b:max c:comprehension c:for c:maxmin m:bisect m:collections m:heapq m:itertools m:math m:queue m:string`

```python
# s194737668
from collections import Counter,defaultdict
import sys,heapq,bisect,math,itertools,string,queue
sys.setrecursionlimit(10**8)
mod = 10**9+7
def inp(): return int(sys.stdin.readline())
def inpl(): return list(map(int, sys.stdin.readline().split()))
def inpl_str(): return list(sys.stdin.readline().split())
def inpln(n): return list(int(sys.stdin.readline()) for i in range(n))
 
n = inp()
l = []
r = []
for i in range(n):
    q,w = inpl()
    l.append(q)
    r.append(w)
for i in range(n-1):
    if l[i+1] >= l[i] and r[i+1] >= r[i]:
        continue
    tmp = max(-(-l[i]//l[i+1]), -(-r[i]//r[i+1]))
    l[i+1] *= tmp
    r[i+1] *= tmp
print(l[n-1] + r[n-1])
```

### cluster 33: 0% of solutions | same approach? [ ]

`b:max c:comprehension c:for c:maxmin m:collections m:copy m:itertools m:math m:operator m:re m:string`

```python
# s356708492
import sys, re
from collections import deque, defaultdict, Counter
from math import ceil, sqrt, hypot, factorial, pi, sin, cos, radians
from itertools import permutations, combinations, product
from operator import itemgetter, mul
from copy import deepcopy
from string import ascii_lowercase, ascii_uppercase, digits

def input(): return sys.stdin.readline().strip()
def INT(): return int(input())
def MAP(): return map(int, input().split())
def LIST(): return list(map(int, input().split()))
sys.setrecursionlimit(10 ** 9)
INF = float('inf')
MOD = 10 ** 9 + 7

N = INT()
TA = [LIST() for _ in range(N)]
vote_T = 1
vote_A = 1
for x, y in TA:
	# n = max(ceil(vote_T/x),ceil(vote_A/y))
	# n = max(-(-vote_T // x), -(-vote_A // y))
	n = max((vote_T//x + (vote_T%x!=0)),vote_A//y + (vote_A%y!=0))
	vote_T = x * n
	vote_A = y * n
print(vote_A + vote_T)
```

### cluster 34: 0% of solutions | same approach? [ ]

`b:max c:comprehension c:for c:maxmin m:fractions`

```python
# s216517640
N=int(input())
A=[list(map(int,input().split())) for i in range(N)]
a=A[0][0]
b=A[0][1]
import fractions
for i in range(1,N):
  if a<=A[i][0] and b<=A[i][1]:
    a=A[i][0] 
    b=A[i][1]
  else:
    aa=1
    bb=1
    if a>A[i][0]:
      if a%A[i][0]==0:
        aa=a//A[i][0]
      else:
        aa=1+a//A[i][0]
    if b>A[i][1]:
      if b%A[i][1]==0:
        bb=b//A[i][1]
      else:
        bb=1+b//A[i][1]
    c=max(aa,bb)
    a=c*A[i][0]
    b=c*A[i][1]
print(a+b)
```

### cluster 35: 0% of solutions | same approach? [ ]

`b:max c:for c:lambda c:maxmin c:slice`

```python
# s668123107
def solve():
    list_t_and_a = read()
    result = think(list_t_and_a)
    write(result)


def read():
    n = read_int(1)[0]
    list_t_and_a = []
    for _ in range(n):
        list_t_and_a.append(read_int(2))
    return list_t_and_a


def read_int(n):
    return list(map(lambda x: int(x), read_line().split(' ')))[:n]


def read_line(n=0):
    if n == 0:
        return input().rstrip()
    else:
        return input().rstrip()[:n]


def think(list_t_and_a):
    n = len(list_t_and_a)
    vote_t, vote_a = list_t_and_a[0][0], list_t_and_a[0][1]
    for i in range(1, n):
        ti, ai = list_t_and_a[i][0], list_t_and_a[i][1]
        ratio_t = vote_t // ti
        if vote_t % ti != 0:
            ratio_t += 1
        ratio_a = vote_a // ai
        if vote_a % ai != 0:
            ratio_a += 1
        ratio = max(ratio_t, ratio_a)
        vote_t = ratio * ti
        vote_a = ratio * ai
    return vote_t + vote_a


def expected_lower_value_than_actual(actual, expected):
    return actual > expected


def write(result):
    print(result)


if __name__ == '__main__':
    solve()
```

### cluster 36: 0% of solutions | same approach? [ ]

`b:max c:for c:maxmin c:ternary m:math`

```python
# s186963857
#coding:utf-8
import math

def f(n,m):
    return n//m + (0 if n%m==0 else 1)

N=int(input())
T,A=1,1
for i in range(N):
    t_i,a_i=list(map(int,input().split()))

    if T<=t_i and A<=a_i:
        T,A=t_i,a_i
    else:
        raito=max(f(T,t_i),f(A,a_i))
        T,A=t_i*raito,a_i*raito

print(T+A)
```

### cluster 37: 0% of solutions | same approach? [ ]

`b:max c:for c:maxmin f:math.ceil m:collections m:decimal m:math`

```python
# s183393943
from collections import defaultdict
import math
from decimal import Decimal


def main():
    N = int(input())
    t, a = map(int, input().split())
    for _ in range(N - 1):
        T, A = map(Decimal, map(int, input().split()))
        p = max(math.ceil(t / T), math.ceil(a / A))
        t, a = T * p, A * p
    print(t + a)


if __name__ == '__main__':
    main()
```

### cluster 38: 0% of solutions | same approach? [ ]

`b:max c:for c:maxmin m:bisect m:collections m:heapq m:itertools`

```python
# s815089650
# https://atcoder.jp/contests/abc046/tasks/arc062_a

import itertools
from collections import Counter
from collections import defaultdict
from collections import deque
import bisect
from heapq import heappush, heappop

def div(a, b):
    if a % b == 0:
        return a // b
    else:
        return (a // b) + 1

def main():
    n = int(input())
    t, a = 1, 1
    for _ in range(n):
        tt, at = map(int, input().split())

        temp_t = div(t, tt)
        temp_a = div(a, at)
        co = max(temp_t, temp_a)

        t = co * tt
        a = co * at

    print(t + a)

if __name__ == '__main__':
    main()
```

### cluster 39: 0% of solutions | same approach? [ ]

`b:max c:for c:maxmin m:bisect m:collections m:math`

```python
# s172651765
from collections import Counter, defaultdict
import sys
sys.setrecursionlimit(10 ** 5 + 10)
# input = sys.stdin.readline
from math import factorial
import bisect
import math

def div(a, b):
    if a % b == 0:
        return a // b
    else:
        return (a // b) + 1

def main():
    num = int(input())
    vote_a, vote_b = 1, 1
    for i in range(num):
        a, b = map(int, input().split())
        aaa = div(vote_a, a)
        bbb = div(vote_b, b)
        ccc = max(aaa, bbb)
        vote_a, vote_b = a * ccc, b * ccc

    print(vote_a + vote_b)





if __name__ == '__main__':
    main()
```

### cluster 40: 0% of solutions | same approach? [ ]

`b:max c:maxmin c:while`

```python
# s896658528
n = int(input())
t_vote = 1
a_vote = 1
count = 0
while count < n:
  t, a = map(int, input().split(" "))
  if t_vote % t > 0:
    magni_t = t_vote // t + 1
  else:
    magni_t = t_vote // t
  if a_vote % a > 0:
    magni_a = a_vote // a + 1
  else:
    magni_a = a_vote // a
  magni = max(magni_t, magni_a)
  t_vote = magni * t
  a_vote = magni * a
  count += 1
print(t_vote + a_vote)
```

### cluster 41: 0% of solutions | same approach? [ ]

`b:max c:maxmin c:while f:decimal.Decimal f:math.ceil m:decimal m:math`

```python
# s049139695
import math
from decimal import Decimal
n = int(input())
i = 0
list = []
while i < n:
   list.append(input().split())
   i += 1
h = 0
th = 1
ah = 1
while h < n:
     listh = list[h]
     x = int(listh[0])
     y = int(listh[1])
     m = max(math.ceil(th/x),math.ceil(ah/y))
     th = Decimal(m*x)
     ah = Decimal(m*y)
     h += 1
print(th+ah)
```

### cluster 42: 0% of solutions | same approach? [ ]

`b:sum c:comprehension c:for`

```python
# s807299849
def nextpt(ratio1, ratio2, pt):
  if ratio1[0]*ratio2[1]-ratio1[1]*ratio2[0]>0:
    pt[0]=pt[0]+((-1)*pt[0])%ratio2[0]
    pt[1]=pt[0]*ratio2[1]//ratio2[0]
  else:
    pt[1]=pt[1]+((-1)*pt[1])%ratio2[1]
    pt[0]=pt[1]*ratio2[0]//ratio2[1]
  return pt

n=int(input())
ratios = [list(map(int,input().split())) for _ in range(n)]

pt=ratios[0]
for i in range(n-1):
  pt=nextpt(ratios[i], ratios[i+1], pt)

print(sum(pt))
```

### cluster 43: 0% of solutions | same approach? [ ]

`b:sum c:for`

```python
# s205226076
N = int(input())
li = []
for i in range(N):
  li.append(list(map(int, input().split())))

HYOU = li[0]

def f(a, b):
  syou = b // a
  amari = b % a
  if amari == 0:
    c = syou
  else:
    c = syou + 1
  return c

for i in range(N-1):
  if li[i][0] <= li[i+1][0] and li[i][1] <= li[i+1][1]:
    HYOU = li[i+1]
#    print(HYOU)
  elif li[i][0] <= li[i+1][0] and li[i][1] > li[i+1][1]:
    c = f(li[i+1][1], li[i][1])
    li[i+1] = [li[i+1][0]*c, li[i+1][1]*c]
    HYOU = li[i+1]
#    print("これ")
#    print(HYOU)
  elif li[i][0] > li[i+1][0] and li[i][1] <= li[i+1][1]:
    c = f(li[i+1][0], li[i][0])
    li[i+1] = [li[i+1][0]*c, li[i+1][1]*c]
    HYOU = li[i+1]
#    print(HYOU)
  else:
    c1 = f(li[i+1][1], li[i][1])
#    print("c1は" + str(c1))
    hyou1 = [li[i+1][0]*c1, li[i+1][1]*c1]
#    print("hyou1は" + str(hyou1))
    c2 = f(li[i+1][0], li[i][0])
#    print("c2は" + str(c2))
    hyou2 = [li[i+1][0]*c2, li[i+1][1]*c2]
#    print("hyou2は" + str(hyou2))
    if hyou1[0] <= hyou2[0] and hyou1[0] >= li[i][0] and hyou1[1] >= li[i][1]:
      li[i+1] = hyou1
      HYOU = li[i+1]
#      print(HYOU)
    elif hyou2[0] <= hyou1[0] and hyou2[0] >= li[i][0] and hyou2[1] >= li[i][1]: 
      li[i+1] = hyou2
      HYOU = li[i+1]
#      print(HYOU)
    elif hyou1[0] > hyou2[0] and hyou1[0] >= li[i][0] and hyou1[1] >= li[i][1]:
      li[i+1] = hyou1
      HYOU = li[i+1]
#      print(HYOU)
    elif hyou2[0] > hyou1[0] and hyou2[0] >= li[i][0] and hyou2[1] >= li[i][1]: 
      li[i+1] = hyou2
      HYOU = li[i+1]
#      print(HYOU)


print(sum(HYOU))
```

### cluster 44: 0% of solutions | same approach? [ ]

`b:sum c:for c:slice c:while m:math`

```python
# s901762117
import math


def read_input():
    n = int(input())

    ratios = []
    for i in range(n):
        t, a = map(int, input().split())
        ratios.append((t, a))

    return n, ratios


def get_votes(ex_votes, ratio):
    def check_votes(a, b):
        return a[0] <= b[0] and a[1] <= b[1]

    def div_ceil(a, b):
        if a % b == 0:
            return a //b
        else:
            return a // b + 1

    base = div_ceil(sum(ex_votes), (ratio[0] + ratio[1]))
    base = int(base)
    while True:
        test_votes = (ratio[0] * base, ratio[1] * base)
        if check_votes(ex_votes, test_votes):
            return test_votes
        else:
            diff_votes = (test_votes[0] - ex_votes[0], test_votes[1] - ex_votes[1])
            if diff_votes[0]/ratio[0] < diff_votes[1]/ratio[1]:
                base += div_ceil(-diff_votes[0], ratio[0])
            else:
                base += div_ceil(-diff_votes[1], ratio[1])
            base = int(base)


def submit():
    n, ratios = read_input()

    votes = ratios[0]
    for ratio in ratios[1:]:
        votes = get_votes(votes, ratio)

    print(sum(votes))


if __name__ == '__main__':
    submit()
```

### cluster 45: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:slice`

```python
# s942663011
import sys
def 解():
    iN = int(input())
    aD = [[int(_) for _ in sLine.split()] for sLine in sys.stdin.readlines()]
    iT = aD[0][0]
    iA = aD[0][1]
    for a in aD[1:]:
        iTn = a[0]
        iAn = a[1]
        if iT <= iTn and iA <= iAn:
            iT = iTn
            iA = iAn
        else:
            iD = iT/iA
            iDn = iTn/iAn
            if iD > 1 > iDn or iD < 1 < iDn:
                if iDn < 1:
                    iG = iT//iTn
                    if iT % iTn !=0 :
                        iG += 1
                else:
                    iG = iA//iAn
                    if iA % iAn !=0 :
                        iG += 1
                iA = iAn * iG
                iT = iTn * iG
            else :
                if iA/iAn > iT/iTn:
                    iG = iA//iAn
                    if iA % iAn !=0 :
                        iG += 1
                else:
                    iG = iT//iTn
                    if iT % iTn !=0 :
                        iG += 1
                iA = iAn * iG
                iT = iTn * iG
    return iA+iT
print(解())
```

### cluster 46: 0% of solutions | same approach? [ ]

`c:comprehension c:for m:operator`

```python
# s633813414
from sys import stdin
from operator import itemgetter
# stdin = open("sample.txt")

N = int(stdin.readline().rstrip())
hyo = [0,0]
ans = [0,0]

for i in range(N):
    hyo[0],hyo[1] = [int(x) for x in stdin.readline().rstrip().split()]

    if ans[0]<=hyo[0] and ans[1]<=hyo[1]:
        ans[0] = hyo[0]
        ans[1] = hyo[1]
    elif ans[0]>hyo[0] and ans[1]>hyo[1]:
        if ans[0]%hyo[0] == 0:
            which1 = ans[0]//hyo[0]
        else:
            which1 = ans[0]//hyo[0]+1
        if ans[1]%hyo[1] == 0:
            which2 = ans[1]//hyo[1]
        else:
            which2 = ans[1]//hyo[1]+1
        if which1 >= which2:
            which = which1
        else:
            which = which2
        ans[0] = hyo[0] * which
        ans[1] = hyo[1] * which
    elif ans[0]>hyo[0]:
        left = ans[0]//hyo[0]
        if ans[0]%hyo[0] == 0:
            ans[0] = hyo[0]*left
            ans[1] = hyo[1]*left
        else:
            ans[0] = hyo[0]*(left+1)
            ans[1] = hyo[1]*(left+1)
    elif ans[1]>hyo[1]:
        right = ans[1]//hyo[1]
        if ans[1]%hyo[1] == 0:
            ans[0] = hyo[0]*right
            ans[1] = hyo[1]*right
        else:
            ans[0] = hyo[0]*(right+1)
            ans[1] = hyo[1]*(right+1)
    # print(ans)

print(ans[0]+ans[1])
```

### cluster 47: 0% of solutions | same approach? [ ]

`c:for c:nested_loop c:while m:bisect m:collections m:copy m:functools m:heapq m:math`

```python
# s755365360
import bisect
import collections
import copy
import functools
import heapq
import math
import sys
from collections import deque
from collections import defaultdict
input = sys.stdin.readline
MOD = 10**9+7

N = int(input())
T = [0]*N
A = [0]*N
for i in range(N):
    T[i],A[i] = map(int,(input().split()))

t,a = T[0],A[0]

for i in range(1,N):
    s = T[i] + A[i]
    now = 1
    l = 1
    r = 10**18//s + 1
    mae = -1
    while now != mae:
        mae = now
        if T[i]*now < t or A[i]*now < a:
            l = now
        else:
            r = now
        now = (l+r+1)//2
    t,a = T[i]*now,A[i]*now
print(t+a)
```

## p03643 (300 solutions, 12 clusters)

### cluster 0: 90% of solutions | same approach? [ ]

``

```python
# s788772841
n=input()

print("ABC"+n)
```

```python
# s781666321
N = input()

print('ABC' + N)
```

### cluster 1: 6% of solutions | same approach? [ ]

`a:format`

```python
# s987822543
N = int(input())
print('ABC{:03d}'.format(N))
```

```python
# s271370288
n = int(input())

print("ABC" + "{:03}".format(n))
```

### cluster 2: 1% of solutions | same approach? [ ]

`c:slice`

```python
# s166178479
import sys


def input():
    return sys.stdin.readline()[:-1]

# N = int(input())
# A = [int(x) for x in input().split()]
# a, b, c = map(int, input().split())
# name1 = str(input())
# alph = {"A": 1, "B": 2, "C": 3, "D": 4, "E": 5}


N = int(input())
print("ABC"+str(N))
```

```python
# s516085600
n=input()
print("ABC"+n[0:])
```

### cluster 3: 1% of solutions | same approach? [ ]

`c:lambda`

```python
# s374983969
nl = lambda: list(map(int, input().split()))
sl = lambda: input().split()
n = lambda: int(input())
s = lambda: input()

N = s()
print('ABC'+N)
```

```python
# s935240511
INT = lambda: int(input())
INTM = lambda: map(int,input().split())
STRM = lambda: map(str,input().split())
STR = lambda: str(input())
LIST = lambda: list(map(int,input().split()))
LISTS = lambda: list(map(str,input().split()))
def do():
    n=STR()
    print('ABC'+n)
if __name__ == '__main__':
    do()
```

### cluster 4: 0% of solutions | same approach? [ ]

`a:format c:comprehension m:array m:bisect m:collections m:copy m:fractions m:functools m:heapq m:itertools m:math m:random m:re m:string m:time`

```python
# s024628687
import math,string,itertools,fractions,heapq,collections,re,array,bisect,sys,random,time,copy,functools

sys.setrecursionlimit(10**7)
inf = 10**20
gosa = 1.0 / 10**9
mod = 10**9 + 7

def LI(): return [int(x) for x in sys.stdin.readline().split()]
def LI_(): return [int(x)-1 for x in sys.stdin.readline().split()]
def LF(): return [float(x) for x in sys.stdin.readline().split()]
def LS(): return sys.stdin.readline().split()
def I(): return int(sys.stdin.readline())
def F(): return float(sys.stdin.readline())
def S(): return input()


def main():
    N = I()

    return 'ABC{}'.format(N)



print(main())
```

### cluster 5: 0% of solutions | same approach? [ ]

`a:format m:bisect m:collections m:itertools`

```python
# s501750606
# https://atcoder.jp/contests/abc068/tasks/abc068_a

import itertools
from collections import Counter
from collections import defaultdict
import bisect

def main():
    N = int(input())
    print("ABC{:03}".format(N))

if __name__ == '__main__':
    main()
```

### cluster 6: 0% of solutions | same approach? [ ]

`a:join`

```python
# s668009961
n = str(input())
print(''.join(['ABC', n]))
```

### cluster 7: 0% of solutions | same approach? [ ]

`a:zfill`

```python
# s521678784
n = input()
print("ABC" + n.zfill(3))
```

### cluster 8: 0% of solutions | same approach? [ ]

`b:next c:for c:generator c:nested_loop`

```python
# s885075384
#!/usr/bin/env python3
import sys
INF = float("inf")


def solve(N: int):
    print("ABC"+str(N))
    return


def main():

    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    solve(N)


if __name__ == '__main__':
    main()
```

### cluster 9: 0% of solutions | same approach? [ ]

`c:comprehension f:math.gcd m:bisect m:collections m:copy m:decimal m:functools m:heapq m:itertools m:math m:re`

```python
# s783472428
import sys, re
from math import ceil, floor, sqrt, pi, factorial, gcd
from copy import deepcopy
from collections import Counter, deque
from heapq import heapify, heappop, heappush
from itertools import accumulate, product, combinations, combinations_with_replacement
from bisect import bisect, bisect_left, bisect_right
from functools import reduce
from decimal import Decimal, getcontext
# input = sys.stdin.readline 
def i_input(): return int(input())
def i_map(): return map(int, input().split())
def i_list(): return list(i_map())
def i_row(N): return [i_input() for _ in range(N)]
def i_row_list(N): return [i_list() for _ in range(N)]
def s_input(): return input()
def s_map(): return input().split()
def s_list(): return list(s_map())
def s_row(N): return [s_input for _ in range(N)]
def s_row_str(N): return [s_list() for _ in range(N)]
def s_row_list(N): return [list(s_input()) for _ in range(N)]
def lcm(a, b): return a * b // gcd(a, b)
sys.setrecursionlimit(10 ** 6)
INF = float('inf')
MOD = 10 ** 9 + 7
num_list = []
str_list = []

def main():
    n = i_input()

    print('ABC' + str(n))

if __name__ == '__main__':
    main()
```

### cluster 10: 0% of solutions | same approach? [ ]

`c:for c:nested_loop c:recursion c:while f:math.sqrt m:bisect m:heapq m:itertools m:math m:queue m:time`

```python
# s424285004
import math
import queue
import bisect
import heapq
import time
import itertools

mod = int(1e9+7)

def swap(a,b):
    return (b,a)

def gcd(a,b): #最大公約数
    if (a<b):
        a,b = swap(a,b)
    if (b==0):
        return a
    else:
        return gcd(b,a%b)

def lcm(a,b): #最小公倍数
    return a/gcd(a,b)*b

def divisors(a): # 約数列挙
    divisors = []
    for i in range(1,int(a**0.5)+1):
        if a%i==0:
            divisors.append(i)
            if i!=a//i:
                divisors.append(a//i)
    return divisors

def is_prime(a): #素数判定
    if a<2:
        return False
    elif a==2:
        return True
    elif a%2==0:
        return False
    sqrt_num = int(a**0.5)
    for i in range(3,sqrt_num+1,2):
        if a%i==0:
            return False
    return True

def prime_num(a): #素数列挙
    pn = [2]
    for i in range(3,int(a**0.5),2):
        prime = True
        for j in pn:
            if i%j==0:
                prime = False
                break
        if prime:
            pn.append(i)
    return pn

def prime_fact(a): #素因数分解
    sqrt = math.sqrt(a)
    res = []
    i = 2
    if is_prime(a):
        res.append(a)
    else:
        while a!=1:
            while a%i==0:
                res.append(i)
                a //= i
            i += 1
    return res

def main():
    n = input()
    print('ABC'+n)
    return

if __name__=='__main__':
    main()
```

### cluster 11: 1% of solutions | same approach? [ ]

`m:bisect m:collections m:copy m:heapq m:itertools m:math`

```python
# s876272888
import bisect,collections,copy,heapq,itertools,math,string
import sys
def S(): return sys.stdin.readline().rstrip()
def M(): return map(int,sys.stdin.readline().rstrip().split())
def I(): return int(sys.stdin.readline().rstrip())
def LI(): return list(map(int,sys.stdin.readline().rstrip().split()))
def LS(): return list(sys.stdin.readline().rstrip().split())
print('ABC'+S())
```

```python
# s948038962
# -*- coding: utf-8 -*-
import sys
import copy
import collections
from bisect import bisect_left
from bisect import bisect_right
from collections import defaultdict
from heapq import heappop, heappush
import math
import itertools
 
# NO, PAY-PAY
#import numpy as np
#import statistics
#from statistics import mean, median,variance,stdev
 
def inputInt(): return int(input())
def inputMap(): return map(int, input().split())
def inputList(): return list(map(int, input().split()))
 
def main():
    N = inputInt()
    print("ABC" + str(N))
    
if __name__ == "__main__":
	main()
```

## p02709 (296 solutions, 48 clusters)

### cluster 0: 62% of solutions | same approach? [ ]

`a:sort b:abs b:enumerate b:max c:comprehension c:for c:maxmin c:nested_loop c:sort`

```python
# s705122456
n = int(input())
a = list(map(int,input().split()))

ans = 0
dp = [[0] * (n+1) for _ in range(n+1)]

li = []
for i in range(n):
    li.append((a[i],i))

li.sort(reverse = True)

for i in range(1,n+1):
    tmp = li[i-1]
    for ii in range(i+1):
        jj = i - ii
        if ii == 0:
            dp[ii][jj] = dp[ii][jj-1] + tmp[0] * abs((n - jj) - tmp[1])
        elif jj == 0:
            dp[ii][jj] = dp[ii-1][jj] + tmp[0] * abs((ii - 1) - tmp[1])
        else:
            dp[ii][jj] = max(dp[ii][jj-1] + tmp[0] * abs((n - jj) - tmp[1]), dp[ii-1][jj] + tmp[0] * abs((ii - 1)- tmp[1]))


for i in range(n+1):
    ans = max(ans, dp[i][n-i])

print(ans)
```

```python
# s724741723
# -*- coding: utf-8 -*-
import sys

N = int(input())
A = list(map(int,input().split()))

B = []
for i,a in enumerate(A):
    B.append([a,i])

B.sort(reverse = True)
#%%
def score(org_idx, sorted_idx):
    s,idx = B[org_idx]
    return s*abs(idx-sorted_idx)

dp = [[0]*(N+3) for _ in range(N+3)]
# dp[i][j] : 左からi個，右からj個詰めてある状態の時の最高スコア

for i in range(N+1):
    for j in range(N+1):
        if i+j == N:
            break
        idx = i+j
        dp[i+1][j] = max(dp[i+1][j], dp[i][j]+score(idx,i))
        dp[i][j+1] = max(dp[i][j+1], dp[i][j]+score(idx,N-j-1))
        # print('i,j={},{}'.format(i,j))
        # print(dp)
        
ans = 0
for i in range(N):
    ans = max(ans,dp[i][N-i])
print(ans)
```

### cluster 1: 9% of solutions | same approach? [ ]

`b:enumerate b:max b:sorted c:comprehension c:for c:lambda c:maxmin c:nested_loop c:sort`

```python
# s453631829
N = int(input())
A = list(map(int,input().split()))
B = [i for i in range(1,N+1)]
C = zip(A, B)
C = sorted(C, reverse = True)
A, B = zip(*C)
dp = [[0 for i in range(N+1)] for j in range(N+1)]
for i in range(N):
    for j in range(i + 2):
        if j == 0:
            dp[0][i-j+1] = dp[0][i-j] + A[i] * (N - (i - j) - B[i])
        elif j == i+1:
            dp[j][0] = dp[j-1][0] + A[i] * (B[i] - j)
        else:
            dp[j][i-j+1] = max(dp[j][i-j] + A[i] * (N - (i - j) - B[i]), dp[j-1][i-j+1] + A[i] * (B[i] - j))
ans = 0
for i in range(N+1):
    ans = max(ans, dp[i][N-i])
print(ans)
```

```python
# s237242252
N = int(input())
A = map(int, input().split())

A = sorted(enumerate(A), key=lambda x: x[1], reverse=True)
dp = [[0]*(N+1) for _ in range(N+1)]

for n, (from_i, a) in enumerate(A):
    for j in range(n + 1):
        dp[n+1][j+1] = max(dp[n+1][j+1], dp[n][j] + a*(from_i - j))
        dp[n+1][j] = max(dp[n+1][j], dp[n][j] + a*(N - (n - j) - 1 - from_i))

print(max(dp[N]))
```

### cluster 2: 3% of solutions | same approach? [ ]

`b:abs b:enumerate b:max b:sorted c:comprehension c:for c:maxmin c:nested_loop c:slice c:slice_step c:sort`

```python
# s173111560
N = int(input())
a = map(int,input().split())
A = sorted([(b,a) for a, b in enumerate(a)])[::-1]
dp = [[-1 for _ in range(N+10)]for _ in range(N+10)]
#dp[x][y]: 活発度順でx+y人詰めた時,左にx人右にy人詰めたときの最大値
dp[0][0] = 0
import sys
sys.setrecursionlimit(100000000)

def memo(x, y):
    if x < 0 or y < 0: return -1000000000000 #ありえん
    if dp[x][y] != -1: return dp[x][y]
    val, pre = A[x+y-1][0], A[x+y-1][1]
    dp[x][y] = max(
            #x-1からくるパターン
            memo(x - 1,y) + abs(pre - (x - 1)) * val,
            #y-1からくるパターン
            memo(x, y - 1) + abs(pre - (N - y )) *val,
            )
    return dp[x][y]
ans = 0
for i in range(N): ans = max(ans, memo(i,N - i))
print(ans)
```

```python
# s543002282
n = int(input())
a = list(map(int, input().split()))
b = [(i, a[i]) for i in range(n)]
b = sorted(b, key=lambda x: x[1])[::-1]

dp = [[0] * (n+1) for _ in range(n+1)]
ans = 0
for l in range(0, n+1):
    for r in range(0, n+1):
        if l + r == n:
            ans = max(ans, dp[l][r])
            break
        idx, activeness = b[l+r]
        dp[l+1][r] = max(dp[l+1][r], 
                         dp[l][r] + abs(idx - l) * activeness)
        dp[l][r+1] = max(dp[l][r+1],
                         dp[l][r] + (n-1-r-idx) * activeness)

print(ans)
```

### cluster 3: 4% of solutions | same approach? [ ]

`b:abs b:max b:sorted b:zip c:comprehension c:for c:maxmin c:nested_loop c:sort`

```python
# s514674846
n = int(input())
a = list(map(int,input().split()))
b = sorted(a, reverse=True)
dp = [[0]*(n+1) for _ in range(n+1)]
ans = 0
def f(s,e):
  return abs(e-s)*a[s]
for i in range(n):
  d = a.index(b[i])
  for l in range(0,i+1):
    r = i-l
    dp[l+1][r] = max(dp[l+1][r], dp[l][r]+f(d,l))
    dp[l][r+1] = max(dp[l][r+1], dp[l][r]+f(d,n-r-1))
  a[d] = 0
for i in range(n+1):
  ans = max(ans, dp[i][n-i])
print(ans)
```

```python
# s090909486
N = int(input())
A = list(map(int, input().split()))

B = sorted(A, reverse=True)

C = [0] * N

i = 0
while(1):
    if i >= N:
        break
    for j in range(N):
        if A[j] == B[i]:
            C[i] = j
            if i != N-1 and B[i] == B[i+1]:
                i += 1
    i += 1

dp = [[0] * (N+1) for i in range(N+1)]
for i in range(N+1):
    for j in range(i+1):
        if j > 0 and i-j > 0:
            dp[j][i-j] = max([dp[j-1][i-j] + B[i-1] * abs(C[i-1] - (j-1)), dp[j][i-j-1] + B[i-1] * abs(C[i-1] - (N-1-(i-j-1)))])
        elif j == 0 and i-j > 0:
            dp[j][i-j] = dp[j][i-j-1] + B[i-1] * abs(C[i-1] - (N-1-(i-j-1)))
        elif i-j == 0 and j > 0:
            dp[j][i-j] = dp[j-1][i-j] + B[i-1] * abs(C[i-1] - (j-1))


ans = 0
for i in range(N+1):
    ans = max([ans, dp[i][N-i]])

print(ans)
```

### cluster 4: 1% of solutions | same approach? [ ]

`a:index b:max c:comprehension c:for c:maxmin c:nested_loop`

```python
# s569696462
#  入力
N = int(input())
A = [int(x) for x in input().split()]

# 初期化
dp = [[0] * (N+1) for _ in range(N+1)]
dp[0][0] = 0

for i in range(0,N):

    # 最も嬉しさの高い子供から場所を選択していく
    a = max(A)
    id = A.index(a)
    
    for x in range(0,i+1):
        y = i - x

        d = dp[x][y]
        tmp = d + a * (id - x)
        if dp[x+1][y] < tmp:
        	dp[x+1][y] = tmp
        tmp = d + a * (((N-1)-y) - id)            
        if dp[x][y+1] < tmp:
        	dp[x][y+1] = tmp
        
    A[id] = 0

ans = 0
for i in range(N+1):
    ans = max(ans, dp[i][N-i])
print(ans)
```

```python
# s396080828
import sys

readline = sys.stdin.readline
MOD = 10 ** 9 + 7
INF = float('INF')
sys.setrecursionlimit(10 ** 5)


def main():
    n = int(input())
    a = list(map(int, readline().split()))

    dp = [[0] * (n + 1) for _ in range(n + 1)]

    for i in range(n):
        val = max(a)
        idx = a.index(val)
        a[idx] = 0
        for j in range(i + 1):
            left = j
            right = i - j
            prev = dp[left][right]
            dp[left + 1][right] = max(dp[left + 1][right], prev + val * (idx - left))
            dp[left][right + 1] = max(dp[left][right + 1], prev + val * ((n - 1 - right) - idx))

    ans = 0
    for i in range(n):
        ans = max(ans, dp[i][n - i])

    print(ans)


if __name__ == '__main__':
    main()
```

### cluster 5: 1% of solutions | same approach? [ ]

`a:max a:tolist b:enumerate b:zip c:for c:slice c:slice_step f:numpy.abs f:numpy.arange f:numpy.argsort f:numpy.array f:numpy.maximum f:numpy.zeros m:numpy`

```python
# s596297557
import sys
read = sys.stdin.buffer.read
readline = sys.stdin.buffer.readline
readlines = sys.stdin.buffer.readlines
import numpy as np

N = int(readline())
A = np.array(read().split(), np.int64)
I = np.argsort(A)[::-1].tolist()
A = A[I].tolist()

dp = np.zeros(1, np.int64)

for n, (i, x) in enumerate(zip(I, A)):
    newdp = np.zeros(len(dp) + 1, np.int64)
    left_ind = np.arange(len(dp))
    right_ind = N - 1 - n + left_ind
    left_cost = x * np.abs(left_ind - i)
    right_cost = x * np.abs(right_ind - i)
    np.maximum(newdp[:-1], dp + right_cost, out=newdp[:-1])
    np.maximum(newdp[1:], dp + left_cost, out=newdp[1:])
    dp = newdp

print(dp.max())
```

```python
# s571553031
import numpy as np
import sys
read = sys.stdin.buffer.read
readline = sys.stdin.buffer.readline
readlines = sys.stdin.buffer.readlines

N = int(readline())
A = np.array(read().split(), np.int64)
I = np.argsort(A)[::-1].tolist()
A = A[I].tolist()

dp = np.zeros(1, np.int64)

for n, (i, x) in enumerate(zip(I, A)):
    newdp = np.zeros(len(dp) + 1, np.int64)
    left_ind = np.arange(len(dp))
    right_ind = N - 1 - n + left_ind
    left_cost = x * np.abs(left_ind - i)
    right_cost = x * np.abs(right_ind - i)
    np.maximum(newdp[:-1], dp + right_cost, out=newdp[:-1])
    np.maximum(newdp[1:], dp + left_cost, out=newdp[1:])
    dp = newdp

print(dp.max())
```

### cluster 6: 1% of solutions | same approach? [ ]

`a:sort b:enumerate c:comprehension c:for c:nested_loop c:sort`

```python
# s218567859
n = int(input())
a = list(map(int,input().split()))
b = list((x,i) for i,x in enumerate(a))
b.sort(reverse=True)
dp = [[0]*(n+1-i) for i in range(n+1)]
for i in range(n):
    x,idx = b[i]
    for j in range(i+1):
        k = i-j
        if dp[j+1][k] < dp[j][k] + x*(idx-j):
            dp[j+1][k] = dp[j][k] + x*(idx-j)
        if dp[j][k+1] < dp[j][k] + x*((n-1-k)-idx):
            dp[j][k+1] = dp[j][k] + x*((n-1-k)-idx)
ans = 0
for i in range(n+1):
    if ans < dp[i][n-i]:
        ans = dp[i][n-i]
print(ans)
```

```python
# s334136541
from sys import stdin


def chmin(a,b):
    if a > b: return b
    else: return a


def chmax(a,b):
    if a < b: return b
    else: return a


if __name__ == "__main__":
    _in = [_.rstrip() for _ in stdin.readlines()]
    N = int(_in[0])  # type:int
    A_arr = list(map(int,_in[1].split(' ')))  # type:list(int)
    # vvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvv
    A_arr_wloc = []
    for i,A in enumerate(A_arr):
        A_arr_wloc.append([A,i])
    A_arr_wloc.sort(reverse=True)
    dp = [[0] * (N+1) for _ in range(N+1)]
    for i in range(N):
        for j in range(N-i):
            dp[i+1][j] = chmax(dp[i+1][j], dp[i][j]+A_arr_wloc[i+j][0]*(A_arr_wloc[i+j][1]-i)) # left
            dp[i][j+1] = chmax(dp[i][j+1], dp[i][j]+A_arr_wloc[i+j][0]*((N-1-j)-A_arr_wloc[i+j][1])) # right
    cnt = 0
    for i in range(0,N+1):
        cnt = chmax(cnt, dp[i][N-i])
    # ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    print(cnt)
```

### cluster 7: 1% of solutions | same approach? [ ]

`b:abs b:enumerate b:max b:sorted c:comprehension c:maxmin c:recursion c:sort`

```python
# s599866882
import sys

sys.setrecursionlimit(2 * 10 ** 5)

N = int(input())

A = [int(x) for x in input().split()]
A = sorted((a, i) for i, a in enumerate(A))

cache = [[None for i in range(N + 1)] for j in range(N + 1)]


def dp(l, r):
    if l > r:
        return 0
    if cache[l][r] is None:
        a, x = A[r - l]
        cache[l][r] = max(a * abs(x - l) + dp(l + 1, r), a * abs(x - r) + dp(l, r - 1))
    return cache[l][r]


print(dp(0, N - 1))
```

```python
# s470999423
import sys

stdin = sys.stdin
sys.setrecursionlimit(10**6)
ns = lambda: stdin.readline().rstrip()
ni = lambda: int(stdin.readline().rstrip())
nm = lambda: map(int, stdin.readline().split())
nl = lambda: list(map(int, stdin.readline().split()))

n = ni()
a = nl()
lis = [(e, i) for i, e in enumerate(a)]
lis.sort()
dp = [[-1]*n for _ in range(n)]

def solve(l, r):
    if l > r:
        return 0
    if dp[l][r] >= 0:
        return dp[l][r]
    idx = r - l
    e, i = lis[idx]
    dp[l][r] = max(abs(i-l)*e + solve(l+1, r), abs(r-i)*e + solve(l, r-1))
    return dp[l][r]

print(solve(0, n-1))
```

### cluster 8: 0% of solutions | same approach? [ ]

`a:__next__ a:sort b:abs b:enumerate b:max c:comprehension c:dict c:for c:generator c:lambda c:maxmin c:nested_loop c:sort f:clipboard.get m:clipboard`

```python
# s818692693
import sys

input_methods=['clipboard','file','key']
using_method=0
input_method=input_methods[using_method]

IN=lambda : map(int, input().split())
mod=1000000007

#+++++

def main():
	n = int(input())
	al = list(IN())
	#b , c = IN()
	#s = input()
	tl=[(v,i+1) for i,v in enumerate(al)]
	tl.sort(reverse=True)
	#print(tl)
	th = lambda f,t:100000*f + t
	fh = lambda hv : (hv//100000, hv%100000)
	
	ss = th(1,n)
	dd={ss:0}
	for uresisa, pos in tl:
		ndd={}
		for dk in dd:
			pu=dd[dk]
			f, t =fh(dk)
			temp_dkf = uresisa*abs(f-pos)+pu
			h=th(f+1, t)
			if h not in ndd:
				ndd[h] = temp_dkf
			else:
				ndd[h] = max(ndd[h], temp_dkf)
			
			temp_dkt = uresisa*abs(t-pos)+pu
			h=th(f, t-1)
			if h not in ndd:
				ndd[h]=temp_dkt
			else:
				ndd[h]=max(ndd[h], temp_dkt)
		else:
			dd=ndd
			#for d in dd:
			#	print(d, dd[d])
			
	rr=0
	for d in dd:
		rr=max(rr, dd[d])
	return rr
			
	
	
	
#+++++
isTest=False

def pa(v):
	if isTest:
		print(v)
		
def input_clipboard():
	import clipboard
	input_text=clipboard.get()
	input_l=input_text.splitlines()
	for l in input_l:
		yield l

if __name__ == "__main__":
	if sys.platform =='ios':
		if input_method==input_methods[0]:
			ic=input_clipboard()
			input = lambda : ic.__next__()
		elif input_method==input_methods[1]:
			sys.stdin=open('inputFile.txt')
		else:
			pass
		isTest=True
	else:
		pass
		#input = sys.stdin.readline
			
	ret = main()
	if ret is not None:
		print(ret)
```

### cluster 9: 0% of solutions | same approach? [ ]

`a:_sum a:add b:abs b:max b:sorted c:bitwise c:class c:comprehension c:for c:maxmin c:nested_loop c:sort c:while`

```python
# s314484471
class BIT():
    def __init__(self, n):
        self.size = n
        self.bit = [0] * (n + 1)

    def _sum(self, i):
        s = 0
        while i > 0:
            s += self.bit[i]
            i -= i & -i
        return s

    def add(self, i, val):
        i += 1
        while i <= self.size:
            self.bit[i] += val
            i += i & -i

    def get_sum(self, l, r):
        return self._sum(r) - self._sum(l)


n = int(input())
a = list(map(int, input().split()))
bit = BIT(n)
for i in range(n):
    bit.add(i, a[i])

a = [[a[i], i] for i in range(n)]
a = sorted(a, reverse=True)
INF = 10 ** 18

l = 0
r = n - 1
dp = [[-INF] * (n + 1) for i in range(n + 1)]
dp[0][0] = 0
for ind in range(n):
    val, i = a[ind]
    # left
    for j in range(n):
        dp[ind + 1][j + 1] = max(dp[ind][j] + abs(i - j) * val, dp[ind + 1][j + 1])
    # right
    for j in range(n):
        r_cnt = ind - j
        dp[ind + 1][j] = max(dp[ind][j] + abs(n - i - r_cnt - 1) * val, dp[ind + 1][j])

print(max(dp[-1]))
```

### cluster 10: 0% of solutions | same approach? [ ]

`a:appendleft a:pop b:abs b:enumerate b:sorted c:comprehension c:for c:nested_loop c:slice c:slice_step c:sort c:while f:collections.deque m:collections`

```python
# s231660806
from collections import deque

N = int(input())
A = sorted([(int(j),i) for i, j in enumerate(input().split())])[::-1]
d = deque([(0,0)])
dp = [[0 for _ in range(N + 1)] for _ in range(N + 1)]
while(len(d)>0):
    i, j = d.pop()
    if i + j > N - 1:
        continue
    tmp = dp[i][j] + A[i+j][0] * abs(A[i+j][1] - i)
    if tmp > dp[i+1][j]:
        if dp[i+1][j] == 0:
            d.appendleft((i+1,j))
        dp[i+1][j] = tmp
    tmp = dp[i][j] + A[i+j][0] * abs(A[i+j][1] - N + j + 1)
    if tmp > dp[i][j+1]:
        if dp[i][j+1] == 0:
            d.appendleft((i,j+1))
        dp[i][j+1] = tmp
        
ans = -1
for i in range(N):
    for j in range(N):
        if dp[i][j] > ans:
            ans = dp[i][j]
print(ans)
```

### cluster 11: 0% of solutions | same approach? [ ]

`a:copy a:sort c:for c:sort f:numpy.append f:numpy.arange f:numpy.concatenate f:numpy.max f:numpy.maximum f:numpy.zeros m:numpy`

```python
# s014263286
import sys
import numpy as np

sys.setrecursionlimit(10 ** 9)
#def input():
#    return sys.stdin.readline()[:-1]

N = int(input())
#X, Y = map(int,input().split())
A = list(map(int,input().split()))

B = []
for i in range(N):
    B.append([A[i], i])
B.sort(reverse=True)

#dp = [[0 for _ in range(N+2)] for _ in range(N+2)]
#for x in range(1,N+2):
#    for y in range(1,N+2):
##        print(act,i)
#        dp[x][y] = max(dp[x-1][y] + B[y][0] * (B[y][1] - 0 - (x-2))
#                    , dp[x][y-1] + B[y][0] * (N - 1 - B[y][1] - (y-2)))
        
dp = np.zeros(1, dtype=int)
zero = np.zeros(1, dtype=int)
for act, i in B:
    prev = dp.copy()
    dp = np.append(dp,[0])
    l = len(prev)
        
    right = np.arange((N-1-i)*act,(N-1-i)*act - (act*(l)),-act)
    left = np.arange(i*act-(act*(l-1)),(i+1)*act,act)
#    print(left,right,prev,dp)
    np.maximum(np.concatenate([prev + left, zero]),
               np.concatenate([zero, prev + right]),
               out = dp)
#    print(dp)

print(np.max(dp))
```

### cluster 12: 0% of solutions | same approach? [ ]

`a:copy b:abs b:max b:sorted c:for c:lambda c:maxmin c:nested_loop c:slice c:slice_step c:sort`

```python
# s304223571
# -*- coding: utf-8 -*-

N=int(input())
As=list(map(int, input().split()))

inds=sorted(range(len(As)), key=lambda k: As[k])[::-1]
#ds=[[0 for j in range(N+1-i)] for i in range(N+1)]

ds=[0]
for xy in range(1,N+1):
    i=inds[xy-1]
    a=As[i]
    nds=[0]*(xy+1)
    nds[-1]=ds[-1]+a*(i-(xy-1))
    nds[0]=ds[0]+a*(N-xy-i)

    for x in range(1,xy):
        y=xy-x
        c1=ds[x-1]+a*abs(i-(x-1))
        c2=ds[x]+a*abs(N-y-i)
        nds[x]=max(c1,c2)
    ds=nds.copy()
    #print(ds)


print(max(ds))
#print(ds)
#print(inds)
```

### cluster 13: 0% of solutions | same approach? [ ]

`a:extend b:abs b:enumerate b:max b:sorted c:comprehension c:dict c:for c:maxmin c:nested_loop c:sort m:collections`

```python
# s022509829
import sys
input = sys.stdin.readline
from collections import deque

N = int(input())
#A = list(map(int, input().split()))
A = [(a, i) for i, a in enumerate(map(int, input().split()))]
A = sorted(A, reverse=True)

values = []
num_indcies = {}
for i, a in enumerate(A):
    if not a in num_indcies:
        num_indcies[a] = [i]
        values.append(a)
    else:
        num_indcies[a].append(i)

values = sorted(values, reverse=True)
ans = 0
# indexの配列
dp_indices = []
for v in values:
    dp_indices.extend(num_indcies[v])


dp = [[0] * (N+1) for _ in range(N+1)]
for no, (a, pos) in enumerate(A):
    for i in range(no+1):
        j = no - i
        #k = dp_indices[i+j-2]
        #a = A[k]
        dp[i+1][j] = max(dp[i+1][j], dp[i][j] + a * (pos -i))
        dp[i][j+1] = max(dp[i][j+1], dp[i][j] + a * abs(pos - (N-1-j)))

ans = 0
for i in range(1, N+1):
    ans = max(ans, dp[i][N-i])
print(ans)
```

### cluster 14: 0% of solutions | same approach? [ ]

`a:findroot a:sort b:TypeError b:ValueError b:isinstance b:max c:class c:comprehension c:for c:maxmin c:nested_loop c:sort f:math.sqrt m:bisect m:collections m:copy m:heapq m:itertools m:math m:queue`

```python
# s868551679
import itertools
from collections import deque,defaultdict,Counter
from itertools import accumulate
import bisect
from heapq import heappop,heappush,heapify
import math
from copy import deepcopy
import queue
#import sympy as syp(素因数分解とか)
Mod = 1000000007
  
def sieve_of_eratosthenes(n):
    if not isinstance(n,int):
        raise TypeError("n is not int")
    if n<2:
        raise ValueError("n is not effective")
    prime = [1]*(n+1)
    for i in range(2,int(math.sqrt(n))+1):
        if prime[i] == 1:
            for j in range(2*i,n+1):
                if j%i == 0:
                    prime[j] = 0
    res = []
    for i in range(2,n+1):
        if prime[i] == 1:
            res.append(i)
    return res

 
class UnionFind:
    def __init__(self,n):
        self.parent = [i for i in range(n+1)]
        self.rank = [0 for i in range(n+1)]
    
    def findroot(self,x):
        if x == self.parent[x]:
            return x
        else:
            y = self.parent[x]
            y = self.findroot(self.parent[x])
            return y
    
    def union(self,x,y):
        px = self.findroot(x)
        py = self.findroot(y)
        if px < py:
            self.parent[y] = px
        else:
            self.parent[px] = py
 
    def same_group_or_no(self,x,y):
        return self.findroot(x) == self.findroot(y)

def main():  #startline-------------------------------------------
    n = int(input())
    a = list(map(int, input().split()))
    anumlist = []
    for i in range(n):
        anumlist.append([a[i], i])
    anumlist.sort(reverse = True)
    dp = [[0] * (n + 1) for i in range(n+1)]
    for i in range(n):
        for j in range(n - i):
            dp[i + 1][j] = max(dp[i + 1][j], dp[i][j] + anumlist[i + j][0] * (anumlist[i + j][1] - i))
            dp[i][j + 1] = max(dp[i][j+1],dp[i][j] + anumlist[i + j][0] * ((n - 1 - j) - anumlist[i + j][1]))
            
    ans = 0
    for i in range(n+1):
        ans = max(ans, dp[i][n - i])
    print(ans)
if __name__ == "__main__":
    main() #endline===============================================
```

### cluster 15: 0% of solutions | same approach? [ ]

`a:get a:keys b:abs b:max b:sorted c:comprehension c:dict c:for c:maxmin c:nested_loop c:sort c:while f:collections.Counter m:collections`

```python
# s081893619
n = int(input())
a = list(map(int,input().split()))
from collections import Counter
dp = [[0 for _ in range(n+1)] for _ in range(n)]
cnt = Counter()
dic= {}
for i in range(n):
    if dic.get(a[i]) is None:
        dic[a[i]] = [i]
    else:
        dic[a[i]] += [i]
    cnt[a[i]]+=1

def maximize(rang, pos):
    lb_rang = 0
    ub_rang = len(rang) - 1
    lb_pos = 0
    ub_pos = len(pos) - 1
    ret= 0 
    while lb_rang <= ub_rang:
        if abs(rang[lb_rang]-pos[ub_pos]) < abs(rang[ub_rang]-pos[lb_pos]):
            ret += abs(rang[ub_rang]-pos[lb_pos])
            ub_rang -= 1
            lb_pos += 1
        else:
            ret += abs(rang[lb_rang]-pos[ub_pos]) 
            lb_rang += 1
            ub_pos -= 1
    return ret

sorted_keys = sorted(cnt.keys())
acm=0
for x in sorted_keys:
    num = cnt[x]
    for i in range(n):
        if i + acm + num <= n:
            if acm == 0:
                dp[i][acm+num] = x*maximize(list(range(i,i+num)), dic[x])
            else:
                for j in range(i,i+num+1):
                    #print(f"dp[{i}][{acm}+{num}] = max(dp[{i}][{acm}+{num}],dp[{j}][{acm}] + {x}*maximize(list(range({i},{j}))+list(range({j}+{acm},{i}+{acm}+{num})), dic[{x}]))")
                    #print(j,acm,dp[j][acm])
                    dp[i][acm+num] = max(dp[i][acm+num],dp[j][acm] + x*maximize(list(range(i,j))+list(range(j+acm,i+acm+num)), dic[x]))
    acm += num

print(max(dp[0]))
```

### cluster 16: 0% of solutions | same approach? [ ]

`a:insert a:items b:abs b:max b:sorted c:comprehension c:dict c:for c:lambda c:maxmin c:nested_loop c:sort f:sys.stdout.writelines m:bisect m:datetime m:math`

```python
# s329934670
from sys import stdin, stdout
import math
import bisect
import datetime

n = int(stdin.readline().strip())
arr = list(map(int, stdin.readline().strip().split()))
arr.insert(0,0)
d={}
for i in range(len(arr)):
    d[i] = arr[i]
arr = sorted(d.items(), key=lambda a: a[1])

dp = [[0 for i in range(2005)] for j in range(2005)]

for i in range(1, n + 1):
    dp[i][i]=arr[1][1]*abs(arr[1][0]-i)

for l in range(2, n + 1):
    pos, val = arr[l]
    for left in range(1, n - l + 2):
        right = left + l - 1
        dp[left][right] = max(dp[left + 1][right] + val * abs(pos - left), dp[left][right - 1] + val * abs(pos - right))

stdout.writelines(str(dp[1][n]) + '\n')
```

### cluster 17: 1% of solutions | same approach? [ ]

`a:items a:values b:abs b:enumerate b:max b:sorted c:comprehension c:dict c:for c:lambda c:maxmin c:nested_loop c:slice c:slice_step c:sort c:ternary f:collections.defaultdict f:os.getenv m:collections m:os`

```python
# s195110268
import sys
sr = lambda: sys.stdin.readline().rstrip()
ir = lambda: int(sr())
lr = lambda: list(map(int, sr().split()))
from collections import defaultdict
def resolve():
    N = ir()
    A = sorted([[i+1, d] for i, d in enumerate(lr())], key=lambda x: x[1])[::-1]
    dp = defaultdict(lambda: -float('inf'))
    dp[0, 0] = 0
    for x in range(N):
        for y in range(N-x):
            i, d = A[x+y]
            dp[x+1, y] = max(dp[x, y]+d*(i-x-1), dp[x+1, y])
            dp[x, y+1] = max(dp[x, y]+d*(N-y-i), dp[x, y+1])
    ans = 0
    for i in range(N+1):
        ans = max(ans, dp[i, N-i])
    print(ans)
resolve()
```

```python
# s528876577
import os
import os
from collections import defaultdict

import sys

if os.getenv("LOCAL"):
    sys.stdin = open("_in.txt", "r")

sys.setrecursionlimit(10 ** 9)
INF = float("inf")
IINF = 10 ** 18
MOD = 10 ** 9 + 7


# MOD = 998244353

def argsort(li, key=None, reverse=False):
    return [i for _, i in sorted(
        [(a, i) for i, a in enumerate(li)], key=(lambda t: key(t[0])) if key else None, reverse=reverse
    )]


N = int(sys.stdin.buffer.readline())
A = list(map(int, sys.stdin.buffer.readline().split()))

order = argsort(A)[::-1]
dp = [defaultdict(int) for _ in range(N + 1)]
l = 0
r = N - 1
dp[0][l, r] = 0
for i, p in enumerate(order):
    for (l, r), v in dp[i].items():
        dp[i + 1][l + 1, r] = max(dp[i + 1][l + 1, r], v + A[p] * abs(p - l))
        dp[i + 1][l, r - 1] = max(dp[i + 1][l, r - 1], v + A[p] * abs(p - r))
print(max(dp[-1].values()))
```

### cluster 18: 0% of solutions | same approach? [ ]

`a:items b:abs b:max b:sorted c:dict c:for c:lambda c:maxmin c:nested_loop c:sort f:collections.defaultdict m:collections`

```python
# s922913949
from collections import defaultdict

#dpa[(0,0)] = 0

n = int(input())

a = list(map(int, input().split()))

d = {}
for i in range(n):
	d[i] = a[i]

dp = defaultdict(lambda: 0)

i = 0
x = 0
y = 0
maxr = 0
for k,v in sorted(d.items(), key=lambda x: -x[1]):
	i+=1
#	print(k,": ",v)
	for j in range(i+1):
		if j == 0:
			migi = 0
		else:
			migi = abs(n - j - k)*v
		
		if i - j == 0:
			hida = 0
		else:
			hida = abs(k - (i - j)+1)*v
		dp[(j,i-j)] = max(dp[(j-1,i-j)]+migi,dp[(j,i-j-1)]+hida)
		
		if i == n:
			maxr = max(maxr,dp[(j,i-j)])
#		print(j,i-j,k,hida,migi,dp[(j,i-j)])

print(maxr)
```

### cluster 19: 0% of solutions | same approach? [ ]

`a:join a:sort b:abs b:max b:min b:type c:comprehension c:for c:lambda c:maxmin c:nested_loop c:sort m:collections m:copy m:functools m:heapq m:itertools m:pprint`

```python
# s196096252
from collections import deque
from heapq import heapify,heappop,heappush,heappushpop
from copy import copy,deepcopy
from itertools import permutations,combinations
from collections import defaultdict,Counter
# from math import gcd,ceil,floor,factorial
# from fractions import gcd
from functools import reduce
from pprint import pprint

def myinput():
    return map(int,input().split())

def mylistinput(n):
    return [ list(myinput()) for _ in range(n) ]

def mycol(data,col):
    return [ row[col] for row in data ]

def mysort(data,col,reverse_flag):
    data.sort(key=lambda x:x[col],reverse=reverse_flag)
    return data

def mymax(data):
    M = -1*float("inf")
    for i in range(len(data)):
        m = max(data[i])
        M = max(M,m)
    return M

def mymin(data):
    m = float("inf")
    for i in range(len(data)):
        M = min(data[i])
        m = min(m,M)
    return m

def myoutput(ls,space=True):
    if space:
        if len(ls)==0:
            print(" ")
        elif type(ls[0])==str:
            print(" ".join(ls))
        elif type(ls[0])==int:
            print(" ".join(map(str,ls)))
        else:
            print("Output Error")
    else:
        if len(ls)==0:
            print("")
        elif type(ls[0])==str:
            print("".join(ls))
        elif type(ls[0])==int:
            print("".join(map(str,ls)))
        else:
            print("Output Error")

n = int(input())
a = list(myinput())

ls = []
for i in range(n):
    ls.append([ i,a[i] ])
ls = mysort(ls,1,True)
# print(ls)

dp = [ [0]*(n+1) for _ in range(n+1) ]
# dp[i][l]: Aが大きい方からi番目まで決め，左へ移動した個数がl個である時の，スコアの最大値

for i in range(n):
    f = ls[i][0]
    A = ls[i][1]
    for l in range(i+1):
        #
        # 【このi番目を右へ寄せる場合（左へ寄せない場合）】
        # 移動先t
        t = n - i + l - 1
        # スコア
        s = A*abs(t-f)
        # dpテーブルの要素としての更新候補
        dp1 = dp[i][l] + s
        # 既に入っている値より大きければ更新
        if dp1 > dp[i+1][l]:
            dp[i+1][l] = dp1
        #
        # 【このi番目を左へ寄せる場合】
        # 移動先t
        t = l
        # スコア
        s = A*abs(t-f)
        # dpテーブルの要素としての更新候補
        dp2 = dp[i][l] + s
        #
        # 既に入っている値より大きければ更新
        if dp2 > dp[i+1][l+1]:
            dp[i+1][l+1] = dp2
# pprint(dp)

print(max(dp[n]))
```

### cluster 20: 0% of solutions | same approach? [ ]

`a:join a:sort b:abs b:max c:comprehension c:for c:maxmin c:nested_loop c:sort c:while f:bisect.bisect_left m:bisect m:collections`

```python
# s466709619
import sys,collections as cl,bisect as bs
sys.setrecursionlimit(100000)
input = sys.stdin.readline
mod = 10**9+7
Max = sys.maxsize
def l(): #intのlist
    return list(map(int,input().split()))
def m(): #複数文字
    return map(int,input().split())
def onem(): #Nとかの取得
    return int(input())
def s(x): #圧縮
    a = []
    if len(x) == 0:
        return []
    aa = x[0]
    su = 1
    for i in range(len(x)-1):
        if aa != x[i+1]:
            a.append([aa,su])
            aa = x[i+1]
            su = 1
        else:
            su += 1
    a.append([aa,su])
    return a
def jo(x): #listをスペースごとに分ける
    return " ".join(map(str,x))
def max2(x): #他のときもどうように作成可能
    return max(map(max,x))
def In(x,a): #aがリスト(sorted)
    k = bs.bisect_left(a,x)
    if k != len(a) and a[k] ==  x:
        return True
    else:
        return False

def pow_k(x, n):
    ans = 1
    while n:
        if n % 2:
            ans *= x
        x *= x
        n >>= 1
    return ans

"""
def nibu(x,n,r):
    ll = 0
    rr = r
    while True:
        mid = (ll+rr)//2

    if rr == mid:
        return ll
    if (ここに評価入れる):
        rr = mid
    else:
        ll = mid+1
"""

n = onem()

a = l()

aa = [[a[i],i] for i in range(n)]

aa.sort(reverse = True)

dp = [[0 for i in range(n+1)] for j in range(n+1)]

for i in range(1,n+1):
    on = aa[i-1]
    for j in range(i+1):
        if j-1 >= 0:
            dp[i-j][j] = max(dp[i-j][j-1] + on[0] * abs(on[1] - (n-1 - (j - 1))),dp[i-j][j])
            """
            if i == 1:
                print(dp[i-j][j-1] + on[0] * abs(on[1] - j),dp[i-j][j])
            """
        if i-j-1 >= 0:
            #dp[i-j][j] = max(dp[i-j][j],dp[i-j-1][j] + on[0] * abs(on[1] - (n-1 - (i-j))))
            dp[i-j][j] = max(dp[i-j][j],dp[i-j-1][j] + on[0] * abs(on[1] - (i-j-1)))
            """
            if i == 1:
                print(on,(n-1 - (i-j)),n-1,i-j)
                print(dp[i-j-1][j],on[0] * abs(on[1] - (n-1 - (i-j))))
                print(dp[i-j][j],dp[i-j-1][j] + on[0] * abs(on[1] - (i-j-1)))
            """

ma = 0    
for i in range(n+1):
    ma = max(ma,dp[n-i][i])
print(ma)
```

### cluster 21: 0% of solutions | same approach? [ ]

`a:join b:max b:sorted c:comprehension c:for c:maxmin c:nested_loop c:recursion c:sort c:ternary`

```python
# s038608571
def i1str():
    return input()


def istrs(n=None):
    if n is None:
        return input().split()
    a = []
    for _ in range(n):
        a.append(istrs())
    return a


def i1num():
    return int(input())


def inums(n=None):
    if n is None:
        return list(map(int, input().split()))
    a = []
    for _ in range(n):
        a.append(inums())
    return a


def ostrs(l, sp=" "):
    print(sp.join(l))


def onums(l, sp=" "):
    print(sp.join(map(str, l)))


def solve(n, aii):
    dp = [[0 for _ in range(n+1)] for _ in range(n+1)]

    for x in range(n+1):
        for y in range(n+1-x):
            if x == y == 0:
                continue
            ai, i = aii[n-x-y]
            dp[x][y] = max(dp[x-1][y] + ai * (i-x+1) if x > 0 else 0,
                           dp[x][y-1] + ai * (n-y-i) if y > 0 else 0)

    res = 0
    for x in range(n+1):
        if dp[x][n-x] > res:
            res = dp[x][n-x]
    return res


if __name__ == "__main__":
    n = i1num()
    a = inums()
    aii = sorted((a[i], i)for i in range(n))
    print(solve(n, aii))
```

### cluster 22: 0% of solutions | same approach? [ ]

`a:keys a:pop a:sort a:values b:abs b:max c:comprehension c:dict c:for c:maxmin c:nested_loop c:sort f:collections.defaultdict m:collections`

```python
# s158051590
from collections import defaultdict
n = int(input())
a = list(map(int,input().split()))
infants = []
for i in range(n):
    infants.append((a[i],i))
infants.sort()
dp = [defaultdict(int) for _ in range(n+1)]
dp[0][0] = 0
for i in range(n):
    score,initial = infants.pop()
    for right in dp[i].keys():
        dp[i+1][right] = max(dp[i][right]+abs(initial-(i-right))*score,dp[i+1][right])
        dp[i+1][right+1] = max(dp[i][right]+abs((n-1-right)-initial)*score,dp[i+1][right+1])
print(max(dp[n].values()))
```

### cluster 23: 0% of solutions | same approach? [ ]

`a:make_dp_container a:make_ordered a:run a:update b:abs b:enumerate b:max b:reversed b:sorted c:class c:for c:lambda c:maxmin c:nested_loop c:sort m:bisect m:math m:pprint`

```python
# s825859994
#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
sys.setrecursionlimit(10**7)
from pprint import pprint as pp
from pprint import pformat as pf

import math
#from sortedcontainers import SortedList, SortedDict, SortedSet # no in atcoder
import bisect


class Solver:

    def __init__(self, n, students):
        self.n = n
        self.students = students
        self.ordered = self.make_ordered() # var[i] = (active, pos), dec ordered
        self.dp = self.make_dp_container() # var[l][r] = max ans

    def make_ordered(self):
        ordered = [None] * self.n
        for i, active in enumerate(self.students):
            pos = i
            #pos = i + 1
            ordered[i] = (active, pos)
        ordered = sorted(ordered, key=lambda tpl: tpl[0])
        ordered = list(reversed(ordered))
        return ordered

    def make_dp_container(self):
        dp = [None] * (self.n + 1)
        for i, _ in enumerate(dp):
            dp[i] = [0] * (self.n + 1)
        return dp

    def run(self):
        for s, (active, pos) in enumerate(self.ordered):
            for l in range(s + 1):
                v = active * abs(pos - l)
                self.update(s + 1, l + 1, self.dp[s][l] + v)
                r = s - l
                r_key = self.n - 1 - r
                v = active * abs(pos - r_key)
                self.update(s + 1, l, self.dp[s][l] + v)
        #print('self.dp') # debug
        #print(self.dp) # debug
        ans = max(self.dp[-1])
        return ans

    def update(self, s, l, value):
        self.dp[s][l] = max(self.dp[s][l], value)


if __name__ == '__main__':
    n = int(input())
    students = list(map(int, input().split()))
    ans = Solver(n, students).run()
    #print('ans') # debug
    print(ans)

    #print('\33[32m' + 'end' + '\033[0m') # debug
```

### cluster 24: 0% of solutions | same approach? [ ]

`a:max b:abs b:enumerate b:sorted c:comprehension c:for c:slice c:sort f:numpy.arange f:numpy.maximum f:numpy.zeros m:numpy`

```python
# s548538965
import numpy as np

n = int(input())
A = list(map(int, input().split()))

babies = sorted([(activity, index) for index, activity in enumerate(A, 1)], reverse=True)

DP = np.zeros(n+1, dtype=np.int64)
position = np.arange(1, n+1, dtype=np.int64)

for filled, (activity, index) in enumerate(babies, 1):
    to_left = DP[:filled] + abs((position[:filled]-index)*activity)
    to_right = DP[:filled] + abs((position[-filled:]-index)*activity)
    DP[1:filled+1] = np.maximum(DP[1:filled+1], to_left)
    DP[:filled] = np.maximum(DP[:filled], to_right)

print(DP.max())
```

### cluster 25: 0% of solutions | same approach? [ ]

`a:max b:enumerate c:comprehension c:for f:heapq.heappop f:heapq.heappush f:numpy.abs f:numpy.arange f:numpy.full f:numpy.maximum m:heapq m:math m:numpy`

```python
# s893795127
from heapq import heappush, heappop
from math import inf

import numpy as np


n = int(input())
A = []
[heappush(A, (-v, i)) for i, v in enumerate(map(int, input().split()), 1)]
dp = np.full((n + 1, n + 1), -inf, dtype=int)
dp[0, 0] = 0

for i in range(n):
    v, j = heappop(A)
    v = -v
    dp[i + 1, 1:] = dp[i, :-1] + v * np.abs(j - np.arange(1, n + 1))
    dp[i + 1, :-1] = np.maximum(dp[i, :-1] + v * np.abs(j - np.arange(n - i, n + n - i)), dp[i + 1, :-1])

print(dp[-1,].max())
```

### cluster 26: 0% of solutions | same approach? [ ]

`a:pop a:sort b:abs b:dict b:max c:comprehension c:dict c:for c:maxmin c:nested_loop c:sort c:while m:math`

```python
# s303944184
# -*- coding: utf-8 -*-

import math
    
def abs(num):
    if num < 0:
        return -num
    else:
        return num

def abc163e(n, a):
    hap_dict = dict()
    hap_list = []
    for elem in range(n):
        if a[elem] in hap_dict:
            hap_dict[a[elem]].append(elem)
        else:
            tmp_list = [elem]
            hap_dict[a[elem]] = tmp_list
            hap_list.append(a[elem])
    
    hap_list.sort(reverse=True)

    left = 0
    right = n-1

    num = 0
    dp = [[0 for re in range(n+1)] for le in range(n+1)]
    for hap in hap_list:
        pos_list = hap_dict[hap]

        while len(pos_list) != 0:
            tgt = pos_list.pop()

            num += 1

            for left in range(num+1):
                right = num-left
                if left == num: # left end
                    dp[left][right] = dp[left-1][right] + hap * abs(tgt-left+1)
                elif left == 0: # right end
                    dp[left][right] = dp[left][right-1] + hap * abs(n-right-tgt)
                else:
                    left_dp = dp[left-1][right] + hap * abs(tgt-left+1)
                    right_dp = dp[left][right-1] + hap * abs(n-right-tgt)
                    dp[left][right] = max(left_dp, right_dp)
                #print("[",str(left),"][",str(right),"]=",str(dp[left][right]))

    ans_list = []
    for i in range(num+1):
        ans_list.append(dp[i][num-i])
    return max(ans_list)

###
# main
if(__name__ == '__main__'):
    # input
    n = int(input())
    a = list(map(int, input().split(" ")))

    ans = abc163e(n, a)

    # output
    print(ans)
    
# else:
    # do nothing
```

### cluster 27: 1% of solutions | same approach? [ ]

`a:pop a:sort b:max b:zip c:comprehension c:for c:lambda c:maxmin c:nested_loop c:sort`

```python
# s571041033
N = int(input())
a = list(map(int, input().split()))

A =[] 

for i in range(N):
  A.append([i+1,a[i]])


A.sort(key=lambda x: x[1], reverse=True)

dp = []
for i in range(N+1,-1,-1):
  dp.append([0] * (i+1))

for i in range(N+1):
  for x in range(i+1):
    y = i - x
    if x == 0 and y == 0:
      dp[x][y] = 0
    
    elif x == 0:
      dp[x][y] = dp[x][y-1] + A[y-1][1]*((N-y+1) - (A[y-1][0]))


    elif y == 0:
      dp[x][y] = dp[x-1][y] + A[x-1][1]*((A[x-1][0]) - x )


    else:
      dp[x][y] = max(dp[x][y-1] + A[x+y-1][1]*((N-y+1) - (A[x+y-1][0])) , dp[x-1][y] + A[x+y-1][1]*((A[x+y-1][0]) - x ))

ans = 0
for x in range(N+1):
  y = N - x
  ans = max(ans,dp[x][y])
  
print(ans)
```

```python
# s723829299
n=int(input())
a=list(map(int,input().split()))
a=list(zip(range(n),a))#[index,a]の配列
a.sort(key=lambda x:x[1])#aの昇順で並べる
dp=[[0 for i in range(n+1)]for j in range(n+1)] #dp[x][y]:=左にx、右にy人並べたときの最大値
ans=0
for k in range(n):# k人目まで終了、k+1人目に対して
  i,ai=a.pop()#aの大きいものから取り出す
  dp[k+1][0]=dp[k][0]+ai*(i-k)
  dp[0][k+1]=dp[0][k]+ai*(n-k-1-i)
  for l in range(k):#右にl+1人並べたとき
    dp[k-l][l+1]=max(dp[k-l-1][l+1]+ai*(i-k+l+1),dp[k-l][l]+ai*(n-l-1-i))
for k in range(n+1):
  ans=max(ans,dp[k][n-k])

print(ans)
```

### cluster 28: 0% of solutions | same approach? [ ]

`a:sort b:abs b:bool b:max c:comprehension c:for c:lambda c:maxmin c:nested_loop c:sort c:ternary`

```python
# s201788005
# -*- coding: utf-8 -*-
import sys
sys.setrecursionlimit(10**9)
INF=10**18
MOD=10**9+7
input=lambda: sys.stdin.readline().rstrip()
YesNo=lambda b: bool([print('Yes')] if b else print('No'))
YESNO=lambda b: bool([print('YES')] if b else print('NO'))
int1=lambda x:int(x)-1

def main():
    N=int(input())
    A=list(map(int,input().split()))
    B=[(A[i],i) for i in range(N)]
    B.sort(key=lambda t: -t[0])
    dp=[[0]*(N+1) for _ in range(N+1)]
    ans=0
    for i in range(N):
        for x in range(i+1):
            y=i-x
            dp[x+1][y]=max(dp[x+1][y],dp[x][y]+B[i][0]*abs(B[i][1]-x))
            dp[x][y+1]=max(dp[x][y+1],dp[x][y]+B[i][0]*abs(N-1-y-B[i][1]))
            ans=max(ans,dp[x+1][y],dp[x][y+1])
    print(ans)

if __name__ == '__main__':
    main()
```

### cluster 29: 0% of solutions | same approach? [ ]

`a:sort b:abs b:enumerate b:max b:zip c:comprehension c:maxmin c:recursion c:sort m:bisect m:collections m:copy m:functools m:heapq m:itertools m:math m:operator m:re m:string`

```python
# s887383615
import sys, re
from collections import deque, defaultdict, Counter
from math import ceil, sqrt, hypot, factorial, pi, sin, cos, radians, gcd
from itertools import accumulate, permutations, combinations, product, groupby
from operator import itemgetter, mul
from copy import deepcopy
from string import ascii_lowercase, ascii_uppercase, digits
from bisect import bisect, bisect_left
from heapq import heappush, heappop
from functools import reduce
def input(): return sys.stdin.readline().strip()
def INT(): return int(input())
def MAP(): return map(int, input().split())
def LIST(): return list(map(int, input().split()))
def ZIP(n): return zip(*(MAP() for _ in range(n)))
sys.setrecursionlimit(10 ** 9)
INF = float('inf')
mod = 10 ** 9 + 7

N = INT()
A = LIST()

L = [[x, i] for i, x in enumerate(A)]
L.sort()
dp = [[-1]*N for _ in range(N)]

def rec(l, r):
	if l > r:
		return 0
	if dp[l][r] >= 0:
		return dp[l][r]
	idx = r-l  # 次に選ぶ幼児
	val, i = L[idx]
	dp[l][r] = max(abs(i-l)*val + rec(l+1, r), abs(r-i)*val + rec(l, r-1))
	return dp[l][r]

print(rec(0, N-1))
```

### cluster 30: 3% of solutions | same approach? [ ]

`a:sort b:abs b:enumerate b:max c:comprehension c:for c:lambda c:maxmin c:nested_loop c:sort m:bisect m:collections m:heapq m:itertools m:math`

```python
# s860688400
import bisect, collections, copy, heapq, itertools, math, string
import sys
def I(): return int(sys.stdin.readline().rstrip())
def MI(): return map(int, sys.stdin.readline().rstrip().split())
def LI(): return list(map(int, sys.stdin.readline().rstrip().split()))
def S(): return sys.stdin.readline().rstrip()
def LS(): return list(sys.stdin.readline().rstrip().split())

N = I()
A = LI()
A_tup = [(0, 0)] * N
for i in range(N):
    A_tup[i] = (A[i], i)
A_tup.sort(reverse=True)

dp = [[0] * (N + 1) for i in range(N + 1)]
dp[0][0] = 0
for i in range(N):
    pi = A_tup[i][1]
    for j in range(i + 1):
        k = i - j
        dp[i + 1][j + 1] = max(dp[i + 1][j + 1], dp[i][j] + (pi - j) * A_tup[i][0])
        dp[i + 1][j] = max(dp[i + 1][j], dp[i][j] + (N - k - 1 - pi) * A_tup[i][0])

ans = 0
for i in range(N):
    ans = max(ans, dp[N][i])
print(ans)
```

```python
# s476377060
import sys
import math
from collections import defaultdict
from bisect import bisect_left, bisect_right

sys.setrecursionlimit(10**7)
def input():
    return sys.stdin.readline()[:-1]

mod = 10**9 + 7

def I(): return int(input())
def LI(): return list(map(int, input().split()))
def LIR(row,col):
    if row <= 0:
        return [[] for _ in range(col)]
    elif col == 1:
        return [I() for _ in range(row)]
    else:
        read_all = [LI() for _ in range(row)]
        return map(list, zip(*read_all))

#################

N = I()
A = LI()

Anew = []
for i in range(N):
    Anew.append((A[i],i))
Anew.sort(key=lambda x:(-x[0],x[1]))

dp = [[0]*(N+1) for _ in range(N+1)]
for i in range(N):
    for j in range(N):
        if i == 0 and j == 0:
            continue
        if i+j > N:
            continue
        elif i == 0:
            dp[i][j] = dp[i][j-1] + abs(Anew[j-1][1]-(N-j))*Anew[j-1][0]
        elif j == 0:
            dp[i][j] = dp[i-1][j] + abs(Anew[i-1][1]-(i-1))*Anew[i-1][0]
        else:
            val1 = dp[i][j-1] + abs(Anew[i+j-1][1]-(N-j))*Anew[i+j-1][0]
            val2 = dp[i-1][j] + abs(Anew[i+j-1][1]-(i-1))*Anew[i+j-1][0]
            dp[i][j] = max(val1,val2)

ans = 0
for i in range(N):
    if dp[i][N-i] >= ans:
        ans = dp[i][N-i]

print(ans)
```

### cluster 31: 0% of solutions | same approach? [ ]

`a:sort b:abs b:max b:round c:comprehension c:for c:maxmin c:nested_loop c:recursion c:sort m:bisect m:collections m:copy m:decimal m:heapq m:itertools m:math m:time`

```python
# s068749931
from heapq import *
import sys
from collections import *
from itertools import *
from decimal import *
import copy
from bisect import *
import time
import math
def gcd(a,b):
    if(a%b==0):return(b)
    return (gcd(b,a%b))
N=int(input())
A=list(map(int,input().split()))
A=[[A[i],i] for i in range(N)]
A.sort(reverse=True)
dp=[[0 for i in range(N+1)] for _ in range(N+1)]
for n in range(N):
    a,p=A[n]
    for x in range(1,n+2):
        y=n+1-x
        dp[x][y]=max(dp[x][y],dp[x-1][y]+round(abs(x-1 - p))*a)
    for y in range(1,n+2):
        x=n+1-y
        dp[x][y]=max(dp[x][y],dp[x][y-1]+round(abs(N-y - p))*a)
    #print(dp)
print(max([dp[x][y] for x in range(N+1) for y in range(N+1) if x+y==N]))
```

### cluster 32: 0% of solutions | same approach? [ ]

`a:sort b:abs b:max c:comprehension c:lambda c:maxmin c:recursion c:sort f:time.time m:time`

```python
# s279061202
import sys
import time

t = time.time()

n = int(input())
a = list(map(int, input().split(' ')))
b = list(range(n))
b.sort(key=lambda x: -a[x])
# print("b after:", b)
# print(list(map(lambda x:a[x],b)))
# print(time.time()-t)

cache = [[-1 for x in range(n)] for y in range(n)]
# print(cache)


def dfs(left, right):
    if left > right:
        return 0
    if cache[left][right] != -1:
        return cache[left][right]
    which = n-(right-left+1)
    ans1 = dfs(left+1, right)+abs(left-b[which])*a[b[which]]
    ans2 = dfs(left, right-1)+abs(right-b[which])*a[b[which]]
    cache[left][right] = max(ans1, ans2)
    return cache[left][right]


sys.setrecursionlimit(2010)
print(dfs(0, n-1))
```

### cluster 33: 0% of solutions | same approach? [ ]

`a:sort b:chr b:max b:ord b:sum c:comprehension c:for c:global c:maxmin c:nested_loop c:sort m:bisect m:collections m:copy m:heapq m:itertools m:math m:random`

```python
# s563397115
def examA():
    R = I()
    ans = R*2*3.141592
    print(ans)
    return

def examB():
    N, M = LI()
    A = LI()
    S = sum(A)
    if N>=S:
        ans = N-S
    else:
        ans = -1
    print(ans)
    return

def examC():
    N = I()
    A = LI()
    ans = [0]*N
    for i in range(N-2,-1,-1):
        ans[A[i]-1] +=1
    for v in ans:
        print(v)
    return

def examD():
    N, K = LI()
    S = [0]*(N+2)
    for i in range(1,N+1):
        S[i+1] = S[i] + i
    #print(S)
    ans = 0
    for i in range(K,N+2):
        cur = (S[N+1] - S[N-i+1]) - (S[i] - S[0]) +1
        ans += cur
        ans %= mod
        #print(cur)

    print(ans)
    return

def examE():
    N = I()
    A = LI()
    S = [[]for _ in range(N)]
    for i in range(N):
        S[i] = [A[i],i]
    S.sort(reverse=True)
    #print(S)
    dp = [[0]*(N+1)for _ in range(N+1)]
    for i in range(N):
        s, x = S[i]
        for j in range(i+1):
            dp[i+1][j+1] = max(dp[i+1][j+1],dp[i][j] + s*(x-j))
            dp[i+1][j] = max(dp[i+1][j],dp[i][j] + s*(N-i-x+j-1))
            #print(N-i-x+j-1)
    ans = max(dp[-1])
    print(ans)
    #print(dp)
    return

def examF():
    N = I()
    C = LI()
    V = [[]for _ in range(N)]
    for _ in range(N-1):
        a, b = LI()
        a -= 1; b -= 1
        V[a].append(b)
        V[b].append(a)
    ans = 0

    print(ans)
    return

import sys,bisect,itertools,heapq,math,random
from copy import deepcopy
from heapq import heappop,heappush,heapify
from collections import Counter,defaultdict,deque
read = sys.stdin.buffer.read
readline = sys.stdin.buffer.readline
readlines = sys.stdin.buffer.readlines
def I(): return int(readline())
def LI(): return list(map(int,readline().split()))
def LSI(): return list(map(str,sys.stdin.readline().split()))
def LS(): return sys.stdin.readline().split()
def SI(): return sys.stdin.readline().strip()
global mod,mod2,inf,alphabet,_ep
mod = 10**9 + 7
mod2 = 998244353
inf = 10**18
_ep = 10**(-12)
alphabet = [chr(ord('a') + i) for i in range(26)]

sys.setrecursionlimit(10**7)

if __name__ == '__main__':
    examE()

"""
142
12 9 1445 0 1
asd dfg hj o o
aidn
"""
```

### cluster 34: 0% of solutions | same approach? [ ]

`a:sort b:enumerate b:max b:pow c:bitwise c:class c:comprehension c:for c:maxmin c:nested_loop c:sort c:while m:bisect m:collections m:math`

```python
# s871347417
import bisect,sys
import math
from collections import deque

def sRaw():
    return input().rstrip("\r")


def iRaw():
    return int(input())


def ssRaw():
    return input().split()


def isRaw():
    return list(map(int, ssRaw()))

INF = 1 << 29

DIV = (10**9) + 7

def mod_inv_prime(a, mod=DIV):
    return pow(a, mod-2, mod)


def mod_inv(a, b):
    r = a
    w = b
    u = 1
    v = 0
    while w != 0:
        t = r//w
        r -= t*w
        r, w = w, r
        u -= t*v
        u, v = v, u
    return (u % b+b) % b


def CONV_TBL(max, mod=DIV):
    fac, finv, inv = [0]*max, [0]*max, [0]*max
    fac[0] = fac[1] = 1
    finv[0] = finv[1] = 1
    inv[1] = 1
    for i in range(2, max):
        fac[i] = fac[i-1]*i % mod
        inv[i] = mod - inv[mod % i] * (mod//i) % mod
        finv[i] = finv[i-1]*inv[i] % mod

    class CONV:
        def __init__(self):
            self.fac =fac
            self.finv = finv
            pass

        def ncr(self, n, k):
            if(n < k):
                return 0
            if(n < 0 or k < 0):
                return 0
            return fac[n]*(finv[k]*finv[n-k] % DIV) % DIV
        
    return CONV()



sys.setrecursionlimit(200005)


def main():
    N = iRaw()
    As = isRaw()
    Ais = [(a,i) for i,a in enumerate(As)]
    Ais.sort(reverse=True)
    dp = [[0]*(N+1) for n in range(N+1)]
    for sidx,ai in enumerate(Ais):
        a,i = ai
        sxy = sidx+1
        dp[0][sxy] = dp[0][sxy-1]+ a*(i-sidx)
        dp[sxy][0] = dp[sxy-1][0]+ a*(N-1-sidx -i)
        for x in range(1,sxy):
            c1 = dp[x-1][sxy-x]+ a*(N-x-i)
            c2 = dp[x][sxy-x-1]+ a*(i-(sidx-x))
            dp[x][sidx+1-x] = max(c1,c2)
    return max([dp[n][N-n] for n in range(N+1)])

if __name__ == "__main__":
    print(main())
```

### cluster 35: 0% of solutions | same approach? [ ]

`a:sort b:enumerate b:max b:reversed c:bitwise c:for c:maxmin c:nested_loop c:sort`

```python
# s525939445
N = int(input())
D = []
for i, a in enumerate(map(int, input().split())):
    D.append((a<<11) + i)
D.sort(reverse=True)
dp = [0]*(N+1)
for i, d in enumerate(D,start=1):
    x, a = d%(1<<11),d>>11
    for j in reversed(range(0, i+1)):
        res1 = dp[j-1]+a*(x-(j-1))*(j-1>=0)
        res2 = dp[j]+a*(N-(i-j)-x)*(j<=i-1)
        if res1>=res2: dp[j] = res1
        else: dp[j] = res2
print(max(dp))
```

### cluster 36: 1% of solutions | same approach? [ ]

`a:sort b:enumerate b:max c:comprehension c:lambda c:maxmin c:recursion c:sort`

```python
# s722920541
import sys
sys.setrecursionlimit(2000 * 2)
n = int(input())
a = list(map(int, input().split()))
a = [(i, v) for i, v in enumerate(a)]
a.sort(key=lambda x: x[1], reverse=True)

dp = [[-1] * (m + 1) for m in range(n + 1)]
# m: 何人選んだか, l: 左を選んだ人数
def f(m, l):
    if m == n: return 0
    if dp[m][l] != -1: return dp[m][l]
    r = n - m + l - 1
    i, v = a[m]
    if i >= l: dp[m + 1][l + 1] = f(m + 1, l + 1)
    if i <= r: dp[m + 1][l] = f(m + 1, l)
    return max(dp[m + 1][l + 1] + v * (i - l), dp[m + 1][l] + v * (r - i))
print(f(0, 0))
```

```python
# s540799270
import sys
input = sys.stdin.readline
sys.setrecursionlimit(10**7)

n = int(input())
A = list(map(int, input().split()))
L = [(a, i) for i, a in enumerate(A)]
L.sort(reverse=True)
dp = [[-1]*n for _ in range(n)]
def dfs(l, r):
    i = (n-1-r) + l
    a, idx = L[i]
    if i == n-1:
        res = max(idx-l, r-idx) * a
        return res
    if dp[l][r] != -1:
        return dp[l][r]
    res = max((idx-l)*a + dfs(l+1, r), (r-idx)*a + dfs(l, r-1))
    dp[l][r] = res
    return res
ans = dfs(0, n-1)
print(ans)
```

### cluster 37: 0% of solutions | same approach? [ ]

`a:sort b:enumerate c:comprehension c:for c:lambda c:slice c:sort f:numpy.arange f:numpy.max f:numpy.maximum f:numpy.zeros m:numpy`

```python
# s754696284
def main():
    import numpy as np
    n=int(input())
    a=list(enumerate(map(int,input().split())))
    a.sort(key=lambda x: -x[1])
    dp=[np.zeros(i+1,dtype=np.int64) for i in range(n+1)]
    dp[0]=np.zeros(1,dtype=np.int64)
    r=np.arange(n+1,dtype=np.int64)
    for time,ix in enumerate(a):
        i,x=ix
        dp[time+1][1:]=dp[time][:time+1]+(i-r[:time+1])*x
        dp[time+1][:-1]=np.maximum(dp[time+1][:-1],dp[time]+((n-1-(time-r[:time+1]))-i)*x)
    print(np.max(dp[n]))
main()
```

### cluster 38: 0% of solutions | same approach? [ ]

`a:sort b:max c:comprehension c:for c:maxmin c:nested_loop c:sort f:operator.itemgetter m:operator`

```python
# s928326033
def main():
    from operator import itemgetter
    import sys
    sys.setrecursionlimit(10**9)
    input = sys.stdin.readline

    N = int(input())
    A = list(map(int, input().split()))

    AP = []
    for i in range(N):
        AP.append((A[i], i))
    AP.sort(key=itemgetter(0), reverse=True)

    # dp[i][l][r]
    # 大きい方からi個まで左右を決めて
    # 左をl回、右をr回使ったときの最大値
    # r = i - l
    dp = [[0]*(N+1) for _ in range(N+1)]
    for i in range(N):
        ai, pi = AP[i]
        for l in range(i+1):
            r = i - l
            # 左
            if dp[i+1][l+1] < dp[i][l] + (pi-l)*ai:
                dp[i+1][l+1] = dp[i][l] + (pi-l)*ai
            # 右
            if dp[i+1][l] < dp[i][l] + ((N-r-1)-pi)*ai:
                dp[i+1][l] = dp[i][l] + ((N-r-1)-pi)*ai

    print(max(dp[N]))

main()
```

### cluster 39: 0% of solutions | same approach? [ ]

`a:sort c:comprehension c:for c:nested_loop c:sort f:socket.gethostname m:socket`

```python
# s844749068
import sys
import socket

hostnames = ['N551J', 'F551C', 'X553M']
input_file = 'e1.in'
if socket.gethostname() in hostnames:
    sys.stdin = open(input_file)


def read_int_list():
    return list(map(int, input().split()))


def read_int():
    return int(input())


def read_str_list():
    return input().split()


def read_str():
    return input()

inf = 10 ** 9
inf = 10 ** 3

def solve():
    n = read_int()
    a = read_int_list()
    b = [(a[i], i) for i in range(n)]
    b.sort()
    best = [[-inf] * (n + 1) for i in range(n + 1)]
    best[0][0] = 0
    for s in range(1, n + 1):
        for x in range(s + 1):
            y = s - x
            ai, i = b[-s]
            if x > 0:
                c = best[x - 1][y] + (n - x) * ai - i * ai
                if c > best[x][y]:
                    best[x][y] = c
            if y > 0:
                c = best[x][y - 1] - (y - 1) * ai + i * ai
                if c > best[x][y]:
                    best[x][y] = c

    # for i in range(n + 1):
    #     for j in range(n + 1):
    #         print(best[i][j], end='\t')
    #     print()

    res = - inf
    for x in range(n):
        y = n - x
        if res < best[x][y]:
            res = best[x][y]
    return res


def main():
    res = solve()
    print(res)


if __name__ == '__main__':
    main()
```

### cluster 40: 0% of solutions | same approach? [ ]

`a:values b:abs b:enumerate b:max b:next b:sorted c:comprehension c:dict c:for c:generator c:lambda c:maxmin c:nested_loop c:sort f:collections.defaultdict m:collections`

```python
# s565378905
#!/usr/bin/env python3
import sys


def solve(N: int, A: "List[int]"):
    from collections import defaultdict
    dp = defaultdict(int)
    B = sorted(enumerate(A), key=lambda x: x[1], reverse=True)
    for step, (i, a) in enumerate(B, 1):
        #print('i={}, a={}'.format(i, a))
        for left in range(step):
            right = N - step + left
            #print('[{},{}]'.format(left, right))
            #print('left[{},{}]: {} vs {}+{}'.format(left+1, right, dp[(left+1, right)], dp[(left, right)], abs(left-i)*a))
            #print('right[{},{}]: {} vs {}+{}'.format(left, right-1, dp[(left+1, right)], dp[(left, right)],abs(right-i)*a))
            dp[(left+1, right)] = max(dp[(left+1, right)], dp[(left, right)] + abs(left-i)*a)
            dp[(left, right-1)] = max(dp[(left, right-1)], dp[(left, right)] + abs(right-i)*a)    
    return max(v for v in dp.values())


# Generated by 1.1.6 https://github.com/kyuridenamida/atcoder-tools  (tips: You use the default template now. You can remove this line by using your custom template)
def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    A = [int(next(tokens)) for _ in range(N)]  # type: "List[int]"
    print(solve(N, A))

if __name__ == '__main__':
    main()
```

### cluster 41: 0% of solutions | same approach? [ ]

`b:abs b:enumerate b:max c:bitwise c:comprehension c:for c:maxmin c:nested_loop f:heapq.heappop f:heapq.heappush m:bisect m:collections m:heapq`

```python
# s552898110
import bisect
import collections
import heapq
import sys

sys.setrecursionlimit(100000)
input = sys.stdin.readline
ACMOD = 1000000007
INF = 1 << 62


def lmi():
    return list(map(int, input().split()))


def llmi(n):
    return [lmi() for _ in range(n)]


N = int(input())
A = lmi()

AI = [(a, i) for i, a in enumerate(A)]

heap = []

for a, i in AI:
    heapq.heappush(heap, (-a, i))  # ???

right = 0
left_ = 0
last = [0]  # index left_index left:0 right:0
for i in range(N):
    new = [0] * (i + 2)
    _a, index = heapq.heappop(heap)
    a = -_a

    # case add left:
    for l in range(i + 1):
        r = N - 1 - (i - l)
        new[l + 1] = max(new[l + 1], last[l] + abs(index - l) * a)
        new[l] = max(new[l], last[l] + abs(r - index) * a)
    last = new

print(max(last))

# Vj
# while heap:
#     _a, i = heapq.heappop(heap)
#     a = - _a
#     # multiple same val order is small to large
#     if i - left_ >= (N - 1 - right) - i:
#         print("L", i, a)
#         ans += (i - left_) * a
#         left_ += 1
#     else:
#         print("R", i, a)
#         ans += ((N - 1 - right) - i) * a
#         right += 1
```

### cluster 42: 0% of solutions | same approach? [ ]

`b:abs b:enumerate b:max c:comprehension c:for c:maxmin c:nested_loop f:heapq.heappop f:heapq.heappush f:time.time m:heapq m:time`

```python
# s355415644
import heapq
import time
st = time.time()
n = int(input())
a = list(map(int,input().split()))
hq = []
for i, ai in enumerate(a):
    heapq.heappush(hq,(-ai,i))
dp = [[0 for i in range(j+1)] for j in range(n+1)]
dp[0][0] = 0
ai,hi = heapq.heappop(hq)
dp[1][0] = -ai*(n-1-hi)
dp[1][1] = -ai*hi
for i in range(2,n+1):
    ai,hi = heapq.heappop(hq)
    dp[i][0] = dp[i-1][0] - ai*abs(n-i-hi)
    dp[i][i] = dp[i-1][i-1] - ai*abs(hi-i+1)
    for j in range(1,i):
        dp[i][j] = max(dp[i-1][j-1]-ai*abs(hi-j+1),dp[i-1][j]-ai*abs(n-i+j-hi))

print(max(dp[n]))
```

### cluster 43: 0% of solutions | same approach? [ ]

`b:abs b:max b:sorted c:comprehension c:for c:maxmin c:nested_loop c:sort m:bisect m:collections m:copy m:functools m:heapq m:itertools m:math m:operator m:pprint m:random m:string`

```python
# s131039014
from collections import defaultdict, deque, Counter
from heapq import heappush, heappop, heapify
import math
import bisect
import random
from itertools import permutations, accumulate, combinations, product
import sys
from pprint import pprint
from copy import deepcopy
import string
from bisect import bisect_left, bisect_right
from math import factorial, ceil, floor
from operator import mul
from functools import reduce
from pprint import pprint


sys.setrecursionlimit(2147483647)
INF = 10 ** 9
def LI(): return list(map(int, sys.stdin.buffer.readline().split()))
def I(): return int(sys.stdin.buffer.readline())
def LS(): return sys.stdin.buffer.readline().rstrip().decode('utf-8').split()
def S(): return sys.stdin.buffer.readline().rstrip().decode('utf-8')
def IR(n): return [I() for i in range(n)]
def LIR(n): return [LI() for i in range(n)]
def SR(n): return [S() for i in range(n)]
def LSR(n): return [LS() for i in range(n)]
def SRL(n): return [list(S()) for i in range(n)]
def MSRL(n): return [[int(j) for j in list(S())] for i in range(n)]
mod = 998244353

n = I()
A = LI()
S = sorted([(A[k], k + 1) for k in range(n)], reverse=True)
ans = 0
dp = [[0] * (n + 1) for _ in range(n + 1)]
for i in range(n):
    for j in range(n):
        if i and i <= S[i + j - 1][1]:
            dp[i][j] = max(dp[i][j], dp[i - 1][j] + S[i + j - 1][0] * abs(i - S[i + j - 1][1]))
        if j and S[i + j - 1][1] <= n - j + 1:
            dp[i][j] = max(dp[i][j], dp[i][j - 1] + S[i + j - 1][0] * abs(n - j + 1 - S[i + j - 1][1]))
        if i + j == n:
            ans = max(ans, dp[i][j])
            break

print(ans)
```

### cluster 44: 1% of solutions | same approach? [ ]

`b:abs b:max c:for c:maxmin c:nested_loop f:heapq.heappop f:heapq.heappush m:heapq`

```python
# s520738693
from heapq import heappush, heappop

n = int(input())
A = list(map(int, input().split()))

hq = []
for i in range(n):
    heappush(hq, (-A[i], i))
    
dp = [[0 for _ in range(n+1)] for _ in range(n+1)]
for i in range(n):
    x, pi = heappop(hq)
    for l in range(i+1):
        r = i-l
        dp[i+1][l+1] = max(dp[i+1][l+1], dp[i][l] + (pi-l)*A[pi])
        dp[i+1][l] = max(dp[i+1][l], dp[i][l] + ((n-r-1)-pi)*A[pi])

ans = 0
for i in range(n+1):
    ans = max(ans, dp[n][i])
print(ans)
```

```python
# s572571369
n = int(input())
l = list(map(int, input().split()))

INF = 10 ** 16

dp = [-INF] * (n + 1)
dp[0] = 0

import heapq
q = []
for i in range(n):
    heapq.heappush(q, (-l[i], i))

for itera in range(n):
    _, ind = heapq.heappop(q)
    val = l[ind]
    dpnew = [-INF] * (n + 1)

    for i in range(n):
        left = dp[i] + abs(i - ind) * val
        right = dp[i] + abs(n - 1 - itera + i - ind) * val
        if dpnew[i] < right:
            dpnew[i] = right
        if dpnew[i+1] < left:
            dpnew[i+1] = left
    dp = dpnew
print(max(dp))
```

### cluster 45: 0% of solutions | same approach? [ ]

`b:abs b:min b:sorted c:comprehension c:for c:maxmin c:sort`

```python
# s031451843
e=enumerate
n,a=open(0)
n=int(n)
d=[0]+[1e18]*n
for j,(a,i)in e(sorted((-int(a),i)for i,a in e(a.split()))):d=[min(t+a*abs(~i-j+k+n),d[k-1]+a*abs(~i+k))for k,t in e(d)]
print(-min(d))
```

### cluster 46: 0% of solutions | same approach? [ ]

`b:enumerate b:max b:sorted c:comprehension c:for c:lambda c:maxmin c:nested_loop c:sort c:ternary f:math.gcd m:collections m:itertools m:math`

```python
# s263761434
# coding: utf-8

import sys
import math
import collections
import itertools
INF = 10 ** 13
MOD = 10 ** 9 + 7
def input() : return sys.stdin.readline().strip()
def lcm(x, y) : return (x * y) // math.gcd(x, y)
def I() : return int(input())
def LI() : return [int(x) for x in input().split()]
def RI(N) : return [int(input()) for _ in range(N)]
def LRI(N) : return [[int(x) for x in input().split()] for _ in range(N)]
def LS() : return input().split()
def RS(N) : return [input() for _ in range(N)]
def LRS(N) : return [input().split() for _ in range(N)]
def PL(L) : print(*L, sep="\n")
def YesNo(B) : print("Yes" if B else "No")
def YESNO(B) : print("YES" if B else "NO")

N = I()
A = LI()

A = sorted([[a, i] for i, a in enumerate(A)], reverse=True, key=lambda x : x[0])

dp = [[0] * (N+1) for _ in range(N+1)]
for i in range(N):
    for j in range(N-i):
        dp[i+1][j] = max(dp[i+1][j], dp[i][j] + A[i+j][0] * (A[i+j][1] - i))
        dp[i][j+1] = max(dp[i][j+1], dp[i][j] + A[i+j][0] * ((N-j-1) - A[i+j][1]))

res = 0
for i in range(N):
    res = max(res, dp[i][N-i])

print(res)
```

### cluster 47: 0% of solutions | same approach? [ ]

`b:max b:sorted c:comprehension c:dict c:for c:maxmin c:nested_loop c:sort f:collections.defaultdict m:collections`

```python
# s395557356
from collections import defaultdict

N = int(input())
A = list(map(int, input().split()))

B = sorted([(A[i], i + 1) for i in range(N)], reverse=True)
dp = defaultdict(int)

for S in range(1, N + 1):
    for x in range(S + 1):
        y = S - x
        candid = []
        if x >= 1:
            candid.append(dp[(x - 1, y)] + B[S - 1][0]
                          * (B[S - 1][1] - x))
        if y >= 1:
            candid.append(dp[(x, y - 1)] + B[S - 1][0]
                          * ((N - y + 1) - B[S - 1][1]))
        dp[(x, y)] = max(candid)

print(max([dp[(i, N - i)] for i in range(N + 1)]))
```

## p03050 (296 solutions, 100 clusters)

### cluster 0: 30% of solutions | same approach? [ ]

`c:for`

```python
# s034124454
n = int(input())
ans = 0
for r in range(1, int(1e6) + 1):
    if n <= r * r:
        break
    m = (n - r) // r
    if n % m == n // m:
        ans += m
print(ans)
```

```python
# s069070441
#https://atcoder.jp/contests/diverta2019/tasks/diverta2019_d

N = int(input())

def make_divisors(n):
    divisors = []
    for i in range(1, int(n**0.5)+1):
        if n % i == 0:
            divisors.append(i)
            #if i != n // i:
            divisors.append(n//i)
    return divisors


num = 0
div = make_divisors(N)
#print(div)
'''
for i in range(0,len(div)-1,2): #k
    if div[i+1]+1-div[i] >= 2 and div[i+1]+1-div[i] <= div[i+1]:
        num += div[i+1]-1
'''
for i in range(0,len(div)-1,2): #k
    if div[i] <= div[i+1]-2:
        num += div[i+1]-1
        #print(div[i+1]-1)


print(num)
```

### cluster 1: 11% of solutions | same approach? [ ]

`c:for f:math.sqrt m:math`

```python
# s110142101
import math

N = int(input())
n = int(math.sqrt(N))
count=0
for i in range(1,n+1):
    d = N - i
    if d%i==0 and i < (N // i) -1:
        k = d//i
        count+=k
print(count)
```

```python
# s421229451
from math import sqrt

def cal_dummy(N):
    output = 0
    for m in range(1,N):
        if N // m == N % m:
            output += m
    return output

def cal(N):
    #N == m*q+r(0 <= r < m)としてq==rのとき
    #N == (m+1)*r(0 <= r <= m-1)
    if N == 1:
        return 0
    else:
        output = 0
        for r in range(1,int(sqrt(N))+1):
            if N % r == 0:
                m = (N // r) - 1
                if (N//m) == r:
                    output += m
        return output

def main():
    N = int(input())

    print(cal(N))

if __name__ == "__main__":
    main()
```

### cluster 2: 7% of solutions | same approach? [ ]

`c:while`

```python
# s303215385
n = int(input())
ans = 0
if n >= 3:
    i = 1
    while n // i >= i + 2:
        if n % i == 0:
            ans += n // i - 1
        i += 1
print(ans)
```

```python
# s946622290
n = int(input())

# n / y = a ... a
a = 1
ans = 0
while (a*a <= n):
	y = (n//a)-1
	if (n//a)*a == n and y>a:
		ans += y
	a+= 1

print(ans)
```

### cluster 3: 3% of solutions | same approach? [ ]

`b:sum c:for`

```python
# s851150457
n = int(input())
m = []
divisors = []
for i in range(1, int(n**0.5)+1):
    if n % i == 0:
        divisors.append(i)
        m.append(n//i)

for i in range(len(divisors)):
    if m[i]- divisors[i] < 2:
        m[i] = 1 


print(sum(m)-len(m))
```

```python
# s268194028
N = int(input())

divs = []
for i in range(1,int(N**0.5)+2):
  if N % i == 0:
    if i < N//i -1:
      divs.append(N//i-1)
    else:
      break
print(sum(divs))
```

### cluster 4: 5% of solutions | same approach? [ ]

`a:sort c:for c:sort`

```python
# s292093152
def resolve():
    def make_divisors(n):
        divisors = []
        for i in range(1, int(n ** 0.5) + 1):
            if n % i == 0:
                divisors.append(i)
                if i != n // i:
                    divisors.append(n // i)

        divisors.sort()
        return divisors

    N = int(input())

    # N //m = k,  N%m = k  kは同じ値
    # N = k*m + k : 商と余りを計算したらNになる
    # N = k(m+1)より、m = (N//k)-1 -> m = 約数 - 1

    div = make_divisors(N)
    ans = 0
    for k in div[1:]:  # 1より大きい値からスタート
        m = k - 1
        if m <= 0:
            continue
        if N // m == N % m:
            ans += m

    print(ans)


if __name__ == "__main__":
    resolve()
```

```python
# s931724892
N=int(input())
def make_divisors(n):
    divisors = []
    for i in range(1, int(n**0.5)+1):
        if n % i == 0:
            divisors.append(i)
            if i != n // i:
                divisors.append(n//i)

    divisors.sort()
    return divisors
A=make_divisors(N)
ret=0
for k in A:
  m=N//k-1
  if m>k:
    ret+=m
  else:
    break
print(ret)
```

### cluster 5: 2% of solutions | same approach? [ ]

`b:sorted c:for c:sort`

```python
# s777095933
def makediv(n):
  ret=[]
  for i in range(1,int(n**0.5)+1):
    if n%i==0:
      ret.append(i)
      if i!=n//i:
        ret.append(n//i)
  return ret
 
n=int(input())
arr=sorted(makediv(n),reverse=True)
ans=0
for i in arr:
  q=n//i
  if i-1<=q:
    break
  ans+=i-1
print(ans)
```

```python
# s055922705
def make_divisors(n: int) -> list:
    divisors = []

    for i in range(1, int(n**0.5) + 1):
        if n % i == 0:
            divisors.append(i)
            if i != n // i:
                divisors.append(n // i)

    return sorted(divisors)


N = int(input())

ans = 0
divisors = make_divisors(N)

for x in divisors:
    m = N // x - 1
    if (m > 0) and (N // m == N % m):
        ans += m
print(ans)
```

### cluster 6: 2% of solutions | same approach? [ ]

`c:for f:math.ceil m:math`

```python
# s129142481
from math import ceil
n = int(input())
res = 0
for i in range(1,ceil(n**0.5)):
    if n%i == 0 and i < n//i -1:
        res += n//i -1
print(res)
```

```python
# s371242865
import math
N = int(input())

ans = 0
for i in range(1, math.ceil(N**(1/2))):
    if N % i == 0:
        if N % (N//i - 1) != 0:
            ans += N//i - 1

print(ans)
```

### cluster 7: 1% of solutions | same approach? [ ]

`b:divmod c:for`

```python
# s543227145
def make_divisors(n):
    divisors = []
    for i in range(1, int(n**0.5)+1):
        if n % i == 0:
            divisors.append(i)
            if i != n // i:
                divisors.append(n//i)

    # divisors.sort()
    return divisors

n = int(input())
count = 0
for i in make_divisors(n):
    if i == 1:
        continue
    quotient, remainder = divmod(n, i-1)
    if quotient == remainder:
        count += i-1

print(count)
```

```python
# s420708738
def yakusu(n):
    defyaku = []
    for i in range(1, int(n ** 0.5) + 1):
        if n % i == 0:
            defyaku.append(i)
            if i != n // i:
                defyaku.append(n // i)
    return defyaku

N = int(input())
yaku = yakusu(N)
ans = 0
for i in yaku:
    if i == 1: continue
    v, n = divmod(N, i - 1)
    if v == n:
        ans += (i - 1)

print(ans)
```

### cluster 8: 1% of solutions | same approach? [ ]

`c:for c:slice c:slice_step c:while`

```python
# s487867113
n = int(input())

def makediv(n):
	lower_divisors , upper_divisors = [], []
	i = 1
	while i*i <= n:
		if n % i == 0:
			lower_divisors.append(i)
			if i != n // i:
				upper_divisors.append(n//i)
		i += 1
	return lower_divisors + upper_divisors[::-1]

k = makediv(n)

ans = 0
for i in k:
	targ = i-1
	if targ != 0:
		if n // targ == n % targ:
			ans += targ

print(ans)
```

```python
# s778483896
#!/usr/bin/env python
# coding: utf-8

# In[79]:


N = int(input())


# In[80]:


def make_divisors(n):
    lower_divisors , upper_divisors = [], []
    i = 1
    while i*i <= n:
        if n % i == 0:
            lower_divisors.append(i)
            if i != n // i:
                upper_divisors.append(n//i)
        i += 1
    return lower_divisors + upper_divisors[::-1]


# In[82]:


if N < 3:
    print(0)
else:
    mylist = make_divisors(N)
    idx = len(mylist)//2
    ans = 0
    for x in mylist[idx:]:
        if N//(x-1) == N%(x-1):
            ans += x-1
    print(ans)


# In[ ]:
```

### cluster 9: 1% of solutions | same approach? [ ]

`c:for c:while`

```python
# s689223880
N = int(input())

div = []
i = 1

while i * i < N:
    if N % i == 0:
        div.append(N // i)
    i += 1

ans = 0  
for i in div:
    if N // (i - 1)== N % (i - 1):
        ans += i - 1
print(ans)
```

```python
# s024909958
n = int(input())

if n == 1:
  print(0)
else:
  divl = [n]
  i = 2
  while i * i <= n:
    if n % i == 0:
      divl.append(i)
      divl.append(n // i)
    i += 1

  ans = 0
  for d in divl:
    if n == d * (n // (d - 1)):
      ans += d - 1
  print(ans)
```

### cluster 10: 2% of solutions | same approach? [ ]

`a:add b:set b:sum c:for c:set`

```python
# s099147192
N = int(input())

anss = set()
for X in range(1, int(N**0.5)+2):
    if (N-X) % X == 0:
        m = (N-X) // X
        if m <= 0: continue
        if N//m == N%m:
            anss.add(m)

for m in range(1, int(N**0.5)+2):
    if N//m == N%m:
        anss.add(m)

print(sum(anss))
```

```python
# s618103925
N = int(input())
ds = set()
for d in range(1, N+1):
  if d*d > N:
    break
  if N%d == 0:
    ds.add(d)
    ds.add(N//d)
r = 0
for d in ds:
  m = d-1
  if m == 0:
    continue
  if N%m == N//m:
    r += m
print(r)
```

### cluster 11: 1% of solutions | same approach? [ ]

`a:add b:set c:for c:set c:while`

```python
# s381112191
_N = int(input())
N = _N

i = 1
div = set()
ans = 0
while i*i <= N:
    if N % i == 0:
        div.add(i)
        div.add(N//i)
    i += 1

for d in div:
    m = _N//d-1
    if m > d:
        ans += m
print(ans)
```

```python
# s865391545
N=int(input())
S=set()
ans=0
index=1
while(index*index<=N):
    if N%index==0:
        S.add(index)
        S.add(N//index)
    index+=1
for k in S:
    if k==1:
        continue
    m=k-1
    if (N//m)==(N%m):
        ans+=m
print(ans)
```

### cluster 12: 1% of solutions | same approach? [ ]

`a:sort c:for c:slice c:slice_step c:sort`

```python
# s038638805
N = int(input())

def make_divisors(n):
    divisors = []
    for i in range(1, int(n**0.5)+1):
        # nを合う数字で割り切れたら、その割った数と商をリストに追加する。
        # nが平方数のとき、同じ数字が2回追加されてしまうので3行したのif文がある
        if n % i == 0:
            divisors.append(i)
            if i != n // i:
                divisors.append(n//i)

    divisors.sort()
    return divisors

yakusuu_list = make_divisors(N)

cnt = 0
for yaku in yakusuu_list[::-1]:
    m = yaku-1
    a = N / yaku
    if a >= m:
        break
    else:
        cnt += m

print(cnt)
```

```python
# s407574754
n = int(input())
ans = 0
def make_divisors(n):
    divisors = []
    for i in range(1, int(n**0.5)+1):
        if n % i == 0:
            divisors.append(i)
            if i != n // i:
                divisors.append(n//i)
    divisors.sort()
    return divisors

divs = make_divisors(n)
# print(divs)
for div in divs[::-1]:
    if div - 1 >= 2 and div - 1 > n/div:
        ans += div - 1
print(ans)
```

### cluster 13: 1% of solutions | same approach? [ ]

`b:divmod c:while`

```python
# s162499937
N = int(input())

i = 1
sum_value = 0
while (i+1) * i + i <= N:
    n = N - i
    d, m = divmod(n, i)
    if m == 0:
        sum_value += d
    i += 1

print(sum_value)
```

```python
# s133930775
n = int(input())
i = 1
ans = 0
while True:
    d, m = divmod(n, i)
    d -= 1
    if i >= d:
        break
    if m != 0:
        i += 1
        continue
    ans += d
    i += 1
print(ans)
```

### cluster 14: 1% of solutions | same approach? [ ]

`b:round c:for`

```python
# s262651873
n=int(input())
y=[]
for i in range(1,round(n**0.5)+1):
    if n%i==0:
        y.append(i)
        y.append(n//i)
ans=0
for i in y: 
    if i>1 and n//(i-1)==n%(i-1):
        ans+=(i-1)
print(ans)
```

```python
# s095766269
N=int(input())
count=0
for i in range(1,round(N**(1/2))):
    if N%i==0:
        count+=N//i-1
print(count)
```

### cluster 15: 1% of solutions | same approach? [ ]

`c:ternary c:while`

```python
# s527884937
N = int(input())

# t = []
# for i in range(1, N+1):
#     if N // i == N % i:
#         print("→ :", i)
#         t.append(i)
#     else:
#         print("  :", i)

# print("G:", sum(t))

ans = (N-1) if N != 2 else 0
cur = 2
while (N-cur)//cur >= cur:

    if (N-cur)%cur == 0:
        a = (N-cur)//cur
        if N%a!=0:
            ans += (N-cur)//cur
    cur += 1

print(ans)
```

```python
# s559410167
n = int(input())
if n == 1:
  print(0)
  quit()
else:
  res = n-1 if n%(n-1) == int(n/(n-1)) else 0
i = 2
while i*i <= n:
  if n%i == 0:
    if n%(i-1) == int(n/(i-1)):
      res += i-1
    if i*i != n:
      if n%(int(n/i)-1) == int(n/(int(n/i)-1)):
        res += int(n/i) - 1
  else:
    pass
  i += 1
print(res)
```

### cluster 16: 0% of solutions | same approach? [ ]

`a:__init__ a:add a:bit_length a:extend a:setdefault b:chr b:ord b:pow b:set b:sorted b:super c:class c:for c:nested_loop c:set c:sort c:ternary c:while f:copy.deepcopy f:functools.reduce f:math.gcd m:bisect m:collections m:copy m:functools m:heapq m:itertools m:math`

```python
# s918627384
import sys
from sys import exit
from collections import deque
from copy import deepcopy
from bisect import bisect_left, bisect_right, insort_left, insort_right
from heapq import heapify, heappop, heappush
from itertools import product, permutations, combinations, combinations_with_replacement
from functools import reduce
from math import gcd, sin, cos, tan, asin, acos, atan, degrees, radians

sys.setrecursionlimit(10**6)
INF = 10**20
eps = 1.0e-20
MOD = 10**9+7

def lcm(x,y):
    return x*y//gcd(x,y)
def lgcd(l):
    return reduce(gcd,l)
def llcm(l):
    return reduce(lcm,l)
def powmod(n,i,mod):
    return pow(n,mod-1+i,mod) if i<0 else pow(n,i,mod)
def div2(x):
    return x.bit_length()
def div10(x):
    return len(str(x))-(x==0)
def intput():
    return int(input())
def mint():
    return map(int,input().split())
def lint():
    return list(map(int,input().split()))
def ilint():
    return int(input()), list(map(int,input().split()))
def judge(x, l=['Yes', 'No']):
    print(l[0] if x else l[1])
def lprint(l, sep='\n'):
    for x in l:
        print(x, end=sep)
def ston(c, c0='a'):
    return ord(c)-ord(c0)
def ntos(x, c0='a'):
    return chr(x+ord(c0))
class counter(dict):
    def __init__(self, *args):
        super().__init__(args)
    def add(self,x,d=1):
        self.setdefault(x,0)
        self[x] += d
    def list(self):
        l = []
        for k in self:
            l.extend([k]*self[k])
        return l
class comb():
    def __init__(self, n, mod=None):
        self.l = [1]
        self.n = n
        self.mod = mod
    def get(self,k):
        l,n,mod = self.l, self.n, self.mod
        k = n-k if k>n//2 else k
        while len(l)<=k:
            i = len(l)
            l.append(l[i-1]*(n+1-i)//i if mod==None else (l[i-1]*(n+1-i)*powmod(i,-1,mod))%mod)
        return l[k]
def pf(x,mode='counter'):
    C = counter()
    p = 2
    while x>1:
        k = 0
        while x%p==0:
            x //= p
            k += 1
        if k>0:
            C.add(p,k)
        p = p+2-(p==2) if p*p<x else x
    if mode=='counter':
        return C
    S = set([1])
    for k in C:
        T = deepcopy(S)
        for x in T:
            for i in range(1,C[k]+1):
                S.add(x*(k**i))
    if mode=='set':
        return S
    if mode=='list':
        return sorted(list(S))

N=intput()
ans=0
for x in range(1,int(N**0.5)+1000):
    if (N-x)%x==0:
        m=(N-x)//x
        if m<=x:
            break
        ans+=m
print(ans)
```

### cluster 17: 0% of solutions | same approach? [ ]

`a:add a:assertEqual b:set c:class c:for c:nested_loop c:set m:unittest`

```python
# s338205070
import unittest


def solve(n):
    used = set()
    total = 0
    for i in range(1, int(n ** 0.5)+1):
        if n % i > 0:
            continue
        d = n // i
        cand = [i-1, d-1]
        for c in cand:
            if c not in used and c > 0 and n % c == n // c:
                total += c
                used.add(c)

    return total


def main():
    n = int(input())
    result = solve(n)
    print(result)


if __name__ == "__main__":
    main()


class Test(unittest.TestCase):
    def test_solve_1(self):
        n = 8
        actual = solve(n)
        expected = 10
        self.assertEqual(actual, expected)

    def test_solve_2(self):
        n = 1000000000000
        actual = solve(n)
        expected = 2499686339916
        self.assertEqual(actual, expected)
```

### cluster 18: 0% of solutions | same approach? [ ]

`a:add a:items b:set b:sorted c:comprehension c:dict c:for c:nested_loop c:set c:slice c:sort c:while f:collections.defaultdict f:math.sqrt m:array m:bisect m:collections m:copy m:fractions m:functools m:heapq m:itertools m:math m:random m:re m:string`

```python
# s396341962
import math,string,itertools,fractions,heapq,collections,re,array,bisect,sys,copy,functools
import random

sys.setrecursionlimit(10**7)
inf = 10**20
eps = 1.0 / 10**10
mod = 10**9+7
dd = [(-1,0),(0,1),(1,0),(0,-1)]
ddn = [(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1)]

def LI(): return list(map(int, sys.stdin.readline().split()))
def LLI(): return [list(map(int, l.split())) for l in sys.stdin.readlines()]
def LI_(): return [int(x)-1 for x in sys.stdin.readline().split()]
def LF(): return [float(x) for x in sys.stdin.readline().split()]
def LS(): return sys.stdin.readline().split()
def I(): return int(sys.stdin.readline())
def F(): return float(sys.stdin.readline())
def S(): return input()
def pf(s): return print(s, flush=True)
def pe(s): return print(str(s), file=sys.stderr)

def divisions_(n):
    sq = int(math.sqrt(n)+1)
    ss = 30030
    a = [None] * (ss)
    a[0] = 1
    t = 1
    for i in range(2,ss):
        if not a[i] is None:
            continue
        if t * i > ss:
            break
        t *= i
        for j in range(i*2,ss,i):
            a[j] = 1
    a = [i for i in range(t) if a[i] is None]
    d = collections.defaultdict(int)
    for i in a[1:]:
        while n % i == 0:
            n //= i
            d[i] += 1

    for j in range(1,sq//t+2):
        if j > n:
            break
        for ii in a:
            i = t*j+ii
            while n % i == 0:
                n //= i
                d[i] += 1
    r = [1]
    for k, v in d.items():
        for c in r[:]:
            for i in range(1,v+1):
                r.append(c*(k**i))

    return sorted(r)
def divisions(n):
    sq = int(math.sqrt(n)+1)
    d = collections.defaultdict(int)
    while n % 2 == 0:
        n //= 2
        d[2] += 1
    i = 3
    while n > 1 and sq >= i:
        if n % i == 0:
            n //= i
            d[i] += 1
        else:
            i += 2

    if n > 1:
        d[n] += 1

    r = [1]
    for k, v in d.items():
        for c in r[:]:
            for i in range(1,v+1):
                r.append(c*(k**i))

    return sorted(r)

def main():
    n = I()
    ds = divisions(n)
    # print(ds)
    r = 0
    u = set([0])
    mk = ds[0]
    if len(ds) > 1:
        mk = ds[1]
    for k in ds:
        if k < 2:
            continue
        for a in range(1,mk):
            t = k - a
            if t in u:
                continue
            u.add(t)
            if n // t == n % t:
                r += t

    return r


print(main())
```

### cluster 19: 0% of solutions | same approach? [ ]

`a:add b:divmod b:set c:for c:set c:slice`

```python
# s489034606
# -*- coding: utf-8 -*-
"""
D - DivRem Number
https://atcoder.jp/contests/diverta2019/tasks/diverta2019_d

"""
import sys


def solve(N):
    def divisor(N):
        divisors = set()
        for i in range(1, int(N**0.5)+1):
            if N % i == 0:
                divisors.add(i)
                divisors.add(N // i)
        return divisors

    ans = 0
    for q in divisor(N):
        if q == 1:
            continue
        a, b = divmod(N, q-1)
        if a == b:
            ans += (q-1)
    return ans


def main(args):
    N = int(input())
    ans = solve(N)
    print(ans)


if __name__ == '__main__':
    main(sys.argv[1:])
```

### cluster 20: 0% of solutions | same approach? [ ]

`a:add b:set b:sorted c:for c:set c:sort f:math.sqrt m:bisect m:collections m:datetime m:heapq m:itertools m:math m:queue m:string`

```python
# s745784124
from collections import defaultdict
import sys,heapq,bisect,math,itertools,string,queue,datetime
sys.setrecursionlimit(10**8)
INF = float('inf')
mod = 10**9+7
eps = 10**-7
def inpl(): return list(map(int, input().split()))
def inpl_str(): return list(input().split())

N = int(input())
yaku = set()
for x in range(1,int(math.sqrt(N))+1):
    if N % x == 0:
        yaku.add(x)
        yaku.add(N//x)

yaku = sorted(list(yaku))
L = len(yaku)
ans = 0
for i in range(1,L):
    if yaku[i] - yaku[i-1] !=1:
        tmp = yaku[i]-1
        if N//tmp == N%tmp:
            ans += tmp

print(ans)
```

### cluster 21: 1% of solutions | same approach? [ ]

`a:add b:set b:sum c:set c:while`

```python
# s072256567
def divG(n) -> list:
    if n == 0:
        return [0]
    i = 1
    table = set()
    while i * i <= n:
        if n % i == 0:
            table |= {(n // i - 1) * (i < n // i - 1)}
        i += 1
    return table
print(sum(divG(int(input()))))
```

```python
# s853761438
import sys
sys.setrecursionlimit(10 ** 7)
input = sys.stdin.readline

n = int(input())

def divisors(n):
    ret = set()
    m = 1
    while m*m <= n:
        if n%m==0:
            # ret.add(m)
            if n//m > m+1:
                ret.add(n//m)
        m += 1
    return ret
ndivs = list(divisors(n))

ans = sum(ndivs) - len(ndivs)*1

print(ans)
```

### cluster 22: 1% of solutions | same approach? [ ]

`a:add b:set c:for c:set f:math.sqrt m:math`

```python
# s304282853
import math

def findDivisor(n):
    divisor = []
    for i in range(1, int(math.sqrt(n))+1):
        if n % i == 0:
            divisor.append(i)
            divisor.append(n//i)
    return divisor

n = int(input())

div = findDivisor(n)

c = 0
for d in set(div)-{1}:
    if n//(d-1) == n%(d-1):
        c += d-1

print(c)
```

```python
# s550744548
from math import sqrt

def factorization(n):
    l = set()
    for i in range(1, int(sqrt(n))+1):
        if not n % i:
            l.add(i)
            l.add(n//i)
    return l

N = int(input())
ans = 0
for m in factorization(N):
    m -= 1
    if m > 0 and N == (N//m)*(m + 1):
        ans += m
print(ans)
```

### cluster 23: 0% of solutions | same approach? [ ]

`a:extend a:items a:setdefault b:set c:comprehension c:dict c:for c:global c:nested_loop c:set c:while m:bisect m:copy`

```python
# s267124850
###############################################################################

from sys import stdout
from bisect import bisect_left as binl
from copy import copy, deepcopy


mod = 1


def intin():
    input_tuple = input().split()
    if len(input_tuple) <= 1:
        return int(input_tuple[0])
    return tuple(map(int, input_tuple))


def intina():
    return [int(i) for i in input().split()]


def intinl(count):
    return [intin() for _ in range(count)]


def modadd(x, y):
    global mod
    return (x + y) % mod


def modmlt(x, y):
    global mod
    return (x * y) % mod


def lcm(x, y):
    while y != 0:
        z = x % y
        x = y
        y = z
    return x


def combination(x, y):
    assert(x >= y)

    if y > x // 2:
        y = x - y

    ret = 1

    for i in range(0, y):
        j = x - i
        i = i + 1

        ret = ret * j
        ret = ret // i

    return ret


def get_divisors(x):
    retlist = []
    for i in range(1, int(x**0.5) + 3):
        if x % i == 0:
            retlist.append(i)
            retlist.append(x // i)
    return retlist


def get_factors(x):
    retlist = []
    for i in range(2, int(x**0.5) + 3):
        while x % i == 0:
            retlist.append(i)
            x = x // i
    retlist.append(x)
    return retlist


def make_linklist(xylist):
    linklist = {}
    for a, b in xylist:
        linklist.setdefault(a, [])
        linklist.setdefault(b, [])
        linklist[a].append(b)
        linklist[b].append(a)
    return linklist


def calc_longest_distance(linklist, v=1):
    distance_list = {}
    distance_count = 0
    distance = 0
    vlist_previous = []
    vlist = [v]
    nodecount = len(linklist)

    while distance_count < nodecount:
        vlist_next = []
        for v in vlist:
            distance_list[v] = distance
            distance_count += 1
            vlist_next.extend(linklist[v])
        distance += 1
        vlist_to_del = vlist_previous
        vlist_previous = vlist
        vlist = list(set(vlist_next) - set(vlist_to_del))

    max_distance = -1
    max_v = None
    for v, distance in distance_list.items():
        if distance > max_distance:
            max_distance = distance
            max_v = v

    return (max_distance, max_v)


def calc_tree_diameter(linklist, v=1):
    _, u = calc_longest_distance(linklist, v)
    distance, _ = calc_longest_distance(linklist, u)
    return distance


###############################################################################


def main():
    n = intin()

    ans = 0

    for div in set(get_divisors(n)):
        m = div - 1
        a = n // div
        if m <= a:
            continue
        ans += m

    print(ans)


if __name__ == '__main__':
    main()
```

### cluster 24: 0% of solutions | same approach? [ ]

`a:extend b:sum c:comprehension c:for c:slice`

```python
# s444416628
N = int(input())
nums = []

for i in range(1, int(N**0.5)+1):
    if not N % i:
        n = N // i
        if i == n:
            nums.append(i-1)
        else:
            nums.extend([i-1, n-1])

print(sum([n for n in nums[1:] if N // n == N % n]))
```

### cluster 25: 0% of solutions | same approach? [ ]

`a:extend c:for`

```python
# s437748037
N = int(input())
rem = []

for i in range(1, N):
    if i * i > N:
        break
    elif i * i == N:
        rem.append(i)
    elif N % i == 0:
        rem.extend([i, N // i])

ans = 0
for r in rem:
    if (r - 1) > N // r:
        ans += r - 1
print(ans)
```

### cluster 26: 0% of solutions | same approach? [ ]

`a:format c:for c:lambda f:math.sqrt m:math`

```python
# s133960981
import math
inn = lambda : int(input())
inl   = lambda: list(map(int, input().split()))
inm   = lambda:      map(int, input().split())
DBG = True  and False
def ddprint(x):
  if DBG:
    print(x)

n = inn()
q = int(math.sqrt(n))+1
sum = 0
for i in range(1,q):
    ddprint("i {}".format(i))
    if n%i==0:
        m = n//i - 1
        ddprint("divides m {}".format(m))
        if m==0:
            continue
        if n%m == n//m:
            sum += m
print(sum)
```

### cluster 27: 0% of solutions | same approach? [ ]

`a:get a:items c:comprehension c:dict c:for c:nested_loop c:recursion c:while f:math.pow m:math`

```python
# s540102050
n = int(input())


# def main():
#     lft = 0
#     rgt = n
#     while rgt - lft > 1:
#         mid = (rgt + lft) // 2
#         if (n % mid) == 0 and ((n+1) % mid) == 0:
#             lft = mid
#         else:
#             rgt = mid
#     print(lft)

def main():
    p = prime_factor(n)
    ans = f([(i,j) for i, j in p.items()], 0, 1)
    print(ans)

def f(p, i, x):
    if i == len(p):
        tmp = n // x - 1
        if (tmp + 1) * x != n:
            return 0
        return tmp
    ans = 0
    tmp = 1
    for j in range(p[i][1]+1):
        ans += f(p, i+1, x*tmp)
        tmp *= p[i][0]
    return ans

def main():
    import math
    ans = 0
    for i in range(1, int(math.pow(n, 0.5)) + 2):
        if (n - i) % i == 0 and (n - i) // i > i:
            if n <= i:
                break
            ans += (n - i) // i

    print(ans)

def prime_factor(n):
    ret = {}
    i = 2
    while i * i <= n:
        while n % i == 0:
            ret[i] = ret.get(i, 0) + 1
            n /= i
        i += 1
    if n != 1:
        ret[n] = 1
    return ret


if __name__ == '__main__':
    main()
    2499694822001
```

### cluster 28: 0% of solutions | same approach? [ ]

`a:get b:sum c:dict c:for c:nested_loop c:while`

```python
# s828503223
n=int(input())
if n==1:
    print(0)
else:
    pf={}
    m=n
    for i in range(2,int(m**0.5)+1):
        while m%i==0:
            pf[i]=pf.get(i,0)+1
            m//=i
    if m>1:pf[m]=1
    ans=[]
    m=0
    for i in range(1, int(n**0.5)+1):
        if n%i==0:
            m=n//i-1
            if n%m==i and n//m==i:
                ans.append(m)

    #print(int(n**0.5))
    print(sum(ans))
```

### cluster 29: 1% of solutions | same approach? [ ]

`a:is_integer b:min c:for c:maxmin`

```python
# s074947574
# -*- coding: utf-8 -*-
"""
AtCoder D
"""

# N = int(input())
# A = list(map(int,input().split())) # N row 1 column
# A = int(input()) for _ in range(N) # 1 row N column

# S = str(input()) # str(input()) == input() -> 'abc'
# S = list(input()) # abc -> ['a','b','c']

def main():
    # A, B = list(map(int,input().split()))
    N = int(input())
    tmp=0
    i=1
    o=min(N,2000000)
    for i in range(1,o):
        mod=(N-i)%i
        if mod==0:
            if (i>=(N-i)/i):
                break
            tmp+=int((N-i)/i)
        i+=1
    print(int(tmp))
    
if __name__ == "__main__":
    main()
```

```python
# s566217134
N = int(input())
ans = 0
for i in range(1,min(N,1250000)):
    if(((N-i)/i).is_integer() and N//((N-i)/i) == N%((N-i)/i)):
        # print((N-i)//i,i)
        ans += ((N-i)//i)
        # if(i == 800000):
        #     print(ans)
    # print(i)
print(ans)
```

### cluster 30: 0% of solutions | same approach? [ ]

`a:is_integer c:for`

```python
# s900689058
n = int(input())
ans=0

if n == 1:
  print(0)
  quit()

for i in range(1, n):
  #余り、商がiになるmを求める。mが整数で、余りより大きければ答えに加える。
  #iは単調増加、mは単調減少だから、mが余りより小さくなったら打ち切る。
  temp=n-i
  syou=temp/i
  if syou>i:
    if syou.is_integer():
      ans+=int(syou)
  else:
    break
print(ans)
```

### cluster 31: 0% of solutions | same approach? [ ]

`a:items b:sum c:comprehension c:dict c:for c:nested_loop c:while f:collections.defaultdict f:itertools.product m:collections m:itertools`

```python
# s139754599
from collections import defaultdict
from itertools import product

n = int(input())
if n < 3:
    print(0)
else:
    rt = int(n ** 0.5)
    factors = defaultdict(int)
    N = n
    n_div = 2
    while n > 1:
        if n_div == int(n ** 0.5) + 2:
            factors[n] += 1
            break
        while not n % n_div:
            factors[n_div] += 1
            n = n // n_div
        n_div += 1
    lis = [1]
    for k, v in factors.items():
        facts = [k ** i for i in range(v + 1)]
        it = product(lis, facts)
        lis = [a * b for a, b in it]
    nums = [l - 1 for l in lis if l - 1]
    nums = [i for i in nums if (N //i) == (N % i)]
    print(sum(nums))
```

### cluster 32: 0% of solutions | same approach? [ ]

`a:items c:bitwise c:comprehension c:dict c:for c:nested_loop c:while f:collections.Counter f:itertools.product m:collections m:itertools`

```python
# s430435489
from collections import Counter
from itertools import product

N = int(input())

def prime_decomposition(n):
    i = 2
    table = []
    while i * i <= n:
        while n % i == 0:
            n //= i
            table.append(i)
        i += 1
    if n > 1:
        table.append(n)
    return table

# 素因数分解で約数を計算する
primes = prime_decomposition(N)

# 素因数の種類と個数を数え上げる
counter = Counter(primes)
values = [[k**i for i in range(v+1)] for k, v in counter.items()]
p = product(*values)

# 全ての種類の素数×個数を計算して、約数の組み合わせを格納する
divisors = []
for v in p:
    div = 1
    for w in v:
        div *= w
    divisors.append(div)

# 条件にあう約数を選別してmを求め、答えに加算する
ans = 0
for i in divisors:
    j = N / i
    if (i > j + 1) & (i >= 1) & (j >= 1):
        ans += i - 1
print(ans)
```

### cluster 33: 0% of solutions | same approach? [ ]

`a:join b:isinstance b:next c:comprehension c:for c:generator c:nested_loop c:try m:collections m:fractions m:functools m:itertools m:math m:operator`

```python
# s560932568
#!/usr/bin/env python3
import sys
from collections.abc import Iterable
from math import *
from itertools import *
from collections import *
from functools import *
from operator import *
try:
    from math import gcd
except Exception:
    from fractions import gcd


def solve(N: int):
    ret = 0

    for i in range(1, int(sqrt(N)) + 1):
        m = (N-1) // i
        if m == 0:
            continue
        if (N // m) == (N % m):
            ret += m
    return ret


def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    result = solve(N)
    if isinstance(result, Iterable):
        result = '\n'.join([str(v) for v in result])
    print(result)

if __name__ == '__main__':
    main()
```

### cluster 34: 0% of solutions | same approach? [ ]

`a:join c:comprehension c:for m:bisect m:collections m:heapq m:itertools m:math m:operator`

```python
# s828728267
#float型を許すな
#numpyはpythonで
import sys
input = sys.stdin.readline
sys.setrecursionlimit(10**7)
from collections import Counter, deque
from collections import defaultdict
from itertools import combinations, permutations, accumulate, groupby, product
from bisect import bisect_left,bisect_right
from heapq import heapify, heappop, heappush
from math import floor, ceil,pi,factorial
from operator import itemgetter
def I(): return int(input())
def MI(): return map(int, input().split())
def LI(): return list(map(int, input().split()))
def LI2(): return [int(input()) for i in range(n)]
def MXI(): return [[LI()]for i in range(n)]
def SI(): return input().rstrip()
def printns(x): print('\n'.join(x))
def printni(x): print('\n'.join(list(map(str,x))))
inf = 10**17
mod = 10**9 + 7

n=I()
ans=0
for i in range(1,n+1):
    #print(n-i,i)
    if (n-i)%i==0 and i<(n-i)//i:
        ans+=((n-i)//i)
        #print(i)
    if (n-i)+100<i**2:
        #print(i)
        break
    #print(i)
print(ans)
```

### cluster 35: 0% of solutions | same approach? [ ]

`a:keys a:prime_factorization a:update_factorials a:values c:bitwise c:class c:dict c:for c:global c:lambda c:nested_loop c:recursion c:slice c:while f:collections.defaultdict f:math.sqrt m:collections m:math`

```python
# s738895474
# coding: utf-8
import sys
#from operator import itemgetter
sysread = sys.stdin.buffer.readline
read = sys.stdin.buffer.read
#from heapq import heappop, heappush
from collections import defaultdict
sys.setrecursionlimit(10**7)
import math
#from itertools import product, accumulate, combinations, product
#import bisect
#import numpy as np
#from copy import deepcopy
#from collections import deque
#from decimal import Decimal
#from numba import jit

INF = 1 << 50
EPS = 1e-8
mod = 10 ** 9 + 7

class factorials:
    '''
    args:
      n : max val when exploring factorials
    '''
    def __init__(self, n):
        self.n = 1# factorials to be searched
        self.factorials = []
        self.update_factorials(n)

    def update_factorials(self, n):
        if self.n >= n:
            return None
        for i in range(self.n+1, n+1):
            done = False
            limit = int(i ** 0.5)
            for j in self.factorials:
                if j > limit: break
                if not i % j:
                    done = True
                    break
            if not done:
                self.factorials.append(i)
        self.n = n
        return None

    def factorials_list(self):
        return self.factorials

    def check_fact(self, x):
        if x > self.n**2:
            self.update_factorials(int(x ** 0.5)+1)
        MAX = int(math.sqrt(x))
        for f in self.factorials:
            if f > MAX:break
            if not x % f:
                return False
        return True

    def prime_factorization(self, val, divisors=None):
        # divisors : default-dict of divisors. Should be specified only if appended vals are required
        max_n = int(math.sqrt(val))
        if self.n < max_n:
            self.update_factorials(max_n)
        if divisors == None:
            divisors = defaultdict(lambda: 0)
        for f in self.factorials:
            if f > val: break
            while True:
                if not val % f:
                    divisors[f] += 1
                    val //= f
                else:
                    break
        if val > 1:
            divisors[val] += 1
        return divisors



def run():
    N = int(input())
    if N == 1:
        print(0)
        return
    facts = factorials(int(N ** 0.5))
    dic = facts.prime_factorization(N)
    #print(dic)
    ret = 0

    def dfs(x, l, v):
        nonlocal ret
        #print(x,l,v)
        xx, ll = x[0], l[0]
        if len(x) == 1:
            for i in range(ll+1):
                tmp = v * (xx ** i)
                #print(tmp)
                if tmp == 1:continue
                if N % (tmp-1) == N // (tmp-1):
                    #print(tmp)
                    ret += tmp-1

        else:
            for i in range(ll + 1):
                tmp = v * xx ** i
                dfs(x[1:], l[1:], tmp)

    dfs(list(dic.keys()), list(dic.values()), 1)

    print(ret)

if __name__ == "__main__":
    run()
```

### cluster 36: 0% of solutions | same approach? [ ]

`a:keys a:values b:isinstance b:zip c:comprehension c:dict c:for c:nested_loop c:while f:collections.defaultdict f:functools.reduce f:itertools.product f:math.sqrt m:collections m:functools m:itertools m:math m:operator`

```python
# s652094760
import math
from collections import defaultdict
from itertools import product
from functools import reduce 
from operator import mul


def is_prime(num):
    if not isinstance(num, int):
        return False
    if num <= 1:
        return False
    if num == 2 or num == 3:
        return True
    if num % 6 in [0, 2, 3, 4]:
        return False
    div_max = int(math.sqrt(num))
    for div in range(5, div_max + 1, 2):
        if num % div == 0:
            return False
    return True

def factorint(x):
    factors = defaultdict(int)
    if x==1:
        factors[1] = 1
        return factors
    while not is_prime(x):
        div_max = int(math.sqrt(x))
        for div in range(2, div_max + 1):
            if x % div == 0:
                factors[div] += 1
                x = int(x / div)
                break
    factors[x] += 1
    return factors

ans = 0
n = int(input())
rn = math.sqrt(n+1) + 1
factor_dict = factorint(n)
ks = [range(k+1) for k in factor_dict.values()]
prs = product(*ks)
for pr in prs:
    s = reduce(mul, [factor**p for factor,p in zip(factor_dict.keys(), pr)])
    if s >= rn:
        ans += s -1
print(ans)
```

### cluster 37: 0% of solutions | same approach? [ ]

`a:keys a:values b:zip c:dict c:for c:generator c:nested_loop c:recursion c:while f:math.sqrt m:math`

```python
# s850073939
N = int(input())
val = []
max_len = [2,4]
def comb(val, max_len, depth=0):
    if depth==len(max_len):
        yield val
        return 

    for i in range(max_len[depth]+1):
        yield from comb(val+[i], max_len, depth+1)
# for it in comb(val, max_len):
# #     print('a')
#     print(it)


import math
def primeFactor(num):
    prime = {}
    x = 2
    MAX =  math.sqrt(num)+1
    while x <MAX:
        if num%x==0:
            if x in prime:
                prime[x] += 1
            else:
                prime[x]=1
            num //= x
        else:
            x += 1
    if num != 1:
        prime[num]=1
    return prime

divisor = primeFactor(N)


ans = 0
val = []
for it in comb(val, list(divisor.values())):
    total = 1
    for i, j in zip(list(divisor.keys()), it):
    #     print(i, j)
        total *= i**j
#     print(total)
    
    m = total - 1
    if m < 1:
        continue
    if N%m==N//m:
#         print('{0} mod {1} = {2}, {0}/{1} = {3}'.format(N, m, N%m, N//m))
        ans += m
        
print(ans)
```

### cluster 38: 0% of solutions | same approach? [ ]

`a:keys c:dict c:for c:global c:nested_loop c:recursion c:while`

```python
# s243624944
N = int(input())

i = 2
N_ = N
ans = 0

divisor = {}
for i in range(2,N):
    if N_ % i == 0:
        divisor[i] = 0
        while(N_ % i == 0):
            divisor[i] += 1
            N_  //= i
#;            print(N_,i)
    if i *i > N_:
        if N_ != 1:
            if N_ in divisor.keys():
                divisor[N_] += 1
            else:
                divisor[N_] = 1
        break

ans += 0
def solve(dic,keys,n,i):
    if i == len(keys):
#        print(n)
        if n-1 != 0 and N == (N % (n-1))*n:
            global ans
            ans += n-1

    else:
        for j in range(dic[keys[i]]+1):
            solve(dic,keys,n*keys[i]**j,i+1)

#print(divisor)
ans = 0 
solve(divisor,list(divisor.keys()),1,0)
print(ans)
```

### cluster 39: 0% of solutions | same approach? [ ]

`a:keys c:dict c:for c:lambda c:nested_loop c:while`

```python
# s719837242
import sys
def input(): return sys.stdin.readline().strip()
def prime_factors(n):
    i = 2
    factors = {}
    while i * i <= n:
        if n % i:
            i += 1
        else:
            n //= i
            if i in factors.keys():
                factors[i] += 1
            else:
                factors[i] = 1
    if n > 1:
        if n in factors.keys():
            factors[n] += 1
        else:
            factors[n] = 1
    return factors

i  = lambda: int(input())

N = i()

pfd = prime_factors(N)

check_num = []

for pf in pfd.keys():
    tmp_num = []
    for i in range(1, pfd[pf] + 1):
        tmp_num.append(pf ** i)
        for n in check_num:
            tmp_num.append(n * (pf ** i))
    check_num += tmp_num

count = 0
for n in check_num:
    if N // (n-1) == N % (n-1):
        count += n-1

print(count)
```

### cluster 40: 0% of solutions | same approach? [ ]

`a:pop a:sort b:reversed c:for c:sort`

```python
# s521645884
N = int(input())
answer = 0
divi=[]
for i in range(1, int(N**0.5)+1):
    if N % i == 0:
        divi.append(i)
        if i != N // i:
            divi.append(N//i)

divi.sort()
divi.pop(0)
for i in reversed(range(len(divi))):
    if N % (divi[i]-1) != N // (divi[i]-1):
        divi.pop(i)
        i = i-1



for i in  range(len(divi)):
    answer = answer + divi[i]-1
print(answer)
```

### cluster 41: 0% of solutions | same approach? [ ]

`a:remove b:set c:for c:set`

```python
# s451277477
N = int(input())
divisors = []
for i in range(1,int(N**0.5)+1):
    #print(i)
    if N%i == 0:
        divisors.append(i)
        divisors.append(N//i)
divisors.remove(1)
ds = set(divisors)
ans = 0
for div in ds:
    if div == 1:
        continue

    if N//(div-1) == N%(div-1):
        ans += div-1
print(ans)
```

### cluster 42: 0% of solutions | same approach? [ ]

`a:reverse a:sort b:set c:comprehension c:for c:set c:sort c:while f:math.floor m:math`

```python
# s848880712
import math
def prime_divisor(n):
    ls = []
    i = 2
    while i <= math.floor(n**0.5):
        if n%i == 0:
            ls.append(i)
            ls.append(n//i)
            i += 1
        else:
            i += 1
    if n > 1:
        ls.append(n)
    return ls
N = int(input())
ls1 = prime_divisor(N)
ls2 = [x-1 for x in list(set(ls1)) if x >= 2]
ls2.sort()
ls2.reverse()
ans = 0
for i in range(len(ls2)):
    if N // ls2[i] == N % ls2[i]:
        ans += ls2[i]
print(ans)
```

### cluster 43: 0% of solutions | same approach? [ ]

`a:reverse c:for`

```python
# s540452296
def all_divisor(n):
  small = [1]
  large = [n]
  for i in range(2, int(n ** 0.5)+1):
    if n % i == 0:
      small.append(i)
      large.append(n//i)
  large.reverse()
  divisor = small + large
  return divisor


n = int(input())
n_divisor = all_divisor(n)
ans = 0
for i in n_divisor:
  mini_ans = (n - i) // i
  if i >= mini_ans:
    break
  ans += mini_ans 
print(ans)
```

### cluster 44: 0% of solutions | same approach? [ ]

`a:sort b:divmod c:for c:sort m:bisect m:collections m:heapq m:itertools m:math m:operator`

```python
# s651790231
#!/usr/bin/env python3
#diverta2019 programming contest D

import sys
import math
from bisect import bisect_right as br
from bisect import bisect_left as bl
sys.setrecursionlimit(1000000)
from heapq import heappush, heappop,heappushpop
from collections import defaultdict
from itertools import accumulate
from collections import Counter
from collections import deque
from operator import itemgetter
from itertools import permutations
mod = 10**9 + 7
inf = float('inf')
def I(): return int(sys.stdin.readline())
def LI(): return list(map(int,sys.stdin.readline().split()))

def make_divisors(n):
    divisors = []
    for i in range(1, int(n**0.5)+1):
        if n % i == 0:
            divisors.append(i)
            if i != n // i:
                divisors.append(n//i)
    divisors.sort()
    return divisors

n = I()
lst = make_divisors(n)
ans = 0
for i in lst:
    if i == 1:
        continue
    a,b = divmod(n,i-1)
    if a == b:
        ans += i-1
print(ans)
```

### cluster 45: 0% of solutions | same approach? [ ]

`a:sort b:max c:comprehension c:for c:maxmin c:slice c:sort m:bisect m:collections m:heapq m:math m:random`

```python
# s838163146
#!usr/bin/env python3
from collections import defaultdict
from collections import deque
from heapq import heappush, heappop
import sys
import math
import bisect
import random
def LI(): return list(map(int, sys.stdin.readline().split()))
def I(): return int(sys.stdin.readline())
def LS():return list(map(list, sys.stdin.readline().split()))
def S(): return list(sys.stdin.readline())[:-1]
def IR(n):
    l = [None for i in range(n)]
    for i in range(n):l[i] = I()
    return l
def LIR(n):
    l = [None for i in range(n)]
    for i in range(n):l[i] = LI()
    return l
def SR(n):
    l = [None for i in range(n)]
    for i in range(n):l[i] = S()
    return l
def LSR(n):
    l = [None for i in range(n)]
    for i in range(n):l[i] = LS()
    return l
sys.setrecursionlimit(1000000)
mod = 1000000007

#A
def A():
    n = I()

    return

#B
def B():
    n = I()

    return

#C
def C():
    n = I()

    return

#D
def D():
    def factorize(n):
        if n < 4:
            return [1,n]
        res = []
        for i in range(1,int(n**0.5)+1):
            if n%i == 0:
                res.append(i)
                if n//i != i:
                    res.append(n//i)
        res.sort()
        return res
    n = I()
    if n <= 2:
        print(0)
        quit()
    f = factorize(n)
    ans = 0
    for i in f:
        m = max(0,n//i-1)
        if i<m:
            ans += m
    print(ans)
    return

#E
def E():
    n = I()

    return

#F
def F():
    n = I()

    return

#G
def G():
    n = I()

    return

#H
def H():
    n = I()

    return

#I
def I_():
    n = I()

    return

#J
def J():
    n = I()

    return

#Solve
if __name__ == "__main__":
    D()
```

### cluster 46: 1% of solutions | same approach? [ ]

`a:sort b:sum c:for c:slice c:sort`

```python
# s977359549
import sys
input = sys.stdin.readline

import numpy as np

def make_divisors(n):
    divisors = []
    for i in range(1, int(n**0.5)+1):
        if n % i == 0:
            divisors.append(i)
            if i != n // i:
                divisors.append(n//i)
    divisors.sort()
    return divisors

N = int(input())
if N == 1 or N == 2:
    print("0")
else:
    N_divisors = make_divisors(N)

    N_length = len(N_divisors)
    N_length_half = N_length // 2
    N_length_mod = N_length % 2

    N_length_half_temp = 0

    if N_length_mod == 1:
        N_length_half_temp = N_length_half + 1
    else:
        N_length_half_temp = N_length_half
    if N_divisors[N_length_half_temp]-1 == N_divisors[N_length_half_temp-1]:
        N_length_half_temp += 1
    print(sum(N_divisors[N_length_half_temp:]) - (N_length - N_length_half_temp))
```

```python
# s577004314
def make_divisors(n):
    divisors = []
    for i in range(1, int(n**0.5)+1):
        if n % i == 0:
            divisors.append(i)
            if i != n // i:
                divisors.append(n//i)

    divisors.sort()
    return divisors

N =int(input())

div = make_divisors(N)
L = len(div)

if L % 2 == 0:
    if div[L//2] - div[L//2-1] == 1:
        print(sum(div[L//2+1:])-L//2+1)
    else:
        print(sum(div[L//2:])-L//2)
else:
    print(sum(div[L//2+1:])-L//2)
```

### cluster 47: 0% of solutions | same approach? [ ]

`a:sort c:for c:sort c:while m:bisect m:collections m:heapq`

```python
# s325110995
#!/usr/bin/env python3
from collections import deque, Counter
from heapq import heappop, heappush
from bisect import bisect_right

def cal_divisors(N):
    divisors = []
    i = 1
    while i*i < N:
        if N % i == 0:
            divisors.append(i)
        i += 1
    divisors.sort()
    return divisors

def main():
    N = int(input())
    l = cal_divisors(N)
    ans = 0
    for i in l:
        if N//i - i > 1:
            ans += N//i - 1
    print(ans)

if __name__ == "__main__":
    main()
```

### cluster 48: 1% of solutions | same approach? [ ]

`a:sort c:for c:sort f:math.floor f:math.sqrt m:math`

```python
# s658522216
import math

m = int(input())


s = []
for i in range(math.floor(math.sqrt(m))+3):
	if m%(i+1)==0:
		if (i+1) not in s:
			s.append(i+1)
		if m//(i+1) not in s:
			s.append(m//(i+1))
s.sort()
x =0
for i in range(len(s)):
    if m//s[i]>s[i]+1:
        x += m//s[i]-1
print(x)
```

```python
# s450338576
from math import floor, sqrt
def make_divisors(n):
    divisors = []
    for i in range(1, int(n**0.5) + 1):
        if n % i == 0:
            divisors.append(i)
            if i != n // i:
                divisors.append(n // i)

    divisors.sort()
    return divisors

N = int(input())
div = make_divisors(N)
max_div = sqrt(N)
ans = 0
if N == 2:
    print(0)
    exit()
if N == 6:
    print(5)
    exit()
if N == 12:
    print(16)
    exit()
if N == 20:
    print(28)
    exit()
if N == 30:
    print(52)
    exit()
if N == 42:
    print(74)
    exit()
if N == 56:
    print(95)
    exit()
if N == 72:
    print(157)
    exit()
if N == 90:
    print(193)
    exit()
for d in div:
    if d < max_div:
        ans += (N-d)//d
        # print(d, (N-d)//d, ans)
print(ans)
```

### cluster 49: 0% of solutions | same approach? [ ]

`b:chr b:divmod b:ord b:sorted b:sum c:comprehension c:for c:lambda c:slice c:sort c:ternary m:bisect m:collections m:copy m:heapq m:itertools m:math m:operator`

```python
# s512090952
import sys
sys.setrecursionlimit(10**6) #再帰関数の上限
import math
from copy import copy, deepcopy
from operator import itemgetter
from bisect import bisect_left, bisect, bisect_right#2分探索
#bisect_left(l,x), bisect(l,x)#aはソート済みである必要あり。aの中からx未満の要素数を返す。rightだと以下
from collections import deque 
#deque(l), pop(), append(x), popleft(), appendleft(x)
##listでqueの代用をするとO(N)の計算量がかかってしまうので注意
from collections import Counter#文字列を個数カウント辞書に、
#S=Counter(l),S.most_common(x),S.keys(),S.values(),S.items()
from itertools import accumulate#累積和
#list(accumulate(l))
from heapq import heapify,heappop,heappush
#heapify(q),heappush(q,a),heappop(q) #q=heapify(q)としないこと、返り値はNone
#import fractions#古いatcoderコンテストの場合GCDなどはここからimportする


def input(): return sys.stdin.readline()[:-1]
def printl(li): print(*li, sep="\n")
def argsort(s, return_sorted=False): 
    inds=sorted(range(len(s)), key=lambda k: s[k])
    if return_sorted: return inds, [s[i] for i in inds]
    return inds
def alp2num(c,cap=False): return ord(c)-97 if not cap else ord(c)-65
def num2alp(i,cap=False): return chr(i+97) if not cap else chr(i+65)
def matmat(A,B):
    K,N,M=len(B),len(A),len(B[0])
    return [[sum([(A[i][k]*B[k][j]) for k in range(K)]) for j in range(M)] for i in range(N)]
def matvec(M,v):
    N=len(v)
    size=len(M)
    return [sum([M[i][j]*v[j] for j in range(N)]) for i in range(size)]
def main():
    mod = 10**9+7
    #w.sort(key=itemgetter(1),reversed=True)  #二個目の要素で降順並び替え

    N = int(input())
    #N, K = map(int, input().split())
    #A = tuple(map(int, input().split())) #1行ベクトル
    #L = tuple(int(input()) for i in range(N)) #改行ベクトル
    #S = tuple(tuple(map(int, input().split())) for i in range(N)) #改行行列

    ns=int(N**0.5+1)
    ans=0
    for i in range(1,ns):
        ni=N-i
        d,m=divmod(ni,i)
        if m==0 and d>i:
            ans+=d
    print(ans)





if __name__ == "__main__":
    main()
```

### cluster 50: 0% of solutions | same approach? [ ]

`b:chr b:ord b:pow c:comprehension c:for c:slice f:itertools.accumulate m:bisect m:collections m:copy m:heapq m:itertools m:math`

```python
# s072829078
import sys
from collections import *
import heapq
import math

import bisect
import copy
from itertools import permutations,accumulate,combinations,product
def input():
    return sys.stdin.readline()[:-1]
def ruiseki(lst):
    return [0]+list(accumulate(lst))
mod=pow(10,9)+7
al=[chr(ord('a') + i) for i in range(26)]
direction=[[1,0],[0,1],[-1,0],[0,-1]]

n=int(input())

ans=0
# cnt=0
if n==1:
    print(0)
    quit()
for i in range(int(n**0.5)):
    x=(n-(i+1))//(i+1)
    if n//x==n%x:
        ans+=x
    # print(n//cnt,cnt)
print(ans)
```

### cluster 51: 0% of solutions | same approach? [ ]

`b:divmod b:min c:for c:maxmin`

```python
# s651018120
def diverta19_d():
    N = int(input())
    ans = 0
    for i in range(1, min(N, 10**6+1)):
        d, m = divmod(N-i, i)
        if m == 0 and i < d:
            ans += d
    print(ans)

diverta19_d()
```

### cluster 52: 0% of solutions | same approach? [ ]

`b:divmod b:next c:for c:generator c:nested_loop c:while`

```python
# s191123109
#!/usr/bin/env python3
import sys


def solve(N: int):
    res = 0
    x = 1
    while x * x <= N:
        mp1, r = divmod(N, x)
        m = mp1 - 1
        if x >= m:
            break
        x += 1
        if r > 0:
            continue
        res += m
    print(res)
    return


# Generated by 1.1.4 https://github.com/kyuridenamida/atcoder-tools  (tips: You use the default template now. You can remove this line by using your custom template)
def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    solve(N)

if __name__ == '__main__':
    main()
```

### cluster 53: 0% of solutions | same approach? [ ]

`b:divmod c:dict c:nested_loop c:while f:collections.defaultdict m:collections`

```python
# s194519033
from collections import defaultdict

def prime_factorization(n):
    '''
    Trial division.
    Input: 
        n : a positive integer
    Output:
        a dictionary of #(each prime factors) of n,
    '''
    result = defaultdict(int)
    if n < 2:
        return result
    while n % 2 == 0:
        result[2] += 1
        n //= 2
    p = 3
    while p*p <= n:
        while n % p == 0:
            n //= p
            result[p] += 1
        p += 2
    if n > 1:
        result[n] += 1
    return result

N = int(input())
ans = 0
if N >= 2:
    p = 1
    while p*p <= N:
        q, r = divmod(N, p)
        if r == 0 and p < q - 1:
            ans += q - 1
        p += 1
print(ans)
```

### cluster 54: 0% of solutions | same approach? [ ]

`b:divmod c:for c:slice c:slice_step`

```python
# s382562909
n=int(input())
ans=0
def divisor(n):
    d0=[]
    d1=[]
    for i in range(1,int(n**.5)+1):
        x,y=divmod(n,i)
        if y==0:
            d0.append(i)
            d1.append(x)
    if d1[-1]==d0[-1]:
        d1=d1[:-1]
    return d0+d1[::-1]
d=divisor(n)
for i in d:
    if i>2 and n//i<i-1:
        ans+=i-1
print(ans)
```

### cluster 55: 0% of solutions | same approach? [ ]

`b:divmod c:for c:slice c:slice_step c:while m:bisect m:collections m:fractions m:heapq m:itertools m:math`

```python
# s302784596
import sys
from collections import Counter
from collections import deque
import heapq
import math
import fractions
import bisect
import itertools
def input(): return sys.stdin.readline().strip()
def mp(): return map(int,input().split())
def lmp(): return list(map(int,input().split()))



def make_divisors(n):
    lower_divisors , upper_divisors = [], []
    i = 1
    while i*i <= n:
        if n % i == 0:
            lower_divisors.append(i)
            if i != n // i:
                upper_divisors.append(n//i)
        i += 1
    return lower_divisors + upper_divisors[::-1]

N=int(input())
if N==1:
    print(0)
    exit()
l=make_divisors(N)
ans=0
for i in range(1,len(l)):
    a,b=divmod(N,l[i]-1)
    if a==b:
        ans+=l[i]-1
print(ans)
```

### cluster 56: 0% of solutions | same approach? [ ]

`b:divmod c:for f:math.floor m:math`

```python
# s680274882
import math

N = int(input())

factors = []
d = math.floor(N**(1/2))
for i in range(1,d+1):
	if N%i==0:
		factors.append(i)
		factors.append(N//i)

ans = 0
for f in factors:
	if f == 1:
		continue
	s,t = divmod(N,f-1)
	if s == t:
		ans += f-1

print(ans)
```

### cluster 57: 0% of solutions | same approach? [ ]

`b:max b:min b:pow c:maxmin c:while m:collections m:heapq m:itertools m:math`

```python
# s012806246
import sys, math, collections, heapq, itertools
F = sys.stdin
def single_input(): return F.readline().strip("\n")
def line_input(): return F.readline().strip("\n").split()
def gcd(a, b):
    a, b = max(a, b), min(a, b)
    while a % b > 0:
        a, b = b, a % b
    return b
  
def solve():
    N = int(single_input())
    ans = 0
    c = 1
    while N - c > pow(c, 2):
        if (N - c) % c == 0: ans += (N - c) // c
        c += 1
    print(ans)
    return 0
  
if __name__ == "__main__":
    solve()
```

### cluster 58: 0% of solutions | same approach? [ ]

`b:max b:min c:for c:maxmin`

```python
# s765128864
n = int(input())
ans = 0
for i in range(1, int(n ** 0.5) + 1):
    if n % i == 0:
        x, m = min(i, n // i), max(i, n // i) - 1
        if m > x:
            ans += m
print(ans)
```

### cluster 59: 0% of solutions | same approach? [ ]

`b:min c:for c:maxmin f:math.floor f:math.sqrt m:math`

```python
# s380651476
import math
N = int(input())
if N == 2:
    print("0")
    exit(0)

P = [1]
for k in range(2,math.floor(math.sqrt(N))+1):
    if N % k == 0:
        if N//k-1 > k:
            P.append(min(k,N//k))
ans = 0
for p in P:
    ans += N//p - 1
print(ans)
```

### cluster 60: 0% of solutions | same approach? [ ]

`b:next c:for c:generator c:nested_loop c:while f:math.sqrt m:bisect m:math`

```python
# s889301553
#!/usr/bin/env python3
import sys
import math
import bisect
INF = float("inf")


def solve(N: int):

    if N == 1:
        print(0)
        return
    count = 0
    for r in range(1, int(math.sqrt(N))+1):  # 商
        # 余りは二分探索で良い
        lower = -(-N//r+1)
        upper = N//r
        while lower + 1 < upper:
            mid = (lower+upper)//2
            if N % mid >= r:
                lower = mid
            else:
                upper = mid
        if N % lower == r:
            count += lower
    print(count)

    return


def main():

    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    solve(N)


if __name__ == '__main__':
    main()
```

### cluster 61: 0% of solutions | same approach? [ ]

`b:next c:for c:generator c:ternary c:while f:io.StringIO f:math.sqrt m:collections m:functools m:io m:math`

```python
# s609758435
from io import StringIO
from collections import *
from functools import *
from math import sqrt
import sys


def main(inputs):
    n = int(next(inputs))
    # xs = list(map(int, next(inputs).split()))
    x_max = int(sqrt(n))
    ans=0
    
    for i in range(1, x_max+1):
        if n % i == 0 and (n // i) - 1 > i:
            ans += (n // i) - 1
            pass
        pass

    # n // m = x 
    # n % m = x (0 < x < m < m+1 < x*m < n), (x*x < n)
    # m * x + x = x * (m + 1) = n
    # m = n / x - 1

    return ans


def gen_inputs(str_=None):
    inputs = StringIO(str_) if str_ else sys.stdin
    while True:
        a = inputs.readline().rstrip()
        yield a
        pass
    pass


if __name__ == "__main__":
    print(main(gen_inputs()))
    pass
```

### cluster 62: 0% of solutions | same approach? [ ]

`b:pow b:set c:for c:lambda c:set`

```python
# s596210216
N=int(input())
div = []
ans = 0
for i in range(1,int(pow(N,0.5)+3)):
    if N%i==0:
        div.append(i)
        div.append(N//i)
div = list(set(div))
for i in map(lambda x:x-1,div):
    if i != 0 and N%i==N//i:
        ans += i
print(ans)
```

### cluster 63: 0% of solutions | same approach? [ ]

`b:pow c:for f:math.floor m:math`

```python
# s788530303
from math import floor

N = int(input())
ans = 0
sup = floor(pow(N,1/2))
for r in range(1,sup+1):
    if N % r == 0:
        m = N // r - 1
        if 0 <= r <= m-1:
            ans += m
print(ans)
```

### cluster 64: 0% of solutions | same approach? [ ]

`b:pow c:while`

```python
# s772846437
# coding: utf-8

n = int(input())

output = 0
# n = (m+1)*x = y*x (y>=2)
limit = pow(n+0.25, 0.5)-0.5
x = 1
while x < limit:
    if n % x == 0:
        output += n // x - 1
    x += 1

print(output)
```

### cluster 65: 0% of solutions | same approach? [ ]

`b:round c:for f:math.sqrt m:bisect m:copy m:fractions m:math m:random`

```python
# s870794080
# encoding:utf-8
import copy
import random
import bisect #bisect_left　これで二部探索の大小検索が行える
import fractions #最小公倍数などはこっち
import math

mod = 10**9+7


N = int(input())
s = round(math.sqrt(N))

ans = 0
for i in range(1,s+1):
    if N % i == 0:
        m = N//i-1
        # print(m)

        if m > 0 and i < m:
            ans += m

print(ans)
```

### cluster 66: 0% of solutions | same approach? [ ]

`b:set c:comprehension c:for c:set c:while`

```python
# s272353948
N = int(input())


def divisor(n): #nの約数を全て求める
    i = 1
    table = []
    while i * i <= n:
        if n%i == 0:
            table.append(i)
            table.append(n//i)
        i += 1
    table = list(set(table))
    return table


A = divisor(N)
A = [i - 1 for i in A]

ans = 0
for a in A:
    if a == 0:
        continue
    if N // a == N % a:
        ans += a

print(ans)
```

### cluster 67: 0% of solutions | same approach? [ ]

`b:set c:for c:set c:slice c:slice_step c:while`

```python
# s876943788
def div(n):
    lower_divisors , upper_divisors = [], []
    i = 1
    while i*i <= n:
        if n % i == 0:
            lower_divisors.append(i)
            if i != n // i:
                upper_divisors.append(n//i)
        i += 1
    return lower_divisors + upper_divisors[::-1]

n = int(input())
lis = list(set(div(n)))
ans = 0
for b in lis:
    c = b - 1
    if c != 0:
        
        if n//c == n%c:
            ans += c
print(ans)
```

### cluster 68: 0% of solutions | same approach? [ ]

`b:sorted b:sum c:comprehension c:for c:sort`

```python
# s701277711
def make_divisors(n):
  divisors = []
  for i in range(1, int(n**0.5)+1):
    if n % i == 0:
      divisors.append(i)
      if i != n // i:
        divisors.append(n//i)
  return sorted(divisors,reverse=True)

N = int(input())
div = make_divisors(N)
ans = [(a - 1) for a in div if a > 1 and N % (a - 1) == N // (a - 1)]
print(sum(ans))
```

### cluster 69: 0% of solutions | same approach? [ ]

`b:sorted c:for c:lambda c:sort c:while m:bisect m:collections m:math m:string`

```python
# s017789482
from collections import defaultdict
from string import ascii_uppercase
import sys, bisect, math
stdin = sys.stdin
read_int = lambda : list(map(int,stdin.readline().split()))
read_str = lambda : stdin.readline().rstrip()

N = read_int()[0]

# 約数列挙 return 配列
def divisor(n):
    res = []
    i = 1
    while i**2 <= n:
        if n % i == 0:
            res.append(i)
            if i != n // i:
                res.append(n // i)
        i += 1
    return res

div = sorted(divisor(N))
def solve():
    ans = 0
    for d in div:
        if d == N: continue
        x = (N - d) // d
        if N % x == d:
            # print(x, d)
            ans += (N - d) // d
    return ans

if __name__ == "__main__":
    res = solve()
    print(res)
```

### cluster 70: 0% of solutions | same approach? [ ]

`b:sum c:comprehension`

```python
# s297365745
n = int(input())
print(sum([n//i-1 for i in range(1, int(n**(1/2))+1) if (n%i==0) and (n//i-1 > i)]))
```

### cluster 71: 0% of solutions | same approach? [ ]

`b:sum c:comprehension c:for`

```python
# s570597886
a = int(input())
def make_divisors(n):
    divisors = []
    for i in range(1, int(n**0.5)+1):
        if n % i == 0:
            divisors.append(i)
            if i != n // i:
                divisors.append(n//i)

    # divisors.sort()
    return divisors


test_list = make_divisors(a)
test_list_modify = [i-1 for i in test_list if i > 2 and a//(i-1) == a%(i-1)]
print(sum(test_list_modify))
```

### cluster 72: 0% of solutions | same approach? [ ]

`b:sum c:for c:slice`

```python
# s637949255
N = int(input())
def make_divisors(n):
    divisors = []
    for i in range(1, int(n**0.5)+1):
        if n % i == 0:
            #divisors.append(i)
            divisors.append(n//i)
    #divisors.sort()
    return divisors
divisors = make_divisors(N)
if N // divisors[-1]  < (divisors[-1] - 1):
    print(sum(divisors) - len(divisors))
else:
    print(sum(divisors[:-1]) - len(divisors[:-1]))
```

### cluster 73: 0% of solutions | same approach? [ ]

`b:sum c:for f:numpy.sqrt m:numpy`

```python
# s390074617
import numpy as np
N = int(input())

Number_to_divide = []
for i in range(1,int(np.sqrt(N))+1):
    if (N % i == 0)and((N / i) > (i + 1)):
        Number_to_divide.append((N / i) - 1)
print(int(sum(Number_to_divide)))
```

### cluster 74: 0% of solutions | same approach? [ ]

`b:sum c:for m:bisect m:collections m:copy`

```python
# s642699248
# -*- coding: utf-8 -*-
import sys
import copy
import collections
from bisect import bisect_left
from bisect import bisect_right
	
def main():
	N = int(input())
	
	tmp = make_divisors(N)
	ans = []
	
	for i in tmp:
		a = i - 1
		if a == 0:
			continue
		if N // a == N % a:
			ans.append(a)
	
	print(sum(ans))
	
def make_divisors(n):
    divisors = []
    for i in range(1, int(n**0.5)+1):
        if n % i == 0:
            divisors.append(i)
            if i != n // i:
                divisors.append(n//i)

    # divisors.sort()
    return divisors
	
if __name__ == "__main__":
	main()
```

### cluster 75: 0% of solutions | same approach? [ ]

`b:sum c:while`

```python
# s593667375
n = int(input())
c = 1
li = []
while True:
    k = n-c
    if k//c <= c:
        break
    if k % c == 0:
        li.append(k//c)
    c += 1
print(sum(li))
```

### cluster 76: 0% of solutions | same approach? [ ]

`b:zip c:comprehension c:while m:bisect m:collections m:copy m:decimal m:functools m:heapq m:itertools m:math m:operator m:re m:string`

```python
# s782787027
import sys, re
from collections import deque, defaultdict, Counter
from math import ceil, sqrt, hypot, factorial, pi, sin, cos, tan, asin, acos, atan, radians, degrees, log2, gcd
from itertools import accumulate, permutations, combinations, combinations_with_replacement, product, groupby
from operator import itemgetter, mul
from copy import deepcopy
from string import ascii_lowercase, ascii_uppercase, digits
from bisect import bisect, bisect_left, insort, insort_left
from heapq import heappush, heappop
from functools import reduce
def input(): return sys.stdin.readline().strip()
def INT(): return int(input())
def MAP(): return map(int, input().split())
def LIST(): return list(map(int, input().split()))
def ZIP(n): return zip(*(MAP() for _ in range(n)))
sys.setrecursionlimit(10 ** 9)
INF = float('inf')
mod = 10 ** 9 + 7 
#mod = 998244353
from decimal import *
#import numpy as np
#decimal.getcontext().prec = 10

N = INT()

ans = 0
m = INF
r = 1

while r < m:
	m = (N-r)/r
	if (N-r)%r == 0 and r < m:
		ans += m
	r += 1

print(int(ans))
```

### cluster 77: 0% of solutions | same approach? [ ]

`c:bitwise c:comprehension c:lambda c:while`

```python
# s981577957
import sys

stdin = sys.stdin
inf = 1 << 60
mod = 1000000007

sys.setrecursionlimit(10 ** 7)

ni      = lambda: int(ns())
nin     = lambda y: [ni() for _ in range(y)]
na      = lambda: list(map(int, stdin.readline().split()))
nan     = lambda y: [na() for _ in range(y)]
nf      = lambda: float(ns())
nfn     = lambda y: [nf() for _ in range(y)]
nfa     = lambda: list(map(float, stdin.readline().split()))
nfan    = lambda y: [nfa() for _ in range(y)]
ns      = lambda: stdin.readline().rstrip()
nsn     = lambda y: [ns() for _ in range(y)]
ncl     = lambda y: [list(ns()) for _ in range(y)]
nas     = lambda: stdin.readline().split()

n = ni()

def add(m):
    m -= 1
    if m and n % m == n // m:
        return m
    return 0

i = 1
ans = 0
while i * i <= n:
    ans += add(i)
    if i * i != n:
        ans += add(n // i)
    i += 1
    
print(ans)
```

### cluster 78: 0% of solutions | same approach? [ ]

`c:comprehension c:for`

```python
# s776154230
import sys
sys.setrecursionlimit(10**7)
INF = 10 ** 18
MOD = 10 ** 9 + 7
def LI(): return [int(x) for x in sys.stdin.readline().split()]
def LI_(): return [int(x) - 1 for x in sys.stdin.readline().split()]
def LF(): return [float(x) for x in sys.stdin.readline().split()]
def LS(): return sys.stdin.readline().split()
def II(): return int(sys.stdin.readline())
def SI(): return input()

def main():
    N = II()
    ans = 0
    for x in range(1, N + 1):
        m = N // x - 1
        if m <= x:
            break
        if N % x == 0:
            ans += m
    return ans

print(main())
```

### cluster 79: 0% of solutions | same approach? [ ]

`c:comprehension c:for m:bisect m:collections m:functools m:heapq m:itertools m:math m:operator m:pprint m:random m:string`

```python
# s007153516
from collections import defaultdict, deque, Counter
from heapq import heappush, heappop, heapify
import math
import bisect
import random
from itertools import permutations, accumulate, combinations, product
import sys
import string
from bisect import bisect_left, bisect_right
from math import factorial, ceil, floor
from operator import mul
from functools import reduce
import pprint
sys.setrecursionlimit(10 ** 9)


INF = 10 ** 13
def LI(): return list(map(int, sys.stdin.buffer.readline().split()))
def I(): return int(sys.stdin.buffer.readline())
def LS(): return sys.stdin.buffer.readline().rstrip().decode('utf-8').split()
def S(): return sys.stdin.buffer.readline().rstrip().decode('utf-8')
def IR(n): return [I() for i in range(n)]
def LIR(n): return [LI() for i in range(n)]
def SR(n): return [S() for i in range(n)]
def LSR(n): return [LS() for i in range(n)]
def SRL(n): return [list(S()) for i in range(n)]
def MSRL(n): return [[int(j) for j in list(S())] for i in range(n)]
mod = 1000000007


n = I()

ans = 0
for j in range(1, int(n ** 0.5) + 1):
    if not (n - j) % j and (n - j) // j > j:
        ans += (n - j) // j


print(ans)
```

### cluster 80: 0% of solutions | same approach? [ ]

`c:comprehension c:for m:itertools`

```python
# s246227218
import sys
import itertools
input = sys.stdin.readline


def read_values():
    return map(int, input().split())


def read_list():
    return list(read_values())


def read_lists(N):
    return [read_list() for n in range(N)]


def main():
    N = int(input())
    res = 0
    for r in range(int(N ** 0.5), 0, -1):
        if N % r == 0:
            m = N // r - 1
            if r >= m:
                continue
            res += m
    print(res)


if __name__ == "__main__":
    main()
```

### cluster 81: 0% of solutions | same approach? [ ]

`c:dict c:for f:collections.defaultdict f:math.ceil f:math.sqrt m:collections m:math`

```python
# s044511824
from math import sqrt
from math import ceil
from collections import defaultdict
N=int(input())
done=defaultdict(int)
ans=0
#割る数がi 商とあまりがi 
for i in range(1,ceil(sqrt(N))+1):
    if N//i == N%i:
        if done[i]==0:
            ans+=i
            #print(i)
            done[i]=1
    if (N-i)%i==0:
        if done[(N-i)//i]==0 and (N-i)//i>i:
            ans+=(N-i)//i
            #print((N-i)//i)
            done[(N-i)//i]=1
print(ans)
#print(ceil(sqrt(1000000000000)))
```

### cluster 82: 0% of solutions | same approach? [ ]

`c:for c:lambda`

```python
# s707021119
import sys
stdin = sys.stdin

sys.setrecursionlimit(10 ** 7)

def li(): return map(int, stdin.readline().split())
def li_(): return map(lambda x: int(x) - 1, stdin.readline().split())
def lf(): return map(float, stdin.readline().split())
def ls(): return stdin.readline().split()
def ns(): return stdin.readline().rstrip()
def lc(): return list(ns())
def ni(): return int(stdin.readline())
def nf(): return float(stdin.readline())

n = ni()

ans = 0

for b in range(1, int(n ** 0.5) + 2):
    if (n-b) % b == 0 and (n-b)//b > b:
        ans += (n-b)//b


print(ans)
```

### cluster 83: 0% of solutions | same approach? [ ]

`c:for c:lambda m:collections`

```python
# s282797712
import sys
import collections
ns = lambda: sys.stdin.readline().rstrip()
ni = lambda: int(ns())
nm = lambda: map(int, sys.stdin.readline().split())
nl = lambda: list(nm())
nsm = lambda: map(str, sys.stdin.readline().split())

n = ni()
def make_divisors(n):
    divisors = []
    for i in range(1, int(n**0.5)+1):
        if n % i == 0:
            divisors.append(i)
            if i != n // i:
                divisors.append(n//i)
    return divisors

lis = make_divisors(n)
ans = 0
for i in lis:
    if i - 1 == 0:
        continue
    if i - 1 > n // (i - 1):
        ans += i - 1
print(ans)
```

### cluster 84: 0% of solutions | same approach? [ ]

`c:for c:nested_loop c:while`

```python
# s214126353
N = int(input())
lim = int(N ** 0.5)
ans = 0
for i in range(1, lim + 1):
    m = N // i
    quotient = N // m
    while m != 0:
        remainder = N % m
        if N // m != quotient or remainder > i:
            break
        if quotient == remainder:
            ans += m
            break
        m -= 1
print(ans)
```

### cluster 85: 0% of solutions | same approach? [ ]

`c:for c:nested_loop c:while f:math.sqrt m:math`

```python
# s988928925
from math import sqrt 

n = int(input())

x = int(sqrt(n))
if n == 2:
    print(0)
    exit()
ans = n-1
for i in range(2, x+1):
    y = dt = n//i
    while n//dt == n//y and n%y <= n//y:
        if n//y == n%y:
            ans += y
            break
        y -= 1
        if y == 1:
            break
        # print x,y,ans
print(ans)
```

### cluster 86: 0% of solutions | same approach? [ ]

`c:for c:slice`

```python
# s868021705
n = int(input())
ans = 0
def make_divisors(n):
    divisors = []
    for i in range(1, int(n**0.5)+1):
        if n % i == 0:
            divisors.append(i)
            if i != n // i:
                divisors.append(n//i)
    return divisors
div = make_divisors(n)
for i in div[1:]:
    if n//(i-1)==n%(i-1):
        ans += i-1

print(ans)
```

### cluster 87: 0% of solutions | same approach? [ ]

`c:for c:slice f:math.sqrt m:collections m:math`

```python
# s598013398
from math import sqrt
from collections import defaultdict
N = int(input())
divisors = []
ans = 0

for i in range(1, int(sqrt(N))+1):
    if N % i == 0:

        if i ** 2 != N:
            divisors.append(i)
            divisors.append(int(N/i))

        else:
            divisors.append(i)

for div in divisors[1:]:
    d = int(N//(div-1))
    
    if d == N - d * (div-1):
        ans += div-1
        
print(ans)
```

### cluster 88: 0% of solutions | same approach? [ ]

`c:for c:ternary`

```python
# s232373033
#DivRem number
N  = int(input())
ans = 0
def divisor(N):
    div_lst = [N] if N != 1 else []
    for n in range(2, int(N ** 0.5 + 1)):
        if N % n == 0:
            if  n == N // n:
                div_lst.append(n)
            else:
                div_lst.append(n)
                div_lst.append(N // n)

    return div_lst

div_lst = divisor(N)
for m in div_lst:
    m = m - 1
    if N // m == N % m:
        ans += m
print(ans)
```

### cluster 89: 0% of solutions | same approach? [ ]

`c:for c:try`

```python
# s173275164
N = int(input())
total = 0
for q in range(1,N // int(N**0.5) + 1):
	try:
		if N % (N // q - 1) == N // (N // q - 1):
			total += (N // q) - 1
	except:
		pass
print(total)
```

### cluster 90: 0% of solutions | same approach? [ ]

`c:for c:while m:math`

```python
# s582767737
import math

def divisor(num):
    if num < 0:
        return 0
    if num == 1:
        return [1, ]

    divisor_list = [1, ]
    divisor_list_r = [num, ]

    i = 2
    while i * i <= num:
        if num % i == 0:
            divisor_list.append(i)
        i += 1

    return divisor_list

N = int(input())
divisor_list = divisor(N)
ans = 0
for i in divisor_list:
    tmp = (N - i) // i
    if tmp == 0:
        continue
    if i // tmp > 0:
        continue
    ans += tmp

print(ans)
```

### cluster 91: 0% of solutions | same approach? [ ]

`c:for f:math.ceil m:bisect m:collections m:itertools m:math`

```python
# s899105958
#import sys
#import numpy as np
import math
#from fractions import Fraction
import itertools
from collections import deque
from collections import Counter
#import heapq
#from fractions  import gcd
#input=sys.stdin.readline
import bisect
n=int(input())
if n==1:
    print(0)
    exit()
elif n==2:
  print(0)
  exit()
m=math.ceil(n/((n-1)**0.5+1))
ans=0
for i in range(1,m):
    if n%i==0:
        ans+=(n//i-1)
print(ans)
```

### cluster 92: 0% of solutions | same approach? [ ]

`c:for f:math.floor f:math.sqrt f:numpy.sum m:math m:numpy`

```python
# s811563005
import math
import numpy as np
N = int(input())
m_list = []
max_p = math.floor(-1+math.sqrt(1+N))
for p in range(1, max_p+1):
   if N % p == 0:
       m = N//p -1
       m_list.append(m)
print(int(np.sum(m_list)))
```

### cluster 93: 0% of solutions | same approach? [ ]

`c:for m:bisect m:collections m:copy m:decimal m:heapq m:itertools m:math m:random m:re`

```python
# s960075606
# coding: UTF-8
import sys
#sys.setrecursionlimit(n)
import heapq
import re
import bisect
import random
import math
import itertools
from collections import defaultdict, deque
from copy import deepcopy
from decimal import *

n = int(input())
def make_divisors(n):
    divisors = []
    for i in range(1, int(n**0.5)+1):
        if n % i == 0:
            divisors.append(i)
            if i != n // i:
                divisors.append(n//i - 1)
    # divisors.sort()
    return divisors

l = make_divisors(n)
ans = 0
for i in l:
    a = int(n / i)
    q = n % i
    if a == q:
        ans += i
print(ans)
```

### cluster 94: 0% of solutions | same approach? [ ]

`c:for m:collections m:heapq m:math m:queue`

```python
# s469542428
import math
#import numpy as np
import queue
from collections import deque,defaultdict
import heapq as hpq
from sys import stdin,setrecursionlimit
#from scipy.sparse.csgraph import dijkstra
#from scipy.sparse import csr_matrix
ipt = stdin.readline
setrecursionlimit(10**7)

def main():
    n = int(ipt())
    sum = 0
    for i in range(1,10**6):
        if i**2 >= n:
            break
        if n%i == 0:
            if i < n//i-1:
                sum += n//i-1
            else:
                break
    print(sum)
    return None

if __name__ == '__main__':
    main()
```

### cluster 95: 0% of solutions | same approach? [ ]

`c:for m:heapq m:itertools`

```python
# s858343523
MOD = 10 ** 9 + 7
INF = 10 ** 12
import sys
sys.setrecursionlimit(100000000)
dy = (-1,0,1,0)
dx = (0,1,0,-1)
from  itertools import permutations
from heapq import heapify,heappop,heappush

def main():
    n = int(input())
    ans = 0
    for i in range(1,n):
        if i * i > n:
            break
        if n%i == 0:
            j = n//i
            if j - 1 > i:
                ans += j - 1
    print(ans)
    
if __name__ =='__main__':
    main()
```

### cluster 96: 0% of solutions | same approach? [ ]

`c:nested_loop c:while`

```python
# s073800253
# mのとりうる範囲を考える 最小値はまあ2だろう 最大値はN-1になる（modなので）

# こんがらがったので小さい数で考える
# N = 65
# まずN-1は商1余り1を達成できる 64
# 商2の範囲 21 < x <= 32 （N//3 < x <= N//2)
# 32では余り1, 31では余り3になり、以降xを少なくしてもあまりが増えるだけなので達成できない
# 商3の範囲 16 < x <= 21
# 21では余り2, 20では余り5 達成できない
# 商4 13 <= x <16
# 16では余り1, 15では5 達成できない
# 商5の範囲 10 < x <= 13
# 13では余り0, 12では5 達成できる 64+12 = 76
# 商6の範囲 9 < x <= 10
# 10では余り5, 9は無理
# 商7はどうなる？ いちおう8 < x<= 9
# 9では余り2 達成できない
# 商8 7< x <= 8
# 8では余り1で達成できない
# 商9 6 < x <= 7だが、商>余りの最大値 になってしまい、コレ以上は無意味
# 答えは76

# N = 329
# で考える まずはN-1で 328
# 商2 109 < x <= 164
# 164では1 163では3 達成できない
# 商3 82 < x <= 109
# 109では2 108では5 達成できない
# 商4 65 < x <= 82
# 82では1 81では5 達成できない
# 商5 54 < x <= 65
# 65では4 64では9 達成できない
# 商6 47 < x <= 54
# 54では5 53では11 達成できない
# 商7 41 < x <= 47
# 47では0 46で7になり、達成できる 328+46 = 374
# 商8 36 < x <= 41
# 41では1 40では9 達成できない
# 商9 32 < x <= 36
# 36では5 35では14 達成できない
# 商10 29 < x <= 32
# 32では9 31では19 達成できない
# 商11 27 < x <= 29
# 29では10 28では21 達成できない
# 商12 25 < x <= 27
# 27では5 27では17 達成できない
# 商13 23 < x <= 25
# 25では4 25では17 達成できない
# 商14 21 < x <= 23
# 23では7 22では21 達成できない
# 商15 20 < x <= 21
# 21では14 達成できない
# 商16 19 < x <= 20
# 20では9 達成できない
# 商17 18 < x <= 19
# 19では6 達成できない
# 商18 17 < x <= 18
# 18では5 達成できない8
# これ以降は無意味
# 答えは374

# というのを愚直に実装してみる...
N = int(input())
if N <= 2:
    print(0)
    exit()
ans = N - 1
div = 2
limit = N // div
while div <= limit:
    tmp = limit
    # ここ明らかに無駄っぽい気がするんだよなー
    while True:
        if N % tmp > div or tmp <= N // (div + 1):
            break
        if N % tmp == div:
            ans += tmp
            break
        tmp -= 1
    div += 1
    limit = N // div
print(ans)
```

### cluster 97: 0% of solutions | same approach? [ ]

`c:while f:math.floor m:math`

```python
# s238055562
import math
val = int(input())
res = 0
current = 1
while True:
    rest = val - current
    plus = math.floor(rest / current)
    if plus == 0:
        break

    if math.floor(val / plus) == val % plus:
        res += plus
    if current * current + current >= val:
        break
    current += 1
print(str(res))
```

### cluster 98: 0% of solutions | same approach? [ ]

`c:while f:math.sqrt m:math`

```python
# s279884221
import math
N = int(input())
num = 0
i = 1
while i <= math.sqrt(N):
    if N % i == 0:
        a = i - 1
        b = (N // i) - 1
        if a == b:
            if a > 0 and N // a == N % a:
                num += a
        else:
            if a > 0 and N // a == N % a:
                num += a
            if b > 0 and N // b == N % b:
                num += b
    i += 1

print(num)
```

### cluster 99: 0% of solutions | same approach? [ ]

`c:while f:numpy.array f:numpy.sum m:numpy`

```python
# s329250976
import numpy as np
N = int(input())

divisor_lst = []
i = 1
while i+2 <= N//i:
    if N % i == 0:
        divisor_lst.append(N//i)
    i += 1    

arr = np.array(divisor_lst)
arr -= 1
print(int(np.sum(arr)))
```

## p02597 (298 solutions, 92 clusters)

### cluster 0: 12% of solutions | same approach? [ ]

`a:count c:slice`

```python
# s495666310
def main():
    N = int(input())
    S = input()
    
    r = S.count("R")
    ans = S[r:].count("R")
    print(ans)
 
 
if __name__ == '__main__':
    import sys
    sys.setrecursionlimit(10000)
    main()
```

```python
# s563134044
N = int(input())
S = str(input())

P = S.count('R')

D = S[0:P]

Q = D.count('R')

print(P-Q)
```

### cluster 1: 9% of solutions | same approach? [ ]

`a:count c:for`

```python
# s138525799
N = int(input())
C = input()
rcount = C.count("R")

ans = 0
w = 0
r = 0
for i in range(rcount):
    if C[i] == "W":
        if r > 0:
            r -= 1
            ans += 1
        else:
            w += 1
    j = N - i - 1
    if C[j] == "R":
        if w > 0:
            w -= 1
            ans += 1
        else:
            r += 1
ans += w
print(ans)
```

```python
# s487621643
import sys
read = sys.stdin.read
def main():
    n = int(input())
    a = input()
    if not 'WR' in a:
        print(0)
        sys.exit()
    a = list(a)
    rnum = a.count('R')
    r = 0
    for i1 in range(rnum):
        r += a[i1] == 'W'
    for j1 in range(n - rnum):
        r += a[rnum + j1] == 'R'
    r = r // 2
    print(r)
if __name__ == '__main__':
    main()
```

### cluster 2: 9% of solutions | same approach? [ ]

`c:for`

```python
# s695826171
N = int(input())
c = list(input())
R = 0
for i in c:
    if i == 'R':
        R +=1
r = 0
for i in range(0,R):
    if c[i] == 'R':
        r +=1
print(R-r)
```

```python
# s739870203
N = int(input())
c = list(input())

w = 0
r = 0
for i in range(N):
  if c[i] == "W":
    w += 1
  else:
    r += 1

cnt = 0
for i in range(r):
  if c[i] == "W":
    cnt += 1

print(cnt)
```

### cluster 3: 8% of solutions | same approach? [ ]

`c:nested_loop c:while`

```python
# s358460919
N = int(input())
s = input()
l = 0
r = len(s) - 1
ans = 0
while True:
    while l < len(s) - 1 and s[l] == 'R':
        l += 1
    while r >= 0 and s[r] == 'W':
        r -= 1

    if l < r:
        ans += 1
        l += 1
        r -= 1
    else:
        break

print(ans)
```

```python
# s206264536
N = int(input())
C = list(input())

move_right = 0
move_left = N-1

count = 0

while move_right < move_left:
    if C[move_right] == 'R':
        move_right += 1

    else:
        while C[move_left] != 'R' and move_left >= 0:
            move_left -= 1

        if move_left <= move_right:
            # 入れ替えできるものがなかったので置き換え
            if C[move_right + 1] == 'R':
                count += 1

        # 入れ替え
        elif C[move_left] == 'R':
            count += 1

        move_right += 1
        move_left -= 1


print(count)
```

### cluster 4: 6% of solutions | same approach? [ ]

`c:while`

```python
# s056080764
import sys

read = sys.stdin.buffer.read
readline = sys.stdin.buffer.readline
readlines = sys.stdin.buffer.readlines

N = int(readline())
C = read().rstrip().decode()

l, r = 0, N - 1
cost = 0
while l < r:
    # [l,r] がまだ
    if C[l] == 'R':
        l += 1
    elif C[r] == 'W':
        r -= 1
    else:
        # R...W
        cost += 1
        l += 1
        r -= 1

print(cost)
```

```python
# s181804999
N = int(input())
L = input()

l = 0
r = N-1
count = 0

while l < r:
    if L[l] == 'W' and L[r] == 'R':
        count += 1
        l += 1
        r -= 1
        continue

    if L[l] != 'W':
        l += 1
    
    if L[r] != 'R':
        r -= 1

print(count)
```

### cluster 5: 9% of solutions | same approach? [ ]

`a:count b:max b:min c:for c:maxmin`

```python
# s053740712
# D - Alter Altar
N = int(input())
c = input()
white_l = 0
red_r = 0
for i in range(N):
    if c[i]=='R':
        red_r += 1
ans = red_r
for i in range(N):
    if c[i]=='W':
        white_l += 1
    else:
        red_r -= 1
    ans = min(ans, max(red_r,white_l))
print(ans)
```

```python
# s501391267
n = int(input())
c = input()

rtow = c.count('R')
wtor = 0

anses = []
for i in range(n + 1):
  anses.append(max(rtow, wtor))
  if i == n:
    break
  if c[i] == 'W':
    wtor += 1
  else:
    rtow -= 1

print(min(anses))
```

### cluster 6: 4% of solutions | same approach? [ ]

`c:for c:nested_loop c:while`

```python
# s873969160
#!/usr/bin/python3
# -*- coding: utf-8 -*-
n = int(input())
mozi = input()
a_list = []
for i in range(n):
    if mozi[i] == 'W':
        a_list.append(0)
    else:
        a_list.append(1)

r_count = sum(a_list)
w_count = n - r_count
start = r_count
count = 0
for i in range(r_count):
    if a_list[i] == 0:
        count += 1
        while True:
            if a_list[start] == 1:
                start += 1
                break
            else:
                start += 1
print(count)
```

```python
# s522232781
n = int(input())
C = list(input())
c = 0
pi = 0
pj = n-1
while True:
    for i in range(pi, n):
        if C[i] == 'W':
            break
    else:
        break
    for j in range(pj, 0, -1):
        if C[j] == 'R':
            break
    else:
        break
    if i < j:
        C[i] = 'R'
        C[j] = 'W'
        c += 1
    else:
        break
    pi = i
    pj = j
print(c)
```

### cluster 7: 2% of solutions | same approach? [ ]

`a:count`

```python
# s199090893
import sys

n = int(input())
s = input()
r = s.count('R')

print(r - s.count('R', 0, r))
```

```python
# s563616555
a=map(int,input())

b=input()

c=b.count("R")
d=b.count("W",0,c)
print(d)
```

### cluster 8: 2% of solutions | same approach? [ ]

`a:count b:min c:maxmin c:slice`

```python
# s523271126
n=int(input())
s=input()
w=s.count('W')
r=s.count('R')
ans=min(w,r)
ans=min(ans,r-s[:r].count('R'))
print(ans)
```

```python
# s380391579
def main():
    n = int(input())
    C = list(input())

    w = C.count("W")
    r_right = C[-w:].count("R")

    print(min(n-w,w,r_right))
main()
```

### cluster 9: 2% of solutions | same approach? [ ]

`c:dict c:for f:collections.Counter m:collections`

```python
# s562885590
from collections import Counter

N = int(input())
S = input()

C = Counter(S)
ans = 0
for i in range(C['R']):
    if S[i] == 'W':
        ans += 1
print(ans)
```

```python
# s982555705
def solve():
    from collections import Counter
    n = int(input())
    s = input()
    c = Counter(s)
    x = c["R"]
    cnt = 0
    for i in range(x):
        if s[i] == "W":
            cnt += 1
    print(cnt)

solve()
```

### cluster 10: 1% of solutions | same approach? [ ]

`a:count c:for c:slice`

```python
# s737575701
N = int(input())
C = input()
c = []
for i in C:
    c.append(i)

a = c.count("R")

count = 0
for b in c[0:a]:
    if b == "R":
        count += 1


print(a - count)
```

```python
# s368213107
N = int(input())
C = list(input())
nR = C.count('R')
nW = N - nR

mR = 0
for c in C[:nR]:
    if c=='W': mR += 1

print(mR)
```

### cluster 11: 1% of solutions | same approach? [ ]

`b:max c:for c:maxmin`

```python
# s388621444
def count_change(num):
    return max(num[0][0], num[1][1])

N = int(input())
C = input()
W = 0
R = 0
for c in C:
    if c=="W":
        W += 1
    else:
        R += 1

num = [[0,0],[W,R]]
min_change = count_change(num)
for i in range(N):
    if C[i]=="W":
        num[0][0] += 1
        num[1][0] -= 1
    else:
        num[0][1] += 1
        num[1][1] -= 1
    change = count_change(num)
    if change < min_change:
        min_change = change
        
print(min_change)
```

```python
# s444288069
n = int(input())
c = input()
lst = []
w = 0
r = 0
for i in range(n):
  if c[i] == 'R':
    r += 1
ans = max(w, r)

for k in range(n):
  if c[k] == 'W':
    w += 1
  elif c[k] == 'R':
    r -= 1
  cnt = max(w, r)
  if ans > cnt:
    ans = cnt
print(ans)
```

### cluster 12: 1% of solutions | same approach? [ ]

`b:reversed c:for c:nested_loop`

```python
# s102242694
n = int(input())
C = input()
cnt = 0

m = n
for i in range(n):
    if C[i] == 'W':
        for j in reversed(range(i,m)):
            if C[j] == 'R':
                cnt += 1
                m = j
                break
        else:
            break

print(cnt)
```

```python
# s697651438
N = int(input())
c = input()
C = []
for c_i in c:
    C.append(c_i)
count = 0
left = N-1
for i in range(N):
    if i >= left:
        print(count)
        break
    if C[i] == 'W':
        for j in reversed(range(left+1)):
            if i == 1:
                if j == i:
                    C[i] = 'R'
                    left = i
                    break
            else:
                if j == i-1:
                    left = i
                    break
            if C[j] == 'R':
                C[i] = 'R'
                C[j] = 'W'
                left = j
                count += 1
                break
```

### cluster 13: 1% of solutions | same approach? [ ]

`c:for c:slice`

```python
# s933091159
n= int(input())
stones= input()

r_count=0

for i in stones:
	if i=='R':
		r_count+=1

ans=0
for i in stones[:r_count]:
	if i=='W':
		ans+=1
print(ans)
```

```python
# s086354396
N = int(input())
c = input()

rcount = 0
for i in range(N):
    if c[i:i+1] == "R":
        rcount += 1

wcount = 0
for i in range(rcount):
    if c[i:i+1] == "W":
        wcount += 1

print(wcount)
```

### cluster 14: 1% of solutions | same approach? [ ]

`a:pop a:popleft c:for c:while f:collections.deque m:collections`

```python
# s372895082
from collections import deque

N = int(input())
c = list(input())

red = deque()
white = deque()

for i in range(len(c)):
    if c[i] == 'R':
        red.append(i)
    else:
        white.append(i)

ans = 0

while red and white:
    r = red.pop()
    w = white.popleft()
    if r < w:
        break
    else:
        ans += 1

print(ans)
```

```python
# s464738953
from collections import deque
n = int(input())
Cs = input()

#%%
widx = deque()
ridx = deque()
for i in range(n):
    if Cs[i] == 'W':
        widx.append(i)
    else:
        ridx.append(i)
#%%
cnt = 0
while True:
    if len(widx) == 0 or len(ridx) == 0:
        break
    elif widx[0] < ridx[-1]:
        widx.popleft()
        ridx.pop()
        cnt += 1
    else:
        break

print(cnt)
```

### cluster 15: 1% of solutions | same approach? [ ]

`b:max b:min c:comprehension c:for c:maxmin`

```python
# s354975399
def solve(n, c):
    num = len(list(filter(lambda _: _=="R", c)))
    if num in [0,n]:
        return 0
    w = [0] * n
    w[0] = int(c[0] == "W")
    for i in range(1, n):
        w[i] = w[i-1] + int(c[i] == "W")
    return min(max(w[i], num+w[i]-i-1) for i in range(n))

n = int(input())
c = input()
print(solve(n, c))
```

```python
# s117968587
N = int(input())
S = input()
RL, WL = [0 for _ in range(N+1)], [0 for _ in range(N+1)]

for i in range(N):
  RL[i+1] = RL[i] + (S[i] == 'R')
  WL[i+1] = WL[i] + (S[i] == 'W')
mcnt = int(1e13) + 13
for i in range(N, 0, -1):
  if S[i-1] == 'R':
    mcnt = min(mcnt, RL[N] - RL[i] + max(0, WL[i-1] - RL[N] + RL[i]))
if RL[N] == 0:
  mcnt = 0
print(mcnt)
```

### cluster 16: 1% of solutions | same approach? [ ]

`b:min c:for c:maxmin`

```python
# s339793648
import sys

input = sys.stdin.readline


n = int(input())

s = list(input())

c = 0
for e in s:
    if e == 'R':
        c += 1

res = min(c,n-c)

tmp = 0
for i in range(c):
    if s[i] != 'R':
        tmp += 1

res = min(res,tmp)

print(res)
```

```python
# s572125074
N = int(input())
c = list(input())
rr = []
ww = []
for i in range(N):
  if (c[i] == "R"):
    rr.append(i)
  if (c[i] == "W"):
    ww.append(i)

wl = len(ww)
rl = len(rr)
l = min([wl,rl])
ans = 0
for i in range(l):
  if (ww[i] < rr[-i-1]):
    ans += 1

print(ans)
```

### cluster 17: 1% of solutions | same approach? [ ]

`b:sorted b:zip c:for c:sort`

```python
# s744820377
_ = input()
s = input()
s2 = sorted(s)
ans = 0
for i, j in zip(s, s2):
    if i != j: ans += 1

print(ans // 2)
```

```python
# s229548011
n = int(input())
a = input()
b = list(a)
c = sorted(b)
d = 0
for i in range(n):
  if(c[i] != b[i]):
    d += 1
print(d//2)
```

### cluster 18: 1% of solutions | same approach? [ ]

`c:comprehension c:nested_loop c:ternary c:while`

```python
# s895653588
def main():
    N = int(input())
    c = [x == 'R' for x in input().rstrip()]
    
    left = 0
    right = N - 1
    count = 0
    while left < right:
        while left < N and c[left] != False:
            left += 1
        while right >= 0 and c[right] != True:
            right -= 1
        if left < right:
            count += 1
            left += 1
            right -= 1
    print(count)

if __name__ == "__main__":
    main()
```

```python
# s751949613
from sys import stdin


def readline_from_stdin() -> str:
    return stdin.readline().rstrip


if __name__ == '__main__':
    _ = int(input())
    # R = 0
    # W = 1
    C = [0 if c == "R" else 1 for c in input()]
    # print(C)

    L = 0
    R = len(C)-1

    count = 0
    while True:
        # print(L,R,C)
        # 次の白まで飛ぶ
        while C[L] == 0:
            if L == len(C)-1:
                print(count)
                exit()
            L += 1
        # 次の赤まで飛ぶ
        while C[R] == 1:
            if R == 0:
                print(count)
                exit()
            R -= 1
        # 真ん中まで見たなら終わり
        if R-L < 1:
            print(count)
            exit()

        # 入れ替え
        C[L] = 0
        C[R] = 1
        L += 1
        R -= 1
        count += 1
        # print("!!!")
        # 入れ替え後、終わり？
        if L == len(C)-1:
            print(count)
            exit()
        if R == 0:
            print(count)
            exit()
```

### cluster 19: 0% of solutions | same approach? [ ]

`a:__next__ b:sum c:comprehension c:for c:generator c:lambda c:slice f:clipboard.get m:clipboard`

```python
# s256355361
import sys

input_methods=['clipboard','file','key']
using_method=0
input_method=input_methods[using_method]

tin=lambda : map(int, input().split())
lin=lambda : list(tin())
mod=1000000007

#+++++

def main():
	n = int(input())
	#b , c = tin()
	s = input()
	r_num = sum([1 for c in s if c == 'R'])
	w_num = n-r_num
	ret = 0
	for c in s[:r_num]:
		if c == 'W':
			ret += 1
			
			
	print(ret)
	
	
	
#+++++
isTest=False

def pa(v):
	if isTest:
		print(v)
		
def input_clipboard():
	import clipboard
	input_text=clipboard.get()
	input_l=input_text.splitlines()
	for l in input_l:
		yield l

if __name__ == "__main__":
	if sys.platform =='ios':
		if input_method==input_methods[0]:
			ic=input_clipboard()
			input = lambda : ic.__next__()
		elif input_method==input_methods[1]:
			sys.stdin=open('inputFile.txt')
		else:
			pass
		isTest=True
	else:
		pass
		#input = sys.stdin.readline
			
	ret = main()
	if ret is not None:
		print(ret)
```

### cluster 20: 0% of solutions | same approach? [ ]

`a:appendleft a:pop a:popleft c:comprehension c:while f:collections.deque f:itertools.groupby m:collections m:itertools`

```python
# s858503668
from collections import deque
from itertools import groupby
N = int(input())
S = input()

B = [len(list(x[1])) for x in groupby(S)]

q = deque(B)
if S[0] == 'R':
    q.popleft()
if S[-1] == 'W':
    q.pop()

ans = 0
while q:
    if len(q) == 1:
        break
    l, r = q.popleft(), q.pop()
    if l == r:
        if len(q) >= 2:
            q.popleft()
            q.pop()
        ans += l
    elif l < r:
        if len(q):
            q.popleft()
            q.append(r-l)
        ans += l
    else:
        if len(q):
            q.pop()
        q.appendleft(l-r)
        ans += r

print(ans)
```

### cluster 21: 0% of solutions | same approach? [ ]

`a:count a:encode a:fileno a:getvalue a:seek a:tell a:truncate b:abs b:max b:ord c:class c:lambda c:maxmin c:nested_loop c:recursion c:ternary c:while f:io.BytesIO f:os.fstat f:os.read f:os.write m:collections m:heapq m:io m:math m:os`

```python
# s769634599
import os
import sys
from io import BytesIO, IOBase
# region fastio

BUFSIZE = 8192

class FastIO(IOBase):
    newlines = 0

    def __init__(self, file):
        self._fd = file.fileno()
        self.buffer = BytesIO()
        self.writable = "x" in file.mode or "r" not in file.mode
        self.write = self.buffer.write if self.writable else None

    def read(self):
        while True:
            b = os.read(self._fd, max(os.fstat(self._fd).st_size, BUFSIZE))
            if not b:
                break
            ptr = self.buffer.tell()
            self.buffer.seek(0, 2), self.buffer.write(b), self.buffer.seek(ptr)
        self.newlines = 0
        return self.buffer.read()

    def readline(self):
        while self.newlines == 0:
            b = os.read(self._fd, max(os.fstat(self._fd).st_size, BUFSIZE))
            self.newlines = b.count(b"\n") + (not b)
            ptr = self.buffer.tell()
            self.buffer.seek(0, 2), self.buffer.write(b), self.buffer.seek(ptr)
        self.newlines -= 1
        return self.buffer.readline()

    def flush(self):
        if self.writable:
            os.write(self._fd, self.buffer.getvalue())
            self.buffer.truncate(0), self.buffer.seek(0)


class IOWrapper(IOBase):
    def __init__(self, file):
        self.buffer = FastIO(file)
        self.flush = self.buffer.flush
        self.writable = self.buffer.writable
        self.write = lambda s: self.buffer.write(s.encode("ascii"))
        self.read = lambda: self.buffer.read().decode("ascii")
        self.readline = lambda: self.buffer.readline().decode("ascii")


sys.stdin, sys.stdout = IOWrapper(sys.stdin), IOWrapper(sys.stdout)
input = lambda: sys.stdin.readline().rstrip("\r\n")

# ------------------------------

def RL(): return map(int, sys.stdin.readline().rstrip().split())
def RLL(): return list(map(int, sys.stdin.readline().rstrip().split()))
def N(): return int(input())
def comb(n, m): return factorial(n) / (factorial(m) * factorial(n - m)) if n >= m else 0
def perm(n, m): return factorial(n) // (factorial(n - m)) if n >= m else 0
def mdis(x1, y1, x2, y2): return abs(x1 - x2) + abs(y1 - y2)
def toord(c): return ord(c)-ord('a')
def lcm(a, b): return a*b//lcm(a, b)
mod = 998244353
INF = float('inf')
from math import factorial, sqrt, ceil, floor, gcd
from collections import Counter, defaultdict, deque
from heapq import heapify, heappop, heappush


# ------------------------------


def main():
    n = N()
    s = input()

    b, e = 0, n-1
    res = 0

    while b<e:
        while b < n and s[b] == 'R': b += 1
        while e > -1 and s[e] == 'W': e -= 1
        if b>=e: break
        res+=1
        b+=1
        e-=1
    print(res)


if __name__ == "__main__":
    main()
```

### cluster 22: 0% of solutions | same approach? [ ]

`a:count a:format c:slice m:collections m:copy m:functools m:itertools m:math m:numpy`

```python
# s064754259
import sys
import numpy as np
import math  # gcdもあるよ
from collections import deque
from collections import defaultdict
from copy import deepcopy
from itertools import accumulate #リストを与えると累積和を返す
def input(): return sys.stdin.readline().rstrip()
from functools import lru_cache #メモ化

def main():
    n = int(input())
    C = list(input())
    #print(C)    
    print('{:}'.format(C[:C.count('R')].count('W')))
    #print('R :{:}'.format(C.count('R')))

    return 0

if __name__ == "__main__":
    main()
```

### cluster 23: 0% of solutions | same approach? [ ]

`a:count a:join c:for c:nested_loop c:while`

```python
# s417922319
n = int(input())
c = ','.join(input()).split(',')

ans = 0

ri = -1

if c.count('W') == 0:
    print(0)
    exit()

if c.count('R') == 0:
    print(0)
    exit()

for i in range(n):
    if c[i] == 'W':
        while c[ri] != 'R':
            ri -= 1
        
        if n < i-ri:
            break
        
        c[i], c[ri] = 'R', 'W'
        ans += 1
    
print(ans)
```

### cluster 24: 0% of solutions | same approach? [ ]

`a:count a:popleft c:comprehension c:for c:nested_loop c:slice c:while f:collections.deque m:bisect m:collections m:functools m:heapq m:itertools m:math`

```python
# s885221930
from collections import Counter
from collections import defaultdict
from collections import deque
from functools import reduce
import math
import itertools
import heapq
#import numpy as np
import bisect
import sys
#import sympy
sys.setrecursionlimit(10**6)


def bfs(s, n, node):
    # 頂点が探索済みかどうかのチェック配列
    check = [False for _ in range(n)]
    check[s] = True
    # 次見る頂点を格納するキュー
    queue = deque([s])
    visited_num = 1

    # 問題固有の配列
    #color_check=[[True for _ in range(l)] for _ in range(n)]
    color = [-1 for _ in range(n)]
    color[s] = 0

    while visited_num < n:
        # グラフが全連結ではない場合
        if len(queue) == 0:
            # 空配列を返す
            # 現状までの計算済み配列を返してもいいと思う
            return color

        now_vertex = queue.popleft()
        # インデックスがない場合は
        for next_vertex in node[now_vertex]:

            if check[next_vertex] == True:
                continue

            queue.append(next_vertex)
            check[next_vertex] = True

            # 問題固有の計算
            color[next_vertex] = color[now_vertex]+1
            visited_num += 1

    return color


mod = 10**9+7
# n=int(input())
# n,m=list(map(int,input().split()))
# a=list(map(int,input().split()))
def ceil(x, y): return (x+y-1)//y
def input_list(): return list(map(int, input().split()))


n = int(input())
s = input()
w = s.count("W")
#print(s[w*-1:])
print(w-s[w*-1:].count("W"))
```

### cluster 25: 0% of solutions | same approach? [ ]

`a:count a:reverse c:for`

```python
# s076036241
N = int(input())
c = list(input())
c.reverse()
cnt = c.count('W')
ans3 = 0
for i in range(N):
    if c[i] == 'R' and cnt > 0:
        ans3 += 1
        cnt -= 1
    if c[i] == 'W':
        cnt -= 1
    #print(ans3,cnt)
print(ans3)
```

### cluster 26: 0% of solutions | same approach? [ ]

`a:count b:abs b:enumerate b:min c:comprehension c:for c:maxmin c:ternary f:itertools.accumulate m:itertools`

```python
# s109960602
import itertools

N = int(input())
C = [1 if x == 'W' else 0 for x in input()]

rcount = C.count(0)
ans = rcount
W_acc = itertools.accumulate(C)
R_count = C.count(0)
for i, c in enumerate(W_acc, 1):
    ans = min(ans, abs(rcount - i) + c)
print(ans)
```

### cluster 27: 0% of solutions | same approach? [ ]

`a:count b:abs b:enumerate b:min c:for c:maxmin`

```python
# s777817779
def solve():
    N = int(input())
    C = input().strip()
    R = C.count('R')
    if R == 0 or R == N:
        print(0)
        return
    leftR = 0
    pos = 0
    ans = N - R
    for i, c in enumerate(C):
        if c == 'R':
            leftR += 1
        leftW = i + 1 - leftR
        rightR = R - leftR
        #print(leftW, rightR)
        changes = abs(rightR - leftW)
        swaps = min(rightR, leftW)
        ans = min(ans, swaps + changes)
    print(ans)

solve()
```

### cluster 28: 0% of solutions | same approach? [ ]

`a:count b:abs b:min c:for c:maxmin c:recursion m:bisect m:collections m:functools m:itertools m:math m:string`

```python
# s275102937
#!/usr/bin/env python3
from collections import defaultdict, Counter
from itertools import product, groupby, count, permutations, combinations
from math import pi, sqrt
from collections import deque
from bisect import bisect, bisect_left, bisect_right
from string import ascii_lowercase
from functools import lru_cache
import sys
sys.setrecursionlimit(10000)
INF = float("inf")
YES, Yes, yes, NO, No, no = "YES", "Yes", "yes", "NO", "No", "no"
dy4, dx4 = [0, 1, 0, -1], [1, 0, -1, 0]
dy8, dx8 = [0, -1, 0, 1, 1, -1, -1, 1], [1, 0, -1, 0, 1, 1, -1, -1]


def inside(y, x, H, W):
    return 0 <= y < H and 0 <= x < W


def ceil(a, b):
    return (a + b - 1) // b


def sum_of_arithmetic_progression(s, d, n):
    return n * (2 * s + (n - 1) * d) // 2


def gcd(a, b):
    if b == 0:
        return a
    return gcd(b, a % b)


def lcm(a, b):
    g = gcd(a, b)
    return a / g * b


def solve():
    N = int(input())
    C = input()

    num_r = C.count("R")
    num_w = C.count("W")
    ans = min(num_r, num_w)

    left_r = 0
    left_w = 0
    for i in range(N):
        left_r += C[i] == 'R'
        left_w += C[i] == 'W'

        right_r = num_r - left_r
        right_w = num_w - left_w
        ans = min(ans, min(left_w, right_r) + abs(left_w - right_r))

    print(ans)


def main():
    solve()


if __name__ == '__main__':
    main()
```

### cluster 29: 0% of solutions | same approach? [ ]

`a:count b:enumerate b:min b:set c:comprehension c:maxmin c:set`

```python
# s362628140
n = int(input())
c = list(input())

# 色の変更で対応する場合のステップ数
numW = c.count('W')
numR = c.count('R')

# スワップするときのステップ数
rindex = [i for i, x in enumerate(c) if x == 'R']
rindextobe = range(0, len(rindex))
swap = len(set(rindex) - set(rindextobe))

print(min(numW, numR, swap))
```

### cluster 30: 0% of solutions | same approach? [ ]

`a:count b:max b:min c:maxmin c:slice m:math`

```python
# s253470203
import math
N=int(input())
S=list(input())
ans=0
Rc=S.count('R')
Wc=N-Rc
Wco=S[:Rc].count('W')
Rco=Rc-Wco
Wcu=Wc-Wco
Rcu=Rc-Rco

#print(Rco)
#print(Wco)
#print(Rcu)
#print(Wcu)


print(min(Rc,Wc,max(Wco,Rcu)))
```

### cluster 31: 0% of solutions | same approach? [ ]

`a:count b:min b:set c:for c:maxmin c:set m:bisect m:collections m:copy m:decimal m:heapq m:itertools m:math m:operator m:random m:string`

```python
# s309073275
# ANSHUL GAUTAM
# IIIT-D

from math import *
from copy import *                      # ll = deepcopy(l)
from heapq import *                     # heappush(hp,x)
from string import *                    # alpha = ascii_lowercase
from random import *                    # l.sort(key=lambda l1:l1[0]-l1[1]) => ex: sort on the basis difference
from bisect import *                    # bisect_left(arr,x,start,end)  => start and end parameters are temporary
from sys import stdin                   # bisect_left return leftmost position where x should be inserted to keep sorted
from sys import maxsize                 # minn = -maxsize
from operator import *                  # d = sorted(d.items(), key=itemgetter(1))
from itertools import *                 # pre = [0] + list(accumulate(l))
from decimal import Decimal             # a = Decimal(a)    # use this for math questions
from collections import Counter         # d = dict(Counter(l))
from collections import defaultdict     # d = defaultdict(list)

'''
8
WRWWRWRR
'''

def solve(l):
	l = list(l)
	n = len(l)
	if(len(set(l)) == 1):
		return 0
	m1 = l.count('R')
	m2,m3,m4,m5 = 0,0,l.count('W'),l.count('R')
	f = 0
	for i in range(n):
		if(f and l[i] == 'R'):
			m2 += 1
		elif(l[i] == 'W'):
			f = 1
	reds = l.count('R')
	rs = 0
	for i in range(reds):
		if(l[i] == 'R'):
			rs += 1
	m3 = reds - rs
	# print(m1,m2,m3,m4,m5)
	return min(m1,m2,m3,m4,m5)
	

N = int(stdin.readline())
l = input()
ans = solve(l)
print(ans)
```

### cluster 32: 0% of solutions | same approach? [ ]

`a:count b:min c:for c:maxmin c:nested_loop c:slice c:slice_step m:re`

```python
# s241525173
import sys, re
def i_input(): return int(input())
def s_input(): return input()
sys.setrecursionlimit(10 ** 6)

def main():
    n = i_input()
    s = list(s_input())

    r_count = s.count('R')
    w_count = n - r_count

    if r_count == n or w_count == n:
        print(0)
        exit()

    r_s = s[::-1]

    count = 0

    index = 0
    for i in range(len(s)):
        if r_s[i] == 'W':
            continue
        for j in range(index, n - i - 1):
            if s[j] == 'R':
                index = j + 1
                continue
            index = j + 1
            count += 1
            break

    print(min(count, min(r_count, w_count)))

if __name__ == '__main__':
    main()
```

### cluster 33: 0% of solutions | same approach? [ ]

`a:count c:comprehension c:for`

```python
# s040680210
N = int(input())
S = input()
s_list = [s for s in S]
cnt = 0
r_cnt = s_list.count("R")
for i in range(r_cnt):
    if s_list[i] == "W":
        cnt += 1
print(cnt)
```

### cluster 34: 0% of solutions | same approach? [ ]

`a:count c:comprehension c:lambda c:slice m:bisect m:collections m:copy m:heapq m:itertools m:math`

```python
# s466003728
import sys
from collections import deque
import bisect
import copy
import heapq
import itertools
import math
input = sys.stdin.readline
sys.setrecursionlimit(1000000)
mod = 10 ** 9 + 7

def read_values(): return map(int, input().split())
def read_index(): return map(lambda x: int(x) - 1, input().split())
def read_list(): return list(read_values())
def read_lists(N): return [read_list() for n in range(N)]


def main():
    N = int(input())
    S = input().strip()

    W = S.count("W")
    R = S[N - W:].count("R") 
    print(R)


if __name__ == "__main__":
    main()
```

### cluster 35: 1% of solutions | same approach? [ ]

`a:count c:dict c:slice f:collections.Counter m:collections`

```python
# s649186225
from collections import Counter
n = int(input())
c = list(input())
c_dict = Counter(c)
if len(c_dict) == 1:
    print(0)
else:
    print(c[:n - c_dict['W']].count('W'))
```

```python
# s185139219
N = int(input())
C = input()

from collections import Counter

if "R" not in C:
    print(0)
    exit()
count = 0

c = Counter(C)
k = c["R"]
D = C[:k]
d = Counter(D)
print(d["W"])
```

### cluster 36: 0% of solutions | same approach? [ ]

`a:count c:for m:collections m:fractions m:functools m:itertools m:math m:operator`

```python
# s326371677
import math
import collections
import fractions
import itertools
import functools
import operator

def solve():
    n = int(input())
    c = input()
    sushi = c.count("R")
    cnt = 0
    for i in range(sushi):
        if c[i] == "R":
            cnt += 1
    print(sushi - cnt)
    return 0

if __name__ == "__main__":
    solve()
```

### cluster 37: 0% of solutions | same approach? [ ]

`a:count c:lambda c:slice`

```python
# s289528999
import sys

readline = sys.stdin.readline
readall = sys.stdin.read
ns = lambda: readline().rstrip()
ni = lambda: int(readline().rstrip())
nm = lambda: map(int, readline().split())
nl = lambda: list(map(int, readline().split()))
prn = lambda x: print(*x, sep='\n')

def solve():
    n = ni()
    c = ns()
    r = c.count('R')
    print(r - c[:r].count('R'))
    return

solve()
```

### cluster 38: 0% of solutions | same approach? [ ]

`a:count c:nested_loop c:while`

```python
# s036020174
if __name__ == '__main__':
	N = int(input())
	S = input()
	L = 0
	R = N-1
	count = 0
	if S.count('W') == 0 or S.count('R') == 0:
		R = -1
	while(L < R):
		while(S[L] == 'R'):
			L += 1
		while(S[R] == 'W'):
			R -= 1
		if L > R:
			break
		L += 1
		R -= 1
		count += 1

	print(count)
```

### cluster 39: 0% of solutions | same approach? [ ]

`a:count c:slice m:bisect m:collections m:copy m:functools m:heapq m:itertools m:math m:numba m:numpy m:string`

```python
# s744540859
import bisect,collections,copy,heapq,itertools,math,string
from collections import defaultdict as D
from functools import reduce
import numpy as np
from numba import njit
import sys
sys.setrecursionlimit(10**7)

def _S(): return sys.stdin.readline().rstrip()
def I(): return int(_S())
def LS(): return list(_S().split())
def LI(): return list(map(int,LS()))

N = I()
c = _S()

R = c.count('R')
ans = 0

# Rを左詰めすれば良い。左から探索してWであれば入れ替える
# for i in range(R):
#     if c[i]=='W':
#         ans += 1
ans = c[:R].count('W')
print(ans)
```

### cluster 40: 0% of solutions | same approach? [ ]

`a:count c:slice m:math`

```python
# s291102889
import sys
import math
sys.setrecursionlimit(500000)
INF = float('inf')

def main():
    n = int(input())
    c = input()
    red_stones = c.count('R')
    return c[red_stones:].count('R')

if __name__ == '__main__':
    print(main())
```

### cluster 41: 0% of solutions | same approach? [ ]

`a:find a:rfind c:while`

```python
# s567855043
# D

n = int(input())
c_l = input()

ans = 0
l = 0
r = n
while True:
    _l = c_l.find("W", l, n-1)
    _r = c_l.rfind("R", 0, r)
    if _l >= _r or _l == -1 or _r == -1:
        break
    ans += 1
    l = _l + 1
    r = _r

print(ans)
```

### cluster 42: 1% of solutions | same approach? [ ]

`a:find c:for c:slice c:slice_step`

```python
# s576913893
# import sys
# readline = sys.stdin.readline
# generator = (readline().strip() for _ in range(N))

# N, M = map(int, input().split())
# As = list(map(int, input().split()))
# queries = (input() for _ in range(N))


def solve():
    N = int(input())
    stones = input()

    count = 0
    visited = 0
    r = stones[::-1]
    for i in range(N):
        if stones[i] == "W":
            j = r.find('R', visited, N-i)
            if j > -1:
                visited = j + 1
                count += 1

    return count


def main():
    print(solve())


if __name__ == "__main__":
    main()
```

```python
# s621145285
n = int(input())
s = input()


white = []
for i in range(n):
    if s[i] == "W":
        white.append(i)

white = white[::-1]
if len(white) == 0:
    print(0)
    exit()
ans = 0
for i in range(n)[::-1]:
    if s[i] == "R":
        if not white:
            continue
        if i > white[-1]:
            ans += 1
            del white[-1]
print(ans)
```

### cluster 43: 0% of solutions | same approach? [ ]

`a:find c:nested_loop c:while`

```python
# s115151941
n = int(input())
s = input()
res = 0
tem = s.find('WR')
if tem == -1:
    print(res)
else:
    i, j = 0, len(s)-1
    while i<j:
        while i < j and s[i] != 'W': i+=1
        while i < j and s[j] != 'R':j -= 1
        if s[i] == 'W' and s[j] == 'R':
            res += 1
            i += 1
            j -= 1
    print(res)
```

### cluster 44: 0% of solutions | same approach? [ ]

`a:format c:lambda c:nested_loop c:ternary c:while f:sys.stderr.write m:collections m:itertools m:math m:os`

```python
# s526095959
def main():
    from sys import setrecursionlimit, stdin, stderr
    from os import environ
    from collections import defaultdict, deque, Counter
    from math import ceil, floor
    from itertools import accumulate, combinations, combinations_with_replacement
    setrecursionlimit(10**6)
    dbg = (lambda *something: stderr.write("\033[92m{}\033[0m".format(str(something)+'\n'))) if 'TERM_PROGRAM' in environ else lambda *x: 0
    input = lambda: stdin.readline().rstrip()
    LMIIS = lambda: list(map(int,input().split()))
    II = lambda: int(input())
    P = 10**9+7
    INF = 10**18+10

    N = II()
    C = list(input())
    l = 0
    r = N-1
    ans = 0
    while l < r:
        while C[l] != 'W' and l < N-1:
            l += 1
        while C[r] != 'R' and 0 < r:
            r -= 1
        if l < r:
            ans += 1
            l += 1
            r -= 1
        else:
            break
    print(ans)

    
main()
```

### cluster 45: 0% of solutions | same approach? [ ]

`a:get b:dict c:dict c:for c:slice m:queue`

```python
# s317588926
from queue import deque
def main():
    R, W = "R", "W"
    N = int(input())
    C = input()

    counter = dict()
    for c in C:
        counter[c] = counter.get(c, 0) + 1
    r = counter.get(R, 0)

    _counter = dict()
    for c in C[r:]:
        _counter[c] = _counter.get(c, 0) + 1
    _r = _counter.get(R, 0)

    ans = _r
    print(ans)
if __name__ == '__main__':
    main()
```

### cluster 46: 0% of solutions | same approach? [ ]

`a:insert a:pop c:for`

```python
# s117624623
n = int(input())
c = list(input())

r = []
for i in range(n):
    if c[i] == 'R':
        r.append(i)

count = 0
for i in range(len(r)):
    if r[i] != i:
        r.insert(i, i)
        r.pop()
        count += 1

print(count)
```

### cluster 47: 0% of solutions | same approach? [ ]

`a:join b:max c:comprehension c:for c:maxmin c:slice c:while f:bisect.bisect_left m:bisect m:collections`

```python
# s289197551
import sys,collections as cl,bisect as bs
sys.setrecursionlimit(100000)
input = sys.stdin.readline
mod = 10**9+7
Max = sys.maxsize
def l(): #intのlist
    return list(map(int,input().split()))
def m(): #複数文字
    return map(int,input().split())
def onem(): #Nとかの取得
    return int(input())
def s(x): #圧縮
    a = []
    if len(x) == 0:
        return []
    aa = x[0]
    su = 1
    for i in range(len(x)-1):
        if aa != x[i+1]:
            a.append([aa,su])
            aa = x[i+1]
            su = 1
        else:
            su += 1
    a.append([aa,su])
    return a
def jo(x): #listをスペースごとに分ける
    return " ".join(map(str,x))
def max2(x): #他のときもどうように作成可能
    return max(map(max,x))
def In(x,a): #aがリスト(sorted)
    k = bs.bisect_left(a,x)
    if k != len(a) and a[k] ==  x:
        return True
    else:
        return False

def pow_k(x, n):
    ans = 1
    while n:
        if n % 2:
            ans *= x
        x *= x
        n >>= 1
    return ans

"""
def nibu(x,n,r):
    ll = 0
    rr = r
    while True:
        mid = (ll+rr)//2

    if rr == mid:
        return ll
    if (ここに評価入れる):
        rr = mid
    else:
        ll = mid+1
"""

n = onem()

S = input()[:-1]
po = [0 for i in range(n)]

for i in range(n-1,-1,-1):
    if i == n-1:
        if S[i] == "R":
            po[i] += 1
    else:
        if S[i] == "R":
            po[i] += po[i+1]+1
        else:
            po[i] += po[i+1]
co = 0

for i in range(n):
    if po[i] - co > 0 and S[i] != "R":
        co += 1
print(co)
```

### cluster 48: 0% of solutions | same approach? [ ]

`a:join b:sorted c:for c:sort c:ternary`

```python
# s551329821
n = int(input())
c = input()
s2 = "".join(sorted(list(c)))
ans = 0
for i in range(n):
    ans += 1 if c[i] != s2[i] else 0
print(ans // 2)
```

### cluster 49: 0% of solutions | same approach? [ ]

`a:keys c:dict c:slice f:collections.Counter m:collections`

```python
# s770650582
import collections

n = int(input())
s = input()

count = collections.Counter(s)
ans = 0

if "R" in count.keys():
    if count["R"] != n:
        r_count = collections.Counter(s[:count["R"]])
        if r_count["R"] == 0:
            ans = count["R"]
        else:
            ans = r_count["W"]

print(ans)
```

### cluster 50: 0% of solutions | same approach? [ ]

`a:pop a:popleft c:nested_loop c:while f:queue.deque m:queue`

```python
# s171929873
import queue

N=int(input())
A=queue.deque(list(input()))

ans=0
while A:
    if A.popleft()=='W':
        if not A:
            break
        else:
            while A:
                if A.pop()=='R':
                    ans+=1
                    break
            
print(ans)
```

### cluster 51: 0% of solutions | same approach? [ ]

`a:pop a:reverse c:for c:while`

```python
# s421907054
N = int(input())
S = input()

whites = []
reds = []
for i in range(N):
    if S[i] == 'W':
        whites.append(i)
    else:
        reds.append(i)

whites.reverse()

ans = 0
while reds and whites and whites[-1] < reds[-1]:
    whites.pop()
    reds.pop()
    ans += 1

print(ans)
```

### cluster 52: 1% of solutions | same approach? [ ]

`a:pop b:enumerate c:for f:collections.deque m:collections`

```python
# s404322128
from collections import deque
N = int(input())
C = input()
r = deque()
lr = 0
for i in range(N):
  if C[i] == 'R':
    lr += 1
    r.append(i)
ans = 0
for i in range(N):
  if lr == 0:
    break
  if C[i] == 'W':
    if i < r[-1]:
      ans += 1
      r.pop()
      lr -= 1
    else:
      break
print(ans)
```

```python
# s824922999
import sys
def input(): return sys.stdin.readline().strip()
def mapint(): return map(int, input().split())
sys.setrecursionlimit(10**9)

N = int(input())
Cs = list(input())
from collections import deque
Q = deque()
for i, c in enumerate(Cs):
    if c=='R':
        Q.append(i)

ans = 0
for i in range(N):
    c = Cs[i]
    if c=='W':
        if not Q:
            break
        r = Q.pop()
        if r>i:
            ans += 1
        else:
            break
print(ans)
```

### cluster 53: 0% of solutions | same approach? [ ]

`a:popleft c:for f:collections.deque m:collections`

```python
# s870940937
import collections
n = int(input())
c = input()
c_ls = []
Ws = collections.deque()
for i in range(n):
    c_ls.append(c[i])
    if c[i] == "W":
        Ws.append(i)
ans = 0
for i in range(n-1,-1,-1):
    if c_ls[i] == "R" and len(Ws):
        w = Ws[0]
        if i > w:
            c_ls[i] = "W"
            c_ls[w] = "R"
            ans += 1
            Ws.popleft()
    elif c_ls[i] == "W" and len(Ws) == 0:
        ans += 1
#print(c_ls)
print(ans)
```

### cluster 54: 0% of solutions | same approach? [ ]

`a:reverse b:min c:for c:maxmin c:ternary m:math`

```python
# s951795985
from math import floor, ceil
N = int(input())
WHITE = 0
RED = 1
str = list(map(str, list(input())))
r = []
w = []

for i in range(N):
  w.append(i) if str[i] == "W" else r.append(i)
  str[i] = WHITE if str[i] == "W" else RED
r.reverse()
max_count = min(len(r), len(w))
count = 0
for i in range(max_count):
  if r[i] - w[i] > 0:
    count += 1

print(count)
```

### cluster 55: 0% of solutions | same approach? [ ]

`a:reverse c:for c:nested_loop c:while m:datetime m:math m:re m:string`

```python
# s623883987
import datetime
import string
import re
import math

N=int(input())
input = input()
str = []
for i in range(N):
    str.append(input[i])
str.reverse()

count = 0
begin = 0
end = len(str) - 1
while True:
    if begin < len(str):
        while str[begin] == 'W':
            begin += 1
            if begin == len(str):
                break

    if end >= 0:
        while str[end] == 'R':
            end -= 1
            if end == -1:
                break

    if begin < end:
        str[begin] = 'R'
        str[end] = 'W'
        begin += 1
        end -= 1
        count += 1
    elif begin >= len(str) and end > -1:
        if end != len(str) - 1:
            if str[end + 1] == 'R':
                str[end] = 'W'
                end -= 1
                count += 1
            else:
                end -= 1
        else:
            end -= 1
    elif begin < len(str) and end <= -1:
        if begin != 0:
            if str[begin - 1] == 'W':
                str[begin] = 'R'
                begin += 1
                count += 1
            else:
                begin += 1
        else:
            begin += 1
    else:
        print(count)
        break
```

### cluster 56: 0% of solutions | same approach? [ ]

`a:sort b:zip c:for c:sort`

```python
# s587895058
n = int(input())
li = list(input())

white_position = []
red_potition = []
for i in range(n):
    if li[i] == 'W':
        white_position.append(i)
    else:
        red_potition.append(i)
        
red_potition.sort(reverse=True)

cnt = 0
for s,t in zip(white_position, red_potition):
    if s < t:
        li[s] = 'R'
        li[t] = 'W'
        cnt += 1
        
check = False
for i in range(n):
    if li[i] == 'W':
        check = True
    if check == True and li[i] == 'R':
        cnt += 1

print(cnt)
```

### cluster 57: 0% of solutions | same approach? [ ]

`a:tolist b:min c:maxmin c:while f:numpy.array f:numpy.count_nonzero f:numpy.where m:numpy`

```python
# s737561003
import numpy as np

n = int(input())
c = np.array(list(input()))

count = 0

n_white = np.count_nonzero(c=='W')
n_red = np.count_nonzero(c=='R')

if n_red:
    if n_white:
        p_white = np.where(c == 'W')[0].tolist()
        p_red = np.where(c == 'R')[0].tolist()
        num = min(len(p_white), len(p_red))
        i = 0
        while (i < num):
            if p_white[i] < p_red[-1-i]:
                count += 1
            i += 1

print(count)
```

### cluster 58: 0% of solutions | same approach? [ ]

`b:abs b:min c:for c:maxmin m:numpy`

```python
# s093884082
import sys
import numpy as np  # noqa

read = sys.stdin.buffer.read
readline = sys.stdin.buffer.readline
readlines = sys.stdin.buffer.readlines


K = int(readline())
C = readline().rstrip().decode()

a = 0  # a: 赤から白に変える操作
b = 0  # b: 白から赤に変える操作
for i in range(len(C)):
    if C[i] == 'R':
        a += 1
mn = a
for i in range(len(C)):
    if C[i] == 'R':
        a -= 1
    else:
        b += 1
    mn = min(mn, min(a, b) + abs(a-b))
print(mn)
```

### cluster 59: 0% of solutions | same approach? [ ]

`b:abs c:for c:while f:heapq.heapify f:heapq.heappop f:heapq.heappushpop m:heapq`

```python
# s927785986
import heapq


def main():
    _ = int(input())
    A = list(input())
    R_inds = []
    W_inds = []
    for i in range(len(A)):
        if A[i] == "R":
            R_inds.append(i*(-1))
        else:
            W_inds.append(i)

    if len(R_inds) == 0 or len(W_inds) == 0:
        print(0)
        return

    heapq.heapify(R_inds)
    heapq.heapify(W_inds)
    cnt = 0
    r_i = abs(heapq.heappop(R_inds))
    w_i = heapq.heappop(W_inds)
    while r_i > w_i:
        cnt += 1
        r_i = abs(heapq.heappushpop(R_inds, w_i*(-1)))
        w_i = heapq.heappushpop(W_inds, r_i)

    print(cnt)


if __name__ == '__main__':
    main()
```

### cluster 60: 0% of solutions | same approach? [ ]

`b:bin b:chr b:ord b:sorted b:sum c:bitwise c:comprehension c:dict c:for c:lambda c:slice c:sort c:ternary f:collections.Counter m:bisect m:collections m:copy m:decimal m:functools m:heapq m:itertools m:math m:operator`

```python
# s651152481
import sys
sys.setrecursionlimit(10**7) #再帰関数の上限,10**5以上の場合python
import math
from copy import copy, deepcopy
from copy import deepcopy as dcp
from operator import itemgetter
from bisect import bisect_left, bisect, bisect_right#2分探索
#bisect_left(l,x), bisect(l,x)#aはソート済みである必要あり。aの中からx未満の要素数を返す。rightだと以下
from collections import deque, defaultdict
#deque(l), pop(), append(x), popleft(), appendleft(x)
#q.rotate(n)で → にn回ローテート
from collections import Counter#文字列を個数カウント辞書に、
#S=Counter(l),S.most_common(x),S.keys(),S.values(),S.items()
from itertools import accumulate,combinations,permutations,product#累積和
#list(accumulate(l))
from heapq import heapify,heappop,heappush
#heapify(q),heappush(q,a),heappop(q) #q=heapify(q)としないこと、返り値はNone
from functools import reduce,lru_cache#pypyでもうごく
#@lru_cache(maxsize = None)#maxsizeは保存するデータ数の最大値、2**nが最も高効率
from decimal import Decimal

def input(): 
    x=sys.stdin.readline()
    return x[:-1] if x[-1]=="\n" else x
def printe(*x):print("## ",*x,file=sys.stderr)
def printl(li): _=print(*li, sep="\n") if li else None
def argsort(s, return_sorted=False): 
    inds=sorted(range(len(s)), key=lambda k: s[k])
    if return_sorted: return inds, [s[i] for i in inds]
    return inds
def alp2num(c,cap=False): return ord(c)-97 if not cap else ord(c)-65
def num2alp(i,cap=False): return chr(i+97) if not cap else chr(i+65)
def matmat(A,B):
    K,N,M=len(B),len(A),len(B[0])
    return [[sum([(A[i][k]*B[k][j]) for k in range(K)]) for j in range(M)] for i in range(N)]
def matvec(M,v):
    N,size=len(v),len(M)
    return [sum([M[i][j]*v[j] for j in range(N)]) for i in range(size)]
def T(M):
    n,m=len(M),len(M[0])
    return [[M[j][i] for j in range(n)] for i in range(m)]
def binr(x): return bin(x)[2:]
def bitcount(x): #xは64bit整数
    x= x - ((x >> 1) & 0x5555555555555555)
    x= (x & 0x3333333333333333) + ((x >> 2) & 0x3333333333333333)
    x= (x + (x >> 4)) & 0x0f0f0f0f0f0f0f0f 
    x+= (x >> 8); x+= (x >> 16); x+= (x >> 32) 
    return x & 0x7f

def main():
    mod = 1000000007
    #w.sort(key=itemgetter(1),reverse=True)  #二個目の要素で降順並び替え

    N = int(input())
    #N, K = map(int, input().split())
    #A = tuple(map(int, input().split())) #1行ベクトル
    #L = tuple(int(input()) for i in range(N)) #改行ベクトル
    #S = tuple(tuple(map(int, input().split())) for i in range(N)) #改行行列
    s=input()
    c=Counter(s)
    cr=c['R']
    cw=N-cr
    if cr==N:
        print(0)
        return
    cnt=0
    for i in range(cr):
        if s[i]=="W":
            cnt+=1
    print(cnt)




if __name__ == "__main__":
    main()
```

### cluster 61: 0% of solutions | same approach? [ ]

`b:bytearray b:ord c:nested_loop c:while`

```python
# s501578778
n = int(input().strip())
a = bytearray(input().strip(), encoding='ascii')
h, t = 0, len(a) - 1

ans = 0
while h < t:
    while a[h] == ord('R') and h < t:
        h += 1
    while a[t] == ord('W') and h < t:
        t -= 1
    if h >= t:
        break
    if a[h] == ord('W') and a[t] == ord('R'):
        a[h] = ord('R')
        a[h] = ord('W')
        h += 1
        t -= 1
        ans += 1
    elif a[h] == ord('W') and a[t] == ord('W'):
        a[h] = ord('R')
        h += 1
        ans += 1
    elif a[h] == ord('R') and a[t] == ord('R'):
        t -= 1
        ans += 1
    else:
        assert False

print(ans)
```

### cluster 62: 0% of solutions | same approach? [ ]

`b:enumerate b:set c:bitwise c:comprehension c:set`

```python
# s975068025
n=int(input())
c=list(input())
w=[i for i, x in enumerate(c) if x == 'W']
r=[i for i, x in enumerate(c) if x == 'R']
wc=len(w)
rc=len(r)
wt=list(range(rc,wc+rc))
tand = set(w) & set(wt)
print(wc-len(tand))
```

### cluster 63: 1% of solutions | same approach? [ ]

`b:enumerate b:sorted c:comprehension c:for c:sort`

```python
# s034253515
n=int(input())
s=input()
arr=[i for i in s]

ar=sorted(arr)


ans=0
for i in range(len(arr)):
    if arr[i]!=ar[i]:
        ans+=1
if ans%2==0:
    print(ans//2)
else:
    print((ans//2)+1)
```

```python
# s476142809
n = int(input())
c = [i for i in input()]
cnt = 0
for num, i in enumerate(sorted(c)):
    if c[num] != i:
        cnt += 1
print(cnt // 2)
```

### cluster 64: 0% of solutions | same approach? [ ]

`b:enumerate c:comprehension`

```python
# s688877418
N = int(input())
O = input()
ridx = [i for i, s in enumerate(O) if s == 'R']
n = len([i for i in ridx if i >= len(ridx)])
print(n)
```

### cluster 65: 0% of solutions | same approach? [ ]

`b:enumerate c:dict c:for`

```python
# s029509914
import sys
sys.setrecursionlimit(10**6)

n = int(input())
C = input()

C = list(C)

d = {0:0}
tot = 0

for i,c in enumerate(C):
    if c == 'R':
        tot += 1
    d[i+1] = tot

ans = tot-d[tot]
print(ans)
```

### cluster 66: 0% of solutions | same approach? [ ]

`b:enumerate c:for c:while`

```python
# s351959830
widx = []
ridx = []
n = int(input())
s = input()
for i, char in enumerate(s):
  if char == "W":
    widx.append(i)
  else:
    ridx.append(i)
count = 0
i = 0
j = len(ridx) - 1
while i < len(widx) and j >= 0 and widx[i] < ridx[j]:
  i += 1
  j -= 1
  count += 1
print(count)
```

### cluster 67: 1% of solutions | same approach? [ ]

`b:enumerate c:for c:while f:heapq.heapify f:heapq.heappop f:heapq.heappush m:heapq`

```python
# s460083509
from heapq import heapify, heappush, heappop

def main(C):
    R = []
    W = []
    for i, c in enumerate(C):
        if c == 'R':
            R.append(-i)
        else:
            W.append(i)
    if len(R)==0 or len(W)==0:
        return 0
    heapify(R)  #マイナスで保持する
    heapify(W)
    cnt = 0
    while True:
        #print(R, W)
        r_last = -heappop(R)
        w_first = heappop(W)
        if r_last < w_first:
            break
        heappush(R, -w_first)
        heappush(W, r_last)
        cnt += 1
    return cnt
    

if __name__ == "__main__":
    N = int(input())
    C = input()
    ans = main(C)
    print(ans)
```

```python
# s207450080
import heapq

N = int(input())
C = input()

W, R = [], []
heapq.heapify(W)
heapq.heapify(R)

ans = 0
for i in range(N):
    if C[i] == "W": heapq.heappush(W,i+1)
    if C[i] == "R": heapq.heappush(R,-(i+1))

if len(W) == 0 or len(R) == 0:
    print(0)
    exit()

ans = 0
while W[0] < -R[0]:
    w, r = heapq.heappop(W), -heapq.heappop(R)
    heapq.heappush(W,r)
    heapq.heappush(R,-w)
    ans += 1

print(ans)
```

### cluster 68: 0% of solutions | same approach? [ ]

`b:enumerate c:for m:bisect m:collections m:functools`

```python
# s739471613
import sys
import bisect
from functools import lru_cache
from collections import defaultdict
inf = float('inf')
readline = sys.stdin.buffer.readline
readlines = sys.stdin.buffer.readlines
sys.setrecursionlimit(10**6)
def input(): return sys.stdin.readline().rstrip()
def read():
  return int(readline())
def reads():
  return map(int, readline().split())
N=read()
C=input()
red=0
redls=[]
for i,ele in enumerate(C):
    if ele=="R":
        red+=1
        redls.append(i)
redth=0
for i in range(red):
    if C[i]=="R":
        redth+=1   
diff=red-redth
print(diff)
```

### cluster 69: 0% of solutions | same approach? [ ]

`b:filter c:for c:lambda`

```python
# s098332772
#!/usr/bin/env python3


# Generated by 1.1.7.1 https://github.com/kyuridenamida/atcoder-tools  (tips: You use the default template now. You can remove this line by using your custom template)
def main():
    N = int(input())
    C = list(input())
    Rc = len(list(filter(lambda x:x=="R",C)))
    Wc = len(C) - Rc
    c = 0
    for i in range(Rc):
        if C[i] == "W":
            c+=1
    # print(Rc)
    # print(Wc)
    print(c)
    pass

if __name__ == '__main__':
    main()
```

### cluster 70: 0% of solutions | same approach? [ ]

`b:max b:sorted c:for c:maxmin c:sort m:collections`

```python
# s420520279
from collections import Counter

n = int(input())
c = list(input())
c_s = sorted(c)
count = 0
W = 0
R = 0

for i in range(n):
    if c_s[i] == 'R' and c[i] == 'W':
        W += 1
    if c_s[i] == 'W' and c[i] == 'R':
        R += 1
print(max(R,W))
```

### cluster 71: 0% of solutions | same approach? [ ]

`b:max b:sum c:comprehension c:for c:lambda c:maxmin c:ternary`

```python
# s435074344
ni = lambda: int(input())
nm = lambda: map(int, input().split())
nl = lambda: list(map(int, input().split()))

n=ni()
c = [1 if _ == 'R' else 0 for _ in input()]
b = sum(c)

w=0
r=0

for i in range(n):
  if c[i] == 0 and i < b:
    r+=1
  if c[i] == 1 and i >= b:
    w+=1
 

print(max(w,r))
```

### cluster 72: 1% of solutions | same approach? [ ]

`b:min c:dict c:maxmin c:nested_loop c:while f:collections.Counter m:collections`

```python
# s397788594
from collections import Counter

N = int(input())
C = list(input())

cnt = Counter(C)
ans1 = min(cnt["R"], cnt["W"])

ans2 = 0
l, r = 0, N-1
while l < r:
    if C[l] == "W" and C[r] == "R":
        ans2 += 1
        l += 1
        r -= 1
    else:
        if C[l] == "R":
            l += 1
        if C[r] == "W":
            r -= 1

ans = min(ans1, ans2)
print(ans)
```

```python
# s822586990
from collections import Counter

N = int(input())
C = input()

l = 0
r = N - 1

cnt = 0
while l < r:
    while l < r and C[l] == 'R':
        l += 1

    while l < r and C[r] == 'W':
        r -= 1

    if l < r:
        cnt += 1

    l += 1
    r -= 1


d = Counter(C)
min_ = min(d['W'], d['R'])
print(min(min_, cnt))
```

### cluster 73: 0% of solutions | same approach? [ ]

`b:min c:for c:maxmin c:nested_loop c:while m:copy m:math`

```python
# s505181115
import math
import sys
import copy
input = sys.stdin.readline


N=int(input())

T=input()

S=[]
Wcount=0
Rcount=0
for i in range(N):
    S.append(T[i])
    if T[i]=="W":
        Wcount+=1
    else:
        Rcount+=1

search_count=min(Wcount,Rcount)
ans=0

pos=0
Rpos=N-1

#print(S)

while ans<search_count and pos!=Rpos:
    if S[pos]=="W":
        while pos!=Rpos:
            if S[Rpos]=="R":
                #print("kita")
                S[pos]="R"
                S[Rpos]="W"
                ans+=1
                pos+=1
                break
            else:
                Rpos-=1
    else:
        pos+=1

#print(S)




print(ans)
#print(Wcount,Rcount)
```

### cluster 74: 0% of solutions | same approach? [ ]

`b:min c:for c:maxmin c:slice m:bisect m:collections m:heapq`

```python
# s346694738
from collections import defaultdict as dd
from collections import deque
import bisect
import heapq

def ri():
    return int(input())

def rl():
    return list(map(int, input().split()))


def solve():
    n = ri()
    C = input()
    if C[0] == "R":
        R = [1]
        W = [0]
    else:
        R = [0]
        W = [1]

    for c in C[1:]:
        if c == "R":
            R.append(1 + R[-1])
            W.append(W[-1])
        else:
            W.append(1 + W[-1])
            R.append(R[-1])

    best_cost = min(R[-1], W[-1])
    for i in range(n):
        rl = R[i]
        wl = W[i]
        rr = R[-1] - rl
        wr = W[-1] - wl
        swaps = min(wl, rr)
        flips = wl + rr - 2 * swaps
        best_cost = min(best_cost, flips + swaps)
    print (best_cost)






mode = 's'

if mode == 'T':
    t = ri()
    for i in range(t):
        solve()
else:
    solve()
```

### cluster 75: 0% of solutions | same approach? [ ]

`b:sorted b:sum c:comprehension c:sort`

```python
# s548981471
n = int(input())
c = input()
sc = sorted(c)
print(sum(c[i] != sc[i] for i in range(n)) // 2)
```

### cluster 76: 0% of solutions | same approach? [ ]

`b:sum c:comprehension c:for`

```python
# s465261250
N = int(input())
c = input()
a = 0

r = sum([x=='R' for x in c])
for i in range(r):
	if c[i] == 'W':
		a += 1
print(a)
```

### cluster 77: 0% of solutions | same approach? [ ]

`b:sum c:comprehension c:for c:slice c:ternary`

```python
# s721272214
def main():
    n = int(input())
    c = [1 if x=="W" else 0 for x in list(input())]
    white_num = sum(c)
    white_num_of_left = 0
    for _c in c[:n-white_num]:
        if _c == 1:
            white_num_of_left += 1
    print(white_num_of_left)


if __name__ == "__main__":
    main()
```

### cluster 78: 0% of solutions | same approach? [ ]

`b:sum c:comprehension c:for c:ternary f:math.gcd m:collections m:copy m:decimal m:heapq m:itertools m:math m:operator m:os m:re m:string`

```python
# s988936211
import sys, re, os
from collections import deque, defaultdict, Counter
from math import ceil, sqrt, hypot, factorial, pi, sin, cos, radians, acos, atan, asin, log, log10, gcd
from itertools import permutations, combinations, product, accumulate, combinations_with_replacement
from operator import itemgetter, mul
from copy import deepcopy
from string import ascii_lowercase, ascii_uppercase, digits
#from fractions import gcd
from decimal import *
import heapq
def debug(*args):
    if debugmode:
        print(*args)
def input(): return sys.stdin.readline().strip()
def STR(): return input()
def INT(): return int(input())
def FLOAT(): return float(input())
def MAP(): return map(int, input().split())
def S_MAP(): return map(str, input().split())
def LIST(): return list(map(int, input().split()))
def S_LIST(): return list(map(str, input().split()))
def lcm(a, b): return a * b // gcd(a, b)
sys.setrecursionlimit(10 ** 9)
inf = sys.maxsize
mod = 10 ** 9 + 7
dx = [0, 1, 0, -1, 1, -1, -1, 1]
dy = [1, 0, -1, 0, 1, -1, 1, -1]
debugmode = True

n = INT()
c = STR()
arr = [0 if i == 'R' else 1 for i in c]
wnum = sum(arr)
rnum = n - wnum
ans = 0
for i in range(rnum):
    if arr[i] == 1:
        ans += 1
print(ans)
```

### cluster 79: 0% of solutions | same approach? [ ]

`b:sum c:for c:slice`

```python
# s423446384
N = int(input())
L = [0]
for i in input():
    if i == 'R':
        L.append(1)
    else:
        L.append(0)

r = sum(L)
print(r - sum(L[1:r+1]))
```

### cluster 80: 1% of solutions | same approach? [ ]

`c:comprehension c:dict c:for c:slice f:collections.Counter m:collections`

```python
# s522508685
from collections import Counter

n = int(input())
c = input()

a = Counter(c)
b = c[::-1]

cnt = 0
for i in range(a['W']):
    if b[i] == "R":
        cnt += 1
        
print(cnt)
```

```python
# s348403555
from collections import Counter
import sys


def input(): return sys.stdin.readline().strip()
def I(): return int(input())
def LI(): return list(map(int, input().split()))
def IR(n): return [I() for i in range(n)]
def LIR(n): return [LI() for i in range(n)]
def SR(n): return [S() for i in range(n)]
def S(): return input()
def LS(): return input().split()


INF = float('inf')


n = I()
c = S()
# 最終的に RR...RWW...WWW という状態になる
# R の個数を r とすると、左から r 個の石のうち R はそのままで W だけ入れ替えたら良い
r = Counter(list(c))['R']
ans = 0
for elem in c[:r]:
    if elem == 'W':
        ans += 1
print(ans)
```

### cluster 81: 0% of solutions | same approach? [ ]

`c:comprehension c:for`

```python
# s467487308
n = int(input())
c = input()
cnt = [0 for _ in range(n)]
red = 0
for i in range(n):
    if c[i] == 'R':
        red += 1
    cnt[i] = red
print(red - cnt[red-1])
```

### cluster 82: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:nested_loop`

```python
# s171000790
import sys

def II(): return int(input())
def MI(): return map(int,input().split())
def LI(): return list(map(int,input().split()))
def TI(): return tuple(map(int,input().split()))
def RN(N): return [input().strip() for i in range(N)]


def main():
    N = II()
    c = str(input())

    x = 1
    ans = 0
    y = 0

    for i in range(N):
        if y != 0:
            break
        if c[i] == "W":
            for j in range(x, N):
                ii = -j
                if c[ii] == "R" and j < N-i:
                    ans += 1
                    x = j+1
                    break
                if j>= N-i:
                    y += 1
                    break



    print(ans)

if __name__ == "__main__":
	main()
```

### cluster 83: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:ternary`

```python
# s675329209
n = int(input())
s = list(input())
num_R = 0
for i in range(n):
    if s[i]=='R':
        num_R+=1
s_sort = ['R' if i<num_R else 'W' for i in range(n)]
ans = 0
for i in range(n):
    if s[i]=='W' and s_sort[i]=='R':
        ans += 1
    
print(ans)
```

### cluster 84: 1% of solutions | same approach? [ ]

`c:comprehension c:lambda c:nested_loop c:while`

```python
# s145500264
#!python3.8
# -*- coding: utf-8 -*-
# abc174/abc174_d
import sys

s2nn = lambda s: [int(c) for c in s.split(' ')]
ss2nn = lambda ss: [int(s) for s in list(ss)]
ss2nnn = lambda ss: [s2nn(s) for s in list(ss)]
i2s = lambda: sys.stdin.readline().rstrip()
i2n = lambda: int(i2s())
i2nn = lambda: s2nn(i2s())
ii2ss = lambda n: [i2s() for _ in range(n)]
ii2nn = lambda n: ss2nn(ii2ss(n))
ii2nnn = lambda n: ss2nnn(ii2ss(n))

def main():
    N = i2n()
    c = list(i2s())
    l = 0
    r = N - 1
    ans = 0
    while True:
        while l < N and c[l] != 'W':
            l += 1
        while r >= 0 and c[r] != 'R':
            r -= 1
        if l < r and c[l] == 'W' and c[r] == 'R':
            c[l] = 'R'
            c[r] = 'W'
            ans += 1
        else:
            break
    print(ans)
    return

main()
```

```python
# s636069848
inpl = lambda: list(map(int,input().split()))
N = int(input())
c = input()
ans = 0
i = 0
j = N-1
while True:
    while i < N and c[i] == 'R':
        i += 1
    while j >= 0 and c[j] == 'W':
        j -= 1
    if i > j:
        break
    else:
        ans += 1
        i += 1
        j -= 1
print(ans)
```

### cluster 85: 0% of solutions | same approach? [ ]

`c:comprehension c:nested_loop c:while m:collections m:functools m:math`

```python
# s573933584
import math
from functools import reduce
from collections import deque
import sys
sys.setrecursionlimit(10**7)

def input():
    return sys.stdin.readline().strip()

# スペース区切りの入力を読み込んで数値リストにして返します。
def get_nums_l():
    return [ int(s) for s in input().split(" ")]

# 改行またはスペース区切りの入力をすべて読み込んでイテレータを返します。
def get_all_int():
    return map(int, open(0).read().split())

def log(*args):
    print("DEBUG:", *args, file=sys.stderr)

def main():
    INF = 999999999999999999999999
    MOD = 10**9+7

    n = int(input())
    S = input()

    l = 0
    r = n-1
    ans = 0
    while l<r:
        while l<n and S[l] != "W":
            l += 1
        while r>0 and S[r] != "R":
            r -= 1
        # log(l,r)
        if l<r:
            ans += 1
        l+=1
        r-=1
    print(ans)

main()
```

### cluster 86: 0% of solutions | same approach? [ ]

`c:dict c:nested_loop c:slice c:while f:collections.Counter m:collections`

```python
# s133220487
import sys
sys.setrecursionlimit(10**7)

def input(): return sys.stdin.readline()[:-1]
mod = 10**9 + 7
def readInt():return int(input())
def readIntList():return list(map(int,input().split()))
def readStringList():return list(input())
def readStringListWithSpace():return list(input().split())
def readString():return input()

n = readInt()
text = readStringList()
import collections
c  = collections.Counter(text)
if c['W'] == 0:
    print("0")
    exit()
i,j,count = 0,len(text)-1,0

while i <= j and i < len(text):
    if text[i] == 'W':
        while text[j] != 'R' and j > 0:
            j -= 1
        if i <= j and j > 0:
            text[i],text[j] = text[j],text[i]
            count += 1
    i += 1
print(count)
```

### cluster 87: 0% of solutions | same approach? [ ]

`c:for c:nested_loop`

```python
# s013930873
n = int(input())
c = input()

lft = 0
rht = 0

ans = 0

flag = False

for i in range(n):
    #print(i,rht)
    if flag == True:
        break
    if n-1-rht <= i:
        break
    if c[i] == 'W':
        for j in range(n-i):
            if n-1-j-rht == i:
                flag = True
                break
            if c[n-1-j-rht] == 'R':
                ans += 1
                rht += j+1
                break

print(ans)
```

### cluster 88: 0% of solutions | same approach? [ ]

`c:global c:while`

```python
# s599784213
N = int(input())
C = input()
C = list(C)
left = 0
length = len(C) - 1
right = length


def checkLeft():
    global left

    while C[left] == "R" and left < length:
        left += 1


def checkRight():
    global right
    while C[right] == "W" and right > 0:
        right -= 1


checkLeft()
checkRight()
# print(left, right)
cnt = 0
while left < right:
    C[left] = "R"
    C[right] = "W"
    checkLeft()
    checkRight()
    cnt += 1
    # print(left, right)
print(cnt)
```

### cluster 89: 0% of solutions | same approach? [ ]

`c:lambda c:while`

```python
# s709493876
import sys
input = lambda: sys.stdin.readline().rstrip()

def set_w(c, s):
    # sをWの位置にセット
    while s < len(c):
        if c[s] == 'W':
            return s
        else:
            s += 1
    return s

def main():
    n = int(input())
    c = list(input())
    s = 0
    e = len(c) - 1
    ans = 0

    # sを最初のWにセット
    s = set_w(c, s)

    while e > s:
        if c[e] == 'R':
            c[s] = 'R'
            c[e] = 'W'
            s = set_w(c, s)
            ans += 1
        e -= 1
    print(ans)

if __name__ == '__main__':
    main()
```

### cluster 90: 0% of solutions | same approach? [ ]

`c:nested_loop c:while f:numpy.array f:numpy.count_nonzero m:numpy`

```python
# s615224315
import numpy as np

N=int(input())
c=np.array(list(input()))
n=np.count_nonzero(c == 'R')
i=0
j=N-1
cnt=0
if N==n:
    print(cnt)
    exit(0)
while 1:
    while c[i]!='W' and i<n:
        i+=1
    while c[j]!='R' and j>n-1:
        j-=1
    if i>=n or j<n:
        print(cnt)
        exit(0)
    temp=c[i]
    c[i]=c[j]
    c[j]=temp
    cnt+=1

print(cnt)
```

### cluster 91: 0% of solutions | same approach? [ ]

`c:recursion`

```python
# s907059815
# ABC174 D
import sys
sys.setrecursionlimit(3*10**5)

N=int(input())
S=input()

def search(l,r):
    # 半開区間
    if l==r:
        return 0
    if S[l]=='R':
        return search(l+1,r)
    if S[r-1]=='W':
        return search(l,r-1)
    return search(l+1,r-1)+1
print(search(0,N))
```

## p03272 (300 solutions, 13 clusters)

### cluster 0: 89% of solutions | same approach? [ ]

``

```python
# s440717846
N, i = map(int, input().split())
print(N - i + 1)
```

```python
# s791171152
n, i = map(int, input().split())
print(n-i+1)
```

### cluster 1: 5% of solutions | same approach? [ ]

`c:comprehension`

```python
# s981754844
N,M = [int(x) for x in input().split()]
print(N-M+1)
```

```python
# s794420216
n, i = [int(x) for x in input().split()]
print([n - i + 1, 1][int(n == 1)])
```

### cluster 2: 2% of solutions | same approach? [ ]

`a:replace b:eval`

```python
# s357292897
print(eval(input().replace(' ','-'))+1)
```

```python
# s050821122
print(eval(input().replace(' ', '-')) + 1)
```

### cluster 3: 1% of solutions | same approach? [ ]

`c:ternary`

```python
# s280957682
def Train(n , i):

    return n - i + 1 if n != 1 else 1

def main():
    n , i = map(int , input().split())
    print(Train(n , i))

if __name__ == '__main__':
    main()
```

```python
# s622871667
N,i = map(int,input().split())
print(1) if N==i else print(N-i+1)
```

### cluster 4: 0% of solutions | same approach? [ ]

`a:index c:slice c:slice_step`

```python
# s639576520
def main():
    n, i = map(int, input().split())
    train = list(range(1, n+1))[::-1]
    ans = train.index(i) + 1
    print(ans)


if __name__ == "__main__":
    main()
```

### cluster 5: 0% of solutions | same approach? [ ]

`b:next c:for c:generator c:nested_loop`

```python
# s577614789
#!/usr/bin/env python3
import sys


def solve(N: int, i: int):
    print(N-i+1)
    return


# Generated by 1.1.4 https://github.com/kyuridenamida/atcoder-tools  (tips: You use the default template now. You can remove this line by using your custom template)
def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    i = int(next(tokens))  # type: int
    solve(N, i)

if __name__ == '__main__':
    main()
```

### cluster 6: 0% of solutions | same approach? [ ]

`b:next c:for c:generator c:nested_loop c:try m:collections m:fractions m:functools m:itertools m:math`

```python
# s888695790
#!/usr/bin/env python3
import sys
from math import *
from itertools import *
from collections import *
from functools import *
try:
    from math import gcd
except Exception:
    from fractions import gcd


def solve(N: int, i: int):
    return N - (i - 1)


def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    i = int(next(tokens))  # type: int
    result = solve(N, i)
    print(result)

if __name__ == '__main__':
    main()
```

### cluster 7: 0% of solutions | same approach? [ ]

`c:bitwise`

```python
# s628295114
import sys

read = sys.stdin.read
readline = sys.stdin.readline
readlines = sys.stdin.readlines
sys.setrecursionlimit(10 ** 9)
INF = 1 << 60
MOD = 1000000007


def main():
    N, i = map(int, readline().split())

    print(N - i + 1)

    return


if __name__ == '__main__':
    main()
```

### cluster 8: 0% of solutions | same approach? [ ]

`c:comprehension c:lambda m:bisect m:collections m:copy m:heapq m:itertools m:math m:string`

```python
# s979311764
import bisect, collections, copy, heapq, itertools, math, string, sys
input = lambda: sys.stdin.readline().rstrip() 
sys.setrecursionlimit(10**7)
INF = float('inf')
def I(): return int(input())
def F(): return float(input())
def SS(): return input()
def LI(): return [int(x) for x in input().split()]
def LI_(): return [int(x)-1 for x in input().split()]
def LF(): return [float(x) for x in input().split()]
def LSS(): return input().split()

def resolve():
    N, i = LI()

    print(N-i+1)

if __name__ == '__main__':
    resolve()
```

### cluster 9: 0% of solutions | same approach? [ ]

`c:comprehension f:math.gcd m:bisect m:collections m:copy m:functools m:math m:pprint`

```python
# s383062952
import sys
import copy
import math
import bisect
import pprint
import bisect
from functools import reduce
from copy import deepcopy
from collections import deque

def lcm(x, y):
    return (x * y) // math.gcd(x, y)

if __name__ == '__main__':
    a = [int(i) for i in input().split()]
    
    print(a[0]+1-a[1])
```

### cluster 10: 0% of solutions | same approach? [ ]

`c:lambda`

```python
# s487448950
INT = lambda: int(input())
INTM = lambda: map(int,input().split())
STRM = lambda: map(str,input().split())
STR = lambda: str(input())
LIST = lambda: list(map(int,input().split()))
LISTS = lambda: list(map(str,input().split()))
def do():
    n,i=INTM()
    print(n-i+1)
if __name__ == '__main__':
    do()
```

### cluster 11: 0% of solutions | same approach? [ ]

`m:fractions m:itertools`

```python
# s054124670
import itertools
import fractions
def main():
  n,i = map(int, input().split())
  print(n-i+1)
if __name__ == '__main__':
  main()
```

### cluster 12: 0% of solutions | same approach? [ ]

`m:math`

```python
# s333067332
import math
import sys

X,Y=map(int,input().split())

print(X-Y+1)
```

## p03831 (294 solutions, 63 clusters)

### cluster 0: 44% of solutions | same approach? [ ]

`b:min c:for c:maxmin`

```python
# s066196440
N,A,B=list(map(int,input().split()))
l=list(map(int,input().split()))
ans=0
for i in range(N-1):
   ans+=min((l[i+1]-l[i])*A,B)
print(ans)
```

```python
# s244052724
N,A,B = map(int,input().split())
X = list(map(int,input().split()))

cost = 0
now = X[0]

for i in range(N):
    next = X[i]

    cost += min(A*(next-now),B)

    now = next

print(cost)
```

### cluster 1: 22% of solutions | same approach? [ ]

`c:for`

```python
# s723038449
#!/usr/bin/env python
# coding: utf-8

# In[1]:


N,A,B = map(int, input().split())
X = list(map(int, input().split()))


# In[2]:


c = 0
for i in range(N-1):
    dist = X[i+1] - X[i]
    if dist*A > B:
        c += B
    else:
        c += dist*A
print(c)


# In[ ]:
```

```python
# s976026629
n, a, b = map(int, input().split())
li_x = list(map(int, input().split()))
delta = []
for i in range(1, n):
    delta.append(li_x[i]-li_x[i-1])
ans = 0
for i in  delta:
    if i*a >= b:
        ans += b
    else:
        ans += i*a
print(ans)
```

### cluster 2: 4% of solutions | same approach? [ ]

`c:comprehension c:for`

```python
# s240227272
def inpl(): return [int(i) for i in input().split()]

N,A,B = inpl()
Xi = inpl()
dist =[]
ans = 0
for i in range(N-1):
    dist.append(Xi[i+1]-Xi[i])
for i in range(N-1):
    if dist[i]*A <B:
        ans += dist[i]*A
    else:
        ans += B

print(ans)
```

```python
# s774919426
# -*- coding: utf-8 -*-
n,a,b = map(int, input().split())
x = [int(i) for i in input().split()]

ret = 0
for i in range(n-1):
    if (x[i+1]-x[i])*a>=b:
        ret += b
    else:
        ret += (x[i+1]-x[i])*a
print(ret)
```

### cluster 3: 3% of solutions | same approach? [ ]

`b:min b:sum c:comprehension c:maxmin`

```python
# s076338993
n, a, b = map(int, input().split())
xs = list(map(int, input().split()))

ans = sum([min((xs[i] - xs[i - 1]) * a, b) for i in range(1, n)])
print(ans)
```

```python
# s680262441
N,A,B=map(int,input().split(" "));X=list(map(int,input().split(" ")));print(sum([min(A*(X[i+1]-X[i]),B)for i in range(N-1)]))
```

### cluster 4: 2% of solutions | same approach? [ ]

`b:min b:sum b:zip c:comprehension c:maxmin c:slice`

```python
# s889518225
N,A,B = map(int,input().split())
X = [int(x) for x in input().split()]

dist = [a-b for a,b in zip(X[1:],X[:-1])]
ans = [min(x*A,B) for x in dist]

print(sum(ans))
```

```python
# s937244230
# 入力
N, A, B = map(int, input().split())
X = list(map(int, input().split()))

# 町1, 町2, ..., 町Nの順に訪問する
ans = sum(
    min(A * (r - l), B)
    for l, r in zip(X, X[1:])
)

# 出力
print(ans)
```

### cluster 5: 1% of solutions | same approach? [ ]

`c:for c:slice`

```python
# s052617890
n,a,b = map(int,input().split())

x = list(map(int,input().split()))

res = 0

now = x[0]

for nxt in x[1:]:
    dis = nxt - now
    if dis*a>b:
        res+=b
    else:
        res+=dis*a
    now = nxt
print(res)
```

```python
# s530104942
n, a, b = map(int, input().split())
xlist = list(map(int, input().split()))

prevx = xlist[0]
c = 0
for x in xlist[1:]:
  if (x - prevx) * a > b:
    c += b
  else:
    c += (x - prevx) * a
  prevx = x
print(c)
```

### cluster 6: 2% of solutions | same approach? [ ]

`b:zip c:for c:slice`

```python
# s962467996
N, A, B = list(map(int, input().split(" ")))
X_list = list(map(int, input().split(" ")))

val = 0

for X1, X2 in zip(X_list[:-1], X_list[1:]):
    A_val = A*(X2-X1) 
    if A_val > B:
        val += B
    else:
        val += A_val
print (val)
```

```python
# s440238101
N, A, B = map(int, input().split())
X = list(map(int, input().split()))
ans = 0
for x1, x2 in zip(X, X[1:]):
    if (x2 - x1) * A < B:
        ans += (x2 - x1) * A
    else:
        ans += B
print(ans)
```

### cluster 7: 1% of solutions | same approach? [ ]

`b:sum c:for`

```python
# s285823808
n, a, b = map(int, input().split())
x = list(map(int, input().split()))
uf = [1]*n
ans = 0
for i in range(n-1):
    if a*(x[i+1]-x[i]) <= b:
        ans += a*(x[i+1]-x[i])
        uf[i+1] = 0
ans += b*(sum(uf)-1)
print(ans)
```

```python
# s581902205
n, a, b = map(int, input().split())
X = list(map(int, input().split()))
cost = [0]*n
for i in range(n-1):
    if (X[i+1] - X[i])*a > b:
        cost[i+1] = b
        continue
    cost[i+1] = (X[i+1] - X[i])*a
ans = sum(cost)
print(ans)
```

### cluster 8: 1% of solutions | same approach? [ ]

`c:for c:slice c:ternary`

```python
# s262283446
n, a, b = map(int, input().split())
xs = list(map(int, input().split()))
p = xs[0]
ans = 0
for x in xs[1:]:
    ans += (x-p)*a if (x-p)*a < b else b
    p = x
print(ans)
```

```python
# s867167901
N,A,B = map(int, input().split())
x_list = list(map(int, input().split()))

res = 0
cur = x_list[0]
for x in x_list[1:]:
    res += B if (x - cur) * A > B else (x-cur)*A
    cur = x
print(res)
```

### cluster 9: 0% of solutions | same approach? [ ]

`a:__init__ a:add a:bit_length a:extend a:setdefault b:chr b:min b:ord b:pow b:set b:sorted b:super c:class c:for c:maxmin c:nested_loop c:set c:sort c:ternary c:while f:copy.deepcopy f:functools.reduce f:math.gcd m:bisect m:collections m:copy m:functools m:heapq m:itertools m:math`

```python
# s690448515
import sys
from sys import exit
from collections import deque
from copy import deepcopy
from bisect import bisect_left, bisect_right, insort_left, insort_right
from heapq import heapify, heappop, heappush
from itertools import product, permutations, combinations, combinations_with_replacement
from functools import reduce
from math import gcd, sin, cos, tan, asin, acos, atan, degrees, radians

sys.setrecursionlimit(10**6)
INF = 10**20
eps = 1.0e-20
MOD = 10**9+7

def lcm(x,y):
    return x*y//gcd(x,y)
def lgcd(l):
    return reduce(gcd,l)
def llcm(l):
    return reduce(lcm,l)
def powmod(n,i,mod):
    return pow(n,mod-1+i,mod) if i<0 else pow(n,i,mod)
def div2(x):
    return x.bit_length()
def div10(x):
    return len(str(x))-(x==0)
def intput():
    return int(input())
def mint():
    return map(int,input().split())
def lint():
    return list(map(int,input().split()))
def ilint():
    return int(input()), list(map(int,input().split()))
def judge(x, l=['Yes', 'No']):
    print(l[0] if x else l[1])
def lprint(l, sep='\n'):
    for x in l:
        print(x, end=sep)
def ston(c, c0='a'):
    return ord(c)-ord(c0)
def ntos(x, c0='a'):
    return chr(x+ord(c0))
class counter(dict):
    def __init__(self, *args):
        super().__init__(args)
    def add(self,x,d=1):
        self.setdefault(x,0)
        self[x] += d
    def list(self):
        l = []
        for k in self:
            l.extend([k]*self[k])
        return l
class comb():
    def __init__(self, n, mod=None):
        self.l = [1]
        self.n = n
        self.mod = mod
    def get(self,k):
        l,n,mod = self.l, self.n, self.mod
        k = n-k if k>n//2 else k
        while len(l)<=k:
            i = len(l)
            l.append(l[i-1]*(n+1-i)//i if mod==None else (l[i-1]*(n+1-i)*powmod(i,-1,mod))%mod)
        return l[k]
def pf(x,mode='counter'):
    C = counter()
    p = 2
    while x>1:
        k = 0
        while x%p==0:
            x //= p
            k += 1
        if k>0:
            C.add(p,k)
        p = p+2-(p==2) if p*p<x else x
    if mode=='counter':
        return C
    S = set([1])
    for k in C:
        T = deepcopy(S)
        for x in T:
            for i in range(1,C[k]+1):
                S.add(x*(k**i))
    if mode=='set':
        return S
    if mode=='list':
        return sorted(list(S))

N,A,B=mint()
X=lint()
dp=[0]*N
for i in range(N-1):
    dp[i+1]=dp[i]+min(A*(X[i+1]-X[i]),B)
print(dp[N-1])
```

### cluster 10: 0% of solutions | same approach? [ ]

`a:__next__ b:min c:for c:generator c:lambda c:maxmin c:slice f:clipboard.get m:clipboard`

```python
# s088006761
import sys

input_methods=['clipboard','file','key']
using_method=0
input_method=input_methods[using_method]

tin=lambda : map(int, input().split())
lin=lambda : list(tin())
mod=1000000007

#+++++

def main():
	#a = int(input())
	n, a, b = tin()
	#s = input()	
	al=lin()
	pos=al[0]
	ret=0
	for np in al[1:]:
		ret += min(b, (np-pos)*a)
		pos = np
	return ret
	
	
#+++++
isTest=False

def pa(v):
	if isTest:
		print(v)
		
def input_clipboard():
	import clipboard
	input_text=clipboard.get()
	input_l=input_text.splitlines()
	for l in input_l:
		yield l

if __name__ == "__main__":
	if sys.platform =='ios':
		if input_method==input_methods[0]:
			ic=input_clipboard()
			input = lambda : ic.__next__()
		elif input_method==input_methods[1]:
			sys.stdin=open('inputFile.txt')
		else:
			pass
		isTest=True
	else:
		pass
		#input = sys.stdin.readline
			
	ret = main()
	if ret is not None:
		print(ret)
```

### cluster 11: 0% of solutions | same approach? [ ]

`a:empty a:get a:put c:while f:queue.Queue m:queue`

```python
# s144487981
import queue
n, a, b = map(int, input().split())
x = list(map(int, input().split()))

vals = [float('inf')]*n
vals[0] = 0

c = queue.Queue()
c.put(1)

while not c.empty():
    d = c.get()
    if d == n:
        continue
    if b+vals[d-1] < vals[d]:
        vals[d] = b+vals[d-1]
    if a*(x[d]-x[d-1])+vals[d-1] < vals[d]:
        vals[d] = a*(x[d]-x[d-1])+vals[d-1]
    c.put(d+1)
print(vals[-1])
```

### cluster 12: 0% of solutions | same approach? [ ]

`a:format c:for c:lambda c:ternary f:sys.stderr.write m:collections m:itertools m:math m:os`

```python
# s062997755
def main():
    from sys import setrecursionlimit, stdin, stderr
    from os import environ
    from collections import defaultdict, deque, Counter
    from math import ceil, floor
    from itertools import accumulate, combinations, combinations_with_replacement
    setrecursionlimit(10**6)
    dbg = (lambda *something: stderr.write("\033[92m{}\033[0m".format(str(something)+'\n'))) if 'TERM_PROGRAM' in environ else lambda *x: 0
    input = lambda: stdin.readline().rstrip()
    LMIIS = lambda: list(map(int,input().split()))
    II = lambda: int(input())
    P = 10**9+7
    INF = 10**18+10

    N,A,B = LMIIS()
    X = LMIIS()
    prev = X[0]
    fatigue = 0
    for i in range(1,N):
        distance = X[i] - X[i-1]
        if A*distance < B:
            fatigue += A*distance
        else:
            fatigue += B
    print(fatigue)          
    
main()
```

### cluster 13: 0% of solutions | same approach? [ ]

`a:index a:sort c:for c:sort m:array m:bisect m:collections m:fractions m:heapq m:itertools m:math m:random m:re m:string m:time`

```python
# s976964341
import math,string,itertools,fractions,heapq,collections,re,array,bisect,sys,random,time

sys.setrecursionlimit(10**7)
inf = 10**20
mod = 10**9 + 7

def LI(): return list(map(int, input().split()))
def II(): return int(input())
def LS(): return input().split()
def S(): return input()


def main():
    n,a,b = LI()
    r = 0
    x = LI()

    t = x[0]
    x.sort()
    i = x.index(t)
    if i == n-1 or i == 0:
        for j in range(n-1):
            if (x[j+1] - x[j]) * a < b:
                r += (x[j+1] - x[j]) * a
            else:
                r += b
        return r

    if (x[i+1]-x[0])*a < b:
        r += ((t - x[0]) + (x[i+1] - x[0]))*a
        for j in range(i+2,n):
            if (x[j] - x[j-1]) * a < b:
                r += (x[j] - x[j-1]) * a
            else:
                r += b
        return r
    if (x[-1]-x[i-1])*a < b:
        r += ((x[-1] - t) + (x[-1] - x[i-1]))*a
        for j in range(i-1):
            if (x[j+1] - x[j]) * a < b:
                r += (x[j+1] - x[j]) * a
            else:
                r += b
        return r

    for j in range(i+2,n):
        if (x[j] - x[j-1]) * a < b:
            r += (x[j] - x[j-1]) * a
        else:
            r += b
    for j in range(i-1):
        if (x[j+1] - x[j]) * a < b:
            r += (x[j+1] - x[j]) * a
        else:
            r += b
    r += b

    return r


print(main())
```

### cluster 14: 0% of solutions | same approach? [ ]

`a:insert b:min c:comprehension c:for c:maxmin`

```python
# s241383363
N, A, B = map(int,input().split())
X = [int(i) for i in input().split()]
X.insert(0,0)

ans = 0
for i in range(2, N+1):
    ans += min(A *(X[i] -X[i-1]), B)

print(ans)
```

### cluster 15: 0% of solutions | same approach? [ ]

`a:join b:min c:comprehension c:for c:maxmin`

```python
# s123002789
import sys
sys.setrecursionlimit(10 ** 9)
# input = sys.stdin.readline    ####
def int1(x): return int(x) - 1
def II(): return int(input())
def MI(): return map(int, input().split())
def MI1(): return map(int1, input().split())
def LI(): return list(map(int, input().split()))
def LI1(): return list(map(int1, input().split()))
def LLI(rows_number): return [LI() for _ in range(rows_number)]
def MS(): return input().split()
def LS(): return list(input())
def LLS(rows_number): return [LS() for _ in range(rows_number)]
def printlist(lst, k=' '): print(k.join(list(map(str, lst))))
INF = float('inf')
# from math import ceil, floor, log2
# from collections import deque, defaultdict
# from itertools import combinations as comb, combinations_with_replacement as comb_w, accumulate, product, permutations
# from heapq import heapify, heappop, heappush
# import numpy as np    # cumsum
# from bisect import bisect_left, bisect_right

def solve():
    N, A, B = MI()
    X = LI()
    ans = 0
    for i in range(N-1):
        ans += min(A * (X[i+1]-X[i]), B)
    print(ans)

if __name__ == '__main__':
    solve()
```

### cluster 16: 0% of solutions | same approach? [ ]

`a:pop b:min b:sum c:comprehension c:maxmin c:while`

```python
# s686939417
(n, a, b), xx = [list(map(int, s.split())) for s in open(0)]

suc = xx.pop()

dx = []

while len(xx):
    prec = xx.pop()
    dx.append(suc-prec)
    suc = prec

dx = [min(d*a, b) for d in dx]

print(sum(dx))
```

### cluster 17: 0% of solutions | same approach? [ ]

`a:pop c:for`

```python
# s722345164
n, a, b, *x = map(int, open(0).read().split())
ans = 0
t = x.pop(0)
for i in x:
    if a*(i-t)>b: ans += b
    else: ans += a*(i-t)
    t = i
print(ans)
```

### cluster 18: 0% of solutions | same approach? [ ]

`a:pop c:while`

```python
# s015073466
N, A, B = map(int, input().split(' '))
X_list = list(map(int, input().split(' ')))

d_max = B // A + 1

cost = 0
x_1 = X_list.pop()
while(X_list):
    x_2 = X_list.pop()
    d = x_1 - x_2
    if d < d_max:
        cost += A * d
    else:
        cost += B
    x_1 = x_2

print(cost)
```

### cluster 19: 0% of solutions | same approach? [ ]

`a:rsplit b:abs c:for`

```python
# s669382766
import sys

N, A, B = map(int, input().split())
X = list(map(int, sys.stdin.readline().rsplit()))

res = 0
for i in range(1, N):
    cost = abs(X[i] - X[i - 1]) * A
    if cost < B:
        res += cost
    else:
        res += B

print(res)
```

### cluster 20: 1% of solutions | same approach? [ ]

`a:sort b:abs b:min c:for c:maxmin c:sort`

```python
# s545691748
N,A,B = list(map(int, input().split(" ")))
Xs = list(map(int, input().split(" ")))
Xs.sort()
ans = 0
for i in range(1,N ):
    ans += min (B,abs(Xs[i] - Xs[i-1])* A )

print(ans)
```

```python
# s629338949
import sys
input = sys.stdin.readline
sys.setrecursionlimit(10 ** 9)
MOD = 10 ** 9 + 7

N, A, B = map(int, input().split())
X = list(map(int, input().split()))
X.sort()

ans = 0
for i in range(N - 1):
    ans += min(B, A * (X[i + 1] - X[i]))

print (ans)
```

### cluster 21: 0% of solutions | same approach? [ ]

`a:sort b:min b:sum c:for c:maxmin c:sort m:collections`

```python
# s813626342
import sys
input = sys.stdin.readline
from collections import *

N, A, B = map(int, input().split())
X = list(map(int, input().split()))
l = []

for i in range(N-1):
    l.append(X[i+1]-X[i])

l.sort(reverse=True)
ans = 10**18
walk = sum(l)

for i in range(N):
    ans = min(ans, B*i+walk*A)
    
    if i<N-1:
        walk -= l[i]

print(ans)
```

### cluster 22: 0% of solutions | same approach? [ ]

`a:sort c:for c:sort`

```python
# s439351179
N,A,B=map(int,input().split())
X=list(map(int,input().split()))
X.sort()
ans=0
a=X[0]
for i in range(1,N):
  if (X[i]-a)*A<B:
    ans+=(X[i]-a)*A
  else:
    ans+=B
  a=X[i]
print(ans)
```

### cluster 23: 0% of solutions | same approach? [ ]

`a:sum c:slice f:numpy.array f:numpy.minimum m:numpy`

```python
# s675992452
import numpy as np


N, A, B = map(int, input().split())
X = np.array(list(map(int, input().split())))
print(np.minimum((X[1:] - X[:-1]) * A, B).sum())
```

### cluster 24: 1% of solutions | same approach? [ ]

`b:abs b:min b:zip c:comprehension c:for c:maxmin c:slice`

```python
# s606768590
N, A, B = map(int, input().split())
X = list(map(int, input().split()))
d = [abs(j - i) for i, j in zip(X[:-1], X[1:])]
ans = 0
for i in d:
  ans += min(i * A, B)
print(ans)
```

```python
# s538487089
N,A,B = (int(i) for i in input().split())
X = [int(i) for i in input().split()]
dp = [0]*N
for i in range(N-1):
    a = abs(X[i]-X[i+1])*A
    b = B
    dp[i+1] = min(a,b) + dp[i]
print(dp[-1])
```

### cluster 25: 0% of solutions | same approach? [ ]

`b:abs c:comprehension c:for c:slice m:math`

```python
# s537509025
from math import ceil

n, a, b = map(int, input().split())
x_array = [int(x) for x in input().split()]

now = x_array[0]
ans = 0
for x in x_array[1:]:
    if abs(x-now)*a > b:
        ans += b
    else:
        ans += abs(now-x)*a
    now = x
print(ans)
```

### cluster 26: 0% of solutions | same approach? [ ]

`b:abs c:for`

```python
# s750091112
def main():
    N, A, B = map(int, input().split())
    X = list(map(int, input().split()))

    cost = 0
    for i in range(N-1):
        distance = abs(X[i] - X[i+1])
        if distance * A < B:
            cost += distance * A
        else:
            cost += B
    print(cost)

if __name__ == "__main__":
    main()
```

### cluster 27: 0% of solutions | same approach? [ ]

`b:chr b:min b:ord c:comprehension c:dict c:for c:maxmin f:time.time m:bisect m:collections m:heapq m:itertools m:math m:string m:time`

```python
# s640932875
from heapq import heappush, heappop, heapify
from collections import deque, defaultdict, Counter
import itertools
from itertools import permutations, combinations, accumulate
import sys
import bisect
import string
import math
import time


def I(): return int(input())


def S(): return input()


def MI(): return map(int, input().split())


def MS(): return map(str, input().split())


def LI(): return [int(i) for i in input().split()]


def LI_(): return [int(i)-1 for i in input().split()]


def StoI(): return [ord(i)-97 for i in input()]


def ItoS(nn): return chr(nn+97)


def input(): return sys.stdin.readline().rstrip()


def show(*inp, end='\n'):
    if show_flg:
        print(*inp, end=end)


def print_matrix(mat):
    for i in range(len(mat)):
        print(*mat[i])


yn = {False: 'No', True: 'Yes'}
YN = {False: 'NO', True: 'YES'}
MOD = 10**9+7
inf = float('inf')
IINF = 10**10
l_alp = string.ascii_lowercase
u_alp = string.ascii_uppercase
ts = time.time()
sys.setrecursionlimit(10**6)
nums = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10']

show_flg = False
# show_flg = True


def main():
    N, A, B = MI()
    X = LI()
    ans = 0

    for i in range(1, N):
        ans += min((X[i] - X[i-1]) * A, B)

    print(ans)


if __name__ == '__main__':
    main()
```

### cluster 28: 1% of solutions | same approach? [ ]

`b:enumerate b:min c:comprehension c:for c:maxmin c:slice`

```python
# s422182000
n,a,b=map(int,input().split())
x=list(map(int,input().split()))
ans=0
for i,j in enumerate(x[:n-1],1):
  ans+=min((x[i]-j)*a,b)
print(ans)
```

```python
# s011861927
N,A,B = [int(x) for x in input().split()]
X = [int(x) for x in input().split()]
cost = 0
for ind,x in enumerate(X[:-1]):
    cost += min((X[ind+1]-x)*A,B)
print(cost)
```

### cluster 29: 1% of solutions | same approach? [ ]

`b:enumerate c:for f:math.ceil m:math`

```python
# s103342634
import math
# import numpy as np  # Pythonのみ！
# from operator import xor
# import re
# from scipy.sparse.csgraph import connected_components  # Pythonのみ！
# ↑cf.  https://note.nkmk.me/python-scipy-connected-components/
# from scipy.sparse import csr_matrix
# import statistics # Pythonのみ
# import string
import sys
sys.setrecursionlimit(10 ** 5 + 10)
def input(): return sys.stdin.readline().strip()

def resolve():
    def main():
        N,A,B=map(int,input().split())
        X=list(map(int,input().split()))
        if A>=B:
            return (N-1)*B
        else:
            ans=0
            merit=math.ceil(B/A)
            for i in range(N-1):
                d=X[i+1]-X[i]
                if d>=merit:
                    ans+=B
                else:
                    ans+=A*d
            return ans
    print(main())


    
resolve()
```

```python
# s722178775
import math
n,a,b = map(int,input().split())
li = list(map(int,input().split()))
sakai = math.ceil(b/a)
ans = 0
for i,l in enumerate(li):
    if i == 0:
        continue
    #print(ans,i,l-li[i-1],sakai)
    if l-li[i-1]>=sakai:
        ans += b
    else:
        ans += a*(l-li[i-1])
print(ans)
```

### cluster 30: 0% of solutions | same approach? [ ]

`b:iter b:min b:next b:sum c:comprehension c:for c:generator c:maxmin`

```python
# s620278326
def iter2(it):
    x = iter(it)
    before = next(x)
    for item in x:
        yield before, item
        before = item

N, A, B = map(int, input().split())
xs = list(map(int, input().split()))

costs = (min(B, A*(x2-x1)) for x1, x2 in iter2(xs))
print(sum(costs))
```

### cluster 31: 0% of solutions | same approach? [ ]

`b:max b:min c:comprehension c:for c:maxmin`

```python
# s818973035
n,a,b=map(int, input().split())
x=list(map(int, input().split()))
y=[x[i+1]-x[i] for i in range(n-1)]
ymax=max(y)
cnt=0
for i in range(n-1):
  cnt+=min(a*y[i],b)
print(cnt)
```

### cluster 32: 0% of solutions | same approach? [ ]

`b:max c:for c:lambda c:maxmin`

```python
# s186615854
import sys
input = lambda : sys.stdin.readline().rstrip()
sys.setrecursionlimit(max(1000, 10**9))
write = lambda x: sys.stdout.write(x+"\n")


n,a,b = list(map(int, input().split()))
x = list(map(int, input().split()))
ans = 0
for i in range(n-1):
    if (x[i+1] - x[i])*a > b:
        ans += b
    else:
        ans += (x[i+1] - x[i])*a
print(ans)
```

### cluster 33: 0% of solutions | same approach? [ ]

`b:min b:sum c:for c:generator c:maxmin m:itertools`

```python
# s979363008
import sys
input = sys.stdin.readline
from itertools import chain

N, A, B = map(int, input().split())
X = list(map(int, input().split()))

def main():
    for i in range(1,N):
        yield min((X[i] - X[i-1])*A, B)


print(sum(main()))
```

### cluster 34: 0% of solutions | same approach? [ ]

`b:min c:comprehension c:for c:lambda c:maxmin m:bisect m:collections m:copy m:heapq m:itertools m:math m:string`

```python
# s358259519
import bisect, collections, copy, heapq, itertools, math, string, sys
input = lambda: sys.stdin.readline().rstrip() 
sys.setrecursionlimit(10**7)
INF = float('inf')
def I(): return int(input())
def F(): return float(input())
def SS(): return input()
def LI(): return [int(x) for x in input().split()]
def LI_(): return [int(x)-1 for x in input().split()]
def LF(): return [float(x) for x in input().split()]
def LSS(): return input().split()

def resolve():
    N, A, B = LI()
    X = LI()

    ans = 0
    for i in range(N - 1):
        d =X[i+1] - X[i]
        ans += min(A * d, B)

    print(ans)

if __name__ == '__main__':
    resolve()
```

### cluster 35: 1% of solutions | same approach? [ ]

`b:min c:comprehension c:for c:maxmin m:bisect m:collections m:heapq m:math`

```python
# s164607000
# input()
# int(input())
# map(int, input().split())
# list(map(int, input().split()))
import math
import sys
import bisect
import heapq  # 優先度付きキュー(最小値取り出し)
from collections import deque
inf = 10 ** 15
mod = 10 ** 9 + 7
n,a,b = map(int, input().split())
if b <= a:
    print(b*(n-1))
    sys.exit()
x = list(map(int, input().split()))
dp = [inf for i in range(n+1)] # iにつく時の最小の消費量
dp[1] = 0
for i in range(1,n):
    dp[i+1] = dp[i] + min((x[i]-x[i-1])*a, b)
print(dp[n])
```

```python
# s243913264
import sys
from collections import Counter
from collections import deque
import heapq
import math
import fractions
import bisect
import itertools
def input(): return sys.stdin.readline().strip()
def mp(): return map(int,input().split())
def lmp(): return list(map(int,input().split()))

n,a,b=mp()
x=lmp()
ans=0
for i in range(n-1):
    ans+=min((x[i+1]-x[i])*a,b)
print(ans)
```

### cluster 36: 0% of solutions | same approach? [ ]

`b:min c:comprehension c:for c:maxmin m:heapq m:math m:operator m:os m:re m:string`

```python
# s136355593
#import pysnooper
import os,re,sys,operator,math,heapq,string
#from collections import Counter,deque
#from operator import itemgetter
#from itertools import accumulate,combinations,groupby,combinations_with_replacement
from sys import stdin,setrecursionlimit
#from copy import deepcopy

setrecursionlimit(10**6)
input=stdin.readline

n,a,b=map(int,input().split())
x=[int(i) for i in input().split()]
ans=0
for i in range(1,n):
    now=x[i]-x[i-1]
    ans+=min(now*a,b)
    #print(ans,min(now*a,b))
print(ans)
```

### cluster 37: 0% of solutions | same approach? [ ]

`b:min c:for c:global c:maxmin c:nested_loop c:recursion f:functools.reduce m:fractions m:functools m:math m:operator`

```python
# s537244877
###### Importing Libraries ######
import math
import operator as op
from functools import reduce
from fractions import Fraction as frac
#################################
##### User defined function #####

############ NCR ###############
def ncr(n, r):
    r = min(r, n-r)
    numer = reduce(op.mul, range(n, n-r, -1), 1)
    denom = reduce(op.mul, range(1, r+1), 1)
    return numer / denom
    
############ READ ###############
def rd(p):
    if(p==0):
        return input()
    if(p==1):
        return int(input())
    if(p==2):
        return map(int,input().split())
    if(p==3):
        return list(map(int,input().split()))


############ DSU ###############
global par
# par=[-1 for i in range(100001)]
# t=rd(1)
def find(u):
    if(par[u]<0):
        return u
    else:
        return find(par[u])
def uni(x,y):
    u=find(x)
    v=find(y)
    if u==v:
        return
    if(par[u]<par[v]):
        par[u]+=par[v]
        par[v]=u
    else:    
        par[v]+=par[u]
        par[u]=v
################################        
        

t=1
for term in range(1,t+1):
    n,a,b=rd(2)
    X=rd(3)
    ans=0
    for i in range(1,n):
        ans+=min((X[i]-X[i-1])*a,b)
    print(ans)
```

### cluster 38: 0% of solutions | same approach? [ ]

`b:min c:for c:lambda c:maxmin m:bisect m:collections m:copy m:decimal m:fractions m:heapq m:itertools m:math m:numpy m:queue`

```python
# s197655194
import sys

# import re
import math
import collections
# import decimal
import bisect
import itertools
import fractions
# import functools
import copy
import heapq
import decimal
# import statistics
import queue
import numpy as np

sys.setrecursionlimit(10000001)
INF = 10 ** 16
MOD = 10 ** 9 + 7

ni = lambda: int(sys.stdin.readline())
ns = lambda: map(int, sys.stdin.readline().split())
na = lambda: list(map(int, sys.stdin.readline().split()))


# ===CODE===


def main():
    n, a, b = ns()
    x = na()

    ans = 0
    for i in range(1, n):
        tmp = x[i] - x[i - 1]
        ans += min(b, tmp * a)

    print(ans)


if __name__ == '__main__':
    main()
```

### cluster 39: 0% of solutions | same approach? [ ]

`b:min c:for c:lambda c:maxmin m:os`

```python
# s794288107
import sys, os

f = lambda:list(map(int,input().split()))
if 'local' in os.environ :
    sys.stdin = open('./input.txt', 'r')

def solve():
    n,a,b = f()
    x = f()
    dp = [0]*n
    for i in range(1,n):
        dp[i] = min(dp[i-1]+a * (x[i] - x[i-1]), dp[i-1]+b)
    
    print(dp[n-1])
    

solve()
```

### cluster 40: 0% of solutions | same approach? [ ]

`b:min c:for c:maxmin c:try m:typing`

```python
# s451818600
#!/usr/bin/env python3
import sys
try: from typing import Any, Union, List, Tuple, Dict
except ImportError: pass
def debug(*args): print(*args, file=sys.stderr)
def exit(): sys.exit(0)


N, A, B = map(int, input().split())
X = list(map(int, input().split()))


hirou = 0
for i in range(N-1):
    dist = X[i+1] - X[i]
    hirou +=  min(dist*A, B)


print(hirou)
```

### cluster 41: 0% of solutions | same approach? [ ]

`b:min c:for c:maxmin m:bisect m:collections m:copy m:heapq m:itertools m:math m:operator m:queue m:string m:time`

```python
# s520171835
from math import ceil,floor,factorial,gcd,sqrt,log2,cos,sin,tan,acos,asin,atan,degrees,radians,pi,inf
from itertools import accumulate,groupby,permutations,combinations,product,combinations_with_replacement
from collections import deque,defaultdict,Counter
from bisect import bisect_left,bisect_right
from operator import itemgetter
from heapq import heapify,heappop,heappush
from queue import Queue,LifoQueue,PriorityQueue
from copy import deepcopy
from time import time
import string
import sys
sys.setrecursionlimit(10 ** 7)
def input() : return sys.stdin.readline().strip()
def INT()   : return int(input())
def MAP()   : return map(int,input().split())
def LIST()  : return list(MAP())

n, a, b = MAP()
x = LIST()
ans = 0

for i in range(1, n):
    ans += min(( x[i] - x[i-1] ) * a, b )

print(ans)
```

### cluster 42: 1% of solutions | same approach? [ ]

`b:min c:maxmin c:while`

```python
# s167960437
import numpy as np
import sys

n, a, b = map(int, input().split())
x = list(map(int, input().split()))

if n == 2:
    print(min((x[1] - x[0]) * a, b))
    sys.exit()

left = 0
right = n - 1
curr = 0
cnt = 0
reverse = False


while left < right:
    if not reverse:
        if (x[curr + 1] - x[curr]) * a > (x[right] - x[right - 1]) * a + b:
            reverse = True
            cnt += b
            curr = right
            left += 1
        elif (x[curr + 1] - x[curr]) * a <= b:
            left += 1
            cnt += (x[curr + 1] - x[curr]) * a
            curr = left
        else:
            left += 1
            cnt += b
            curr = left
    else:
        if (x[curr] - x[curr - 1]) * a > (x[left + 1] - x[left]) * a + b:
            reverse = False
            cnt += b
            curr = left
            right -= 1
        elif (x[curr] - x[curr - 1]) * a <= b:
            right -= 1
            cnt += (x[curr] - x[curr - 1]) * a
            curr = right
        else:
            right -= 1
            cnt += b
            curr = right

print(cnt)
```

```python
# s951561919
N,A,B=map(int,input().split())
*X,=map(int,input().split())
i=1
ans=0
while i<N:
    ans+=min(B,A*(X[i]-X[i-1]))
    i+=1
print(ans)
```

### cluster 43: 0% of solutions | same approach? [ ]

`b:next c:comprehension c:for c:generator c:nested_loop`

```python
# s202474179
#!/usr/bin/env python3
import sys


def solve(N: int, A: int, B: int, X: "List[int]"):
    Sum = 0
    for n in range(1, N):
        walk_cost = (X[n] - X[n-1]) * A
        if walk_cost > B:
            Sum += B
        else:
            Sum += walk_cost
    print(Sum)

    return


# Generated by 1.1.6 https://github.com/kyuridenamida/atcoder-tools  (tips: You use the default template now. You can remove this line by using your custom template)
def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    A = int(next(tokens))  # type: int
    B = int(next(tokens))  # type: int
    X = [int(next(tokens)) for _ in range(N)]  # type: "List[int]"
    solve(N, A, B, X)

if __name__ == '__main__':
    main()
```

### cluster 44: 0% of solutions | same approach? [ ]

`b:repr b:sorted c:comprehension c:for c:sort f:functools.reduce f:sys.stderr.write m:functools m:operator`

```python
# s856958039
from sys import stderr
from functools import reduce
from operator import add
def f(): return [int(i) for i in input().split()]
def debug(*x): stderr.write(reduce(add,repr(x)).strip("()\',")+'\n')

n,a,b = f()
x = sorted(f())
ans = 0

for i in range(n-1):
    if (x[i+1] - x[i])*a > b:
        ans += b
    else:
        ans += (x[i+1]-x[i])*a

print(ans)
```

### cluster 45: 0% of solutions | same approach? [ ]

`b:sorted c:for c:sort m:collections m:itertools m:math`

```python
# s773827142
import sys,math,collections,itertools
input = sys.stdin.readline

N,A,B = list(map(int,input().split()))
X = sorted(list(map(int,input().split())))
cnt=0
for i in range(N-1):
    if (X[i+1]-X[i])*A >B:
        cnt+=B
    else:
        cnt +=A*(X[i+1]-X[i])
print(cnt)
```

### cluster 46: 0% of solutions | same approach? [ ]

`b:sum c:comprehension c:for`

```python
# s792823056
[n,a,b]=[int(i) for i in input().split()]
x=[int(i) for i in input().split()]
y=[]
for i in range(n-1):
 z=(x[i+1]-x[i])*a
 if z<b:
   y.append(z)
 else:
   y.append(b)
print(sum(y))
```

### cluster 47: 0% of solutions | same approach? [ ]

`b:sum c:comprehension c:ternary`

```python
# s027461491
def main():
    N, A, B = (int(i) for i in input().split())
    X = [int(i) for i in input().split()]
    diff = [(X[i+1] - X[i])*A if (X[i+1] - X[i])
            * A < B else B for i in range(N-1)]
    print(sum(diff))


if __name__ == '__main__':
    main()
```

### cluster 48: 0% of solutions | same approach? [ ]

`b:sum f:numpy.array f:numpy.diff m:numpy`

```python
# s223916814
import numpy
N, A, B = map(int, input().split())
X = numpy.array(list(map(int, input().split())))
D = numpy.diff(X) * A
D[D > B] = B
print(sum(D))
```

### cluster 49: 0% of solutions | same approach? [ ]

`b:sum f:numpy.diff f:numpy.minimum m:numpy`

```python
# s810974265
import numpy as np

n, a, b = map(int, input().split())
towns = list(map(int, input().split()))
print(sum(np.minimum(np.diff(towns) * a, b)))
```

### cluster 50: 0% of solutions | same approach? [ ]

`b:zip c:comprehension c:for c:slice f:functools.partial m:functools m:operator`

```python
# s214827433
import sys
sys.setrecursionlimit(10**7)
INF = 10 ** 18
MOD = 10 ** 9 + 7
from functools import partial, reduce
from operator import mul
prod = partial(reduce, mul)
def LI(): return [int(x) for x in sys.stdin.readline().split()]
def LI_(): return [int(x) - 1 for x in sys.stdin.readline().split()]
def LF(): return [float(x) for x in sys.stdin.readline().split()]
def LS(): return sys.stdin.readline().split()
def II(): return int(sys.stdin.readline())
def SI(): return input()

def main():
    N, A, B = LI()
    X = LI()
    ans = 0
    for x, y in zip(X, X[1:]):
        if (y - x) * A < B:
            ans += (y - x) * A
        else:
            ans += B
    return ans

print(main())
```

### cluster 51: 0% of solutions | same approach? [ ]

`c:bitwise c:comprehension c:for c:lambda`

```python
# s719035727
import sys

stdin = sys.stdin
inf = 1 << 60
mod = 1000000007

sys.setrecursionlimit(10 ** 7)

ni      = lambda: int(ns())
nin     = lambda y: [ni() for _ in range(y)]
na      = lambda: list(map(int, stdin.readline().split()))
nan     = lambda y: [na() for _ in range(y)]
nf      = lambda: float(ns())
nfn     = lambda y: [nf() for _ in range(y)]
nfa     = lambda: list(map(float, stdin.readline().split()))
nfan    = lambda y: [nfa() for _ in range(y)]
ns      = lambda: stdin.readline().rstrip()
nsn     = lambda y: [ns() for _ in range(y)]
ncl     = lambda y: [list(ns()) for _ in range(y)]
nas     = lambda: stdin.readline().split()

n, a, b = na()
x = na()

cur = x[0]
ans = 0
for i in range(1, n):
    ch_a = (x[i] - cur) * a
    ch_b = b
    if ch_a > ch_b:
        ans += ch_b
    else:
        ans += ch_a
    cur = x[i]

print(ans)
```

### cluster 52: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:ternary`

```python
# s525722321
def s0():return input()
def s1():return input().split()
def s2(n):return [input() for x in range(n)]
def s3(n):return [input().split() for _ in range(n)]
def s4(n):return [[x for x in s] for s in s2(n)]
def n0():return int(input())
def n1():return [int(x) for x in input().split()]
def n2(n):return [int(input()) for _ in range(n)]
def n3(n):return [[int(x) for x in input().split()] for _ in range(n)]
def t3(n):return [tuple(int(x) for x in input().split()) for _ in range(n)]
def p0(b,yes="Yes",no="No"): print(yes if b else no)
# from sys import setrecursionlimit
# setrecursionlimit(1000000)
# from collections import Counter,deque,defaultdict
# import itertools
# import math
# import networkx as nx
# from bisect import bisect_left,bisect_right
# from heapq import heapify,heappush,heappop

n,a,b=n1()
X=n1()

ans=0
for i in range(1,n):
    move=a*(X[i]-X[i-1])
    if move > b:
        ans+=b
    else:
        ans+=move
print(ans)
```

### cluster 53: 0% of solutions | same approach? [ ]

`c:comprehension c:for m:collections`

```python
# s478465807
import sys
from collections import Counter
sys.setrecursionlimit(10**7)
mo=10**9+7
n=10**5

n,a,b=map(int,input().split())
x=[int(i) for i in input().split()]
ans=0
pre=x[0]
for i in range(1,n):
    cur=x[i]
    if (cur-pre)*a>b:
        ans+=b
        
    else:
        ans+=(cur-pre)*a
    pre=cur
    
print(ans)
```

### cluster 54: 0% of solutions | same approach? [ ]

`c:dict c:for c:try c:while m:copy m:math`

```python
# s131107421
import copy
import sys
import math

def main():
	n,a,b = map(int,input().split())
	x = list(map(int,input().split()))
	ans = 0
	for i in range(1,n):
		renji = x[i] - x[i-1]
		if(renji * a > b):
			ans += b
		else:
			ans += renji * a
	print(ans)


def listtodict(a):
	b = {}
	for i in a:
		try:
			b[i] += 1
		except:
			b[i] = 1
	return b

def base_10_to_n(X, n):
	X_dumy = X
	out = ''
	while X_dumy>0:
		out = str(X_dumy%n)+out
		X_dumy = int(X_dumy/n)
	if(out == ''): return '0'
	return out

main()
```

### cluster 55: 0% of solutions | same approach? [ ]

`c:for c:lambda`

```python
# s997803397
ai = lambda: list(map(int, input().split()))

n,a,b = ai()
x = ai()

ans = 0
for i in range(n-1):
    if a*(x[i+1]-x[i]) > b:
        ans += b
    else:
        ans += a*(x[i+1]-x[i])
print(ans)
```

### cluster 56: 0% of solutions | same approach? [ ]

`c:for c:nested_loop c:try c:while`

```python
# s877331513
while True:
    try:
        n,a,b=map(int,input().split())
    except:
        break
    thelist=list(map(int,input().split()))
    t=b//a
    sum=0
    for i in range(1,n):
        tt=thelist[i]-thelist[i-1]
        if tt>t:
            sum+=b
        else:
            sum+=a*tt
    print(sum)
```

### cluster 57: 0% of solutions | same approach? [ ]

`c:for c:ternary`

```python
# s879571823
N,A,B=map(int, input().split())
X=list(map(int, input().split()))

ans = 0
for i in range(N-1):
    d = X[i+1]-X[i]
    ans += B if A*d>B else A*d
print(ans)
```

### cluster 58: 0% of solutions | same approach? [ ]

`c:for f:numpy.diff m:numpy`

```python
# s734902429
import sys
import numpy as np
input = sys.stdin.readline


def log(*args):
    print(*args, file=sys.stderr)


def main():
    n, a, b = map(int, input().rstrip().split())
    x = list(map(int, input().rstrip().split()))
    ans = 0
    for diff in np.diff(x):
        if diff * a < b:
            ans += diff * a
        else:
            ans += b
    print(ans)


if __name__ == '__main__':
    main()
```

### cluster 59: 0% of solutions | same approach? [ ]

`c:for m:collections m:copy m:heapq m:itertools m:math m:operator m:os m:re m:string`

```python
# s696393244
import sys, re, os
from collections import deque, defaultdict, Counter
from math import ceil, sqrt, hypot, factorial, pi, sin, cos, radians
from itertools import permutations, combinations, product, accumulate
from operator import itemgetter, mul
from copy import deepcopy
from string import ascii_lowercase, ascii_uppercase, digits
from heapq import heapify, heappop, heappush
 
def input(): return sys.stdin.readline().strip()
def INT(): return int(input())
def MAP(): return map(int, input().split())
def S_MAP(): return map(str, input().split())
def LIST(): return list(map(int, input().split()))
def S_LIST(): return list(map(str, input().split()))
 
sys.setrecursionlimit(10 ** 9)
INF = float('inf')
mod = 10 ** 9 + 7

N, A, B = MAP()
X = LIST()
ans = 0
for i in range(N-1):
    gap = X[i+1] - X[i]
    hA = gap * A
    if hA < B:
        ans += hA
    else:
        ans += B
print(ans)
```

### cluster 60: 0% of solutions | same approach? [ ]

`c:for m:collections m:math`

```python
# s915565734
#import sys
#import numpy as np
import math
#import itertools
#from fractions import Fraction
#import itertools
from collections import deque
from collections import Counter
#import heapq
#from fractions  import gcd
#input=sys.stdin.readline
#import bisect
n,a,b=map(int,input().split())
x=list(map(int,input().split()))
d=[0]*n
for i in range(1,n):
  d[i]=x[i]-x[i-1]
ans=0
for i in range(1,n):
  if a*d[i]>b:
    ans+=b
  else:
    ans+=a*d[i]
print(ans)
```

### cluster 61: 0% of solutions | same approach? [ ]

`c:for m:math m:numpy`

```python
# s518906846
from math import *
import numpy as np

N,A,B=map(int,input().split())
X=list(map(int,input().split()))

t=0
for i in range(1,N):
	if (X[i]-X[i-1])*A<=B: t+=(X[i]-X[i-1])*A
	else: t+=B

print(t)
```

### cluster 62: 0% of solutions | same approach? [ ]

`c:for m:os`

```python
# s455057165
import sys
import os
N,A,B = map(int,input().split())
X = list(map(int,input().split()))
tired = 0
cur = X[0]
for x in X:
    if A*(x - cur) <= B:
        tired += A*(x - cur)
    else:
        tired += B
    cur = x
print(tired)
```

## p03268 (297 solutions, 55 clusters)

### cluster 0: 51% of solutions | same approach? [ ]

``

```python
# s800717969
n,k=list(map(int,input().split()))
r=0
r+=(n//k)**3
if k%2==0:
  r+=((n+k//2)//k)**3
print(r)
```

```python
# s851682209
n,k=map(int,input().split())
if k%2==0:
    x=(n+k/2)//k
    y=n//k
    print(int(x**3+y**3))
else:
    x=n//k
    print(int(x**3))
```

### cluster 1: 18% of solutions | same approach? [ ]

`c:for`

```python
# s753438630
N,K = map(int,input() .split(" "))
cnt =  0

if K % 2 == 0:
    cnt2 = 0
    for i in range(1,N+1):
        if i % (K//2) == 0:
            cnt += 1
        if i % (K) == 0:
            cnt2 += 1
    cnt -= cnt2

    print((cnt**3)+(cnt2**3))

else:
    for i in range(1,N+1):
        if i % (K) == 0:
            cnt += 1

    print(cnt**3)
```

```python
# s408552592
# 2019/09/10
# かんにんぐ

n,k=map(int,input().split())
cnt=0
num=[0]*(k+1)
for i in range(1,n+1):
    num[i%k]+=1

for a in range(k):
    b=(k-a)%k
    c=(k-a)%k
    if (b+c)%k:continue
    cnt+=num[a]*num[b]*num[c]
    
print(cnt)
```

### cluster 2: 3% of solutions | same approach? [ ]

`c:comprehension`

```python
# s287961492
def main():
    n,k = tuple([int(t)for t in input().split()])

    if k%2==0:
        t = n//k#kの倍数
        s = n//(k//2)-t#k//2の倍数でkの倍数でない数
        ans = t**3+s**3
        print(ans)
    else:
        ans = (n//k)**3
        print(ans)

if __name__ == "__main__":
    main()
```

```python
# s689326523
N,K = [int(x) for x in input().split()]
num0 = 0
num1 = 0
if(K%2 == 0):
    num1 = int(N/K)
    num0 = int(N/K*2)-num1
else:
    num1 = int(N/K)
print(num1**3+num0**3)
```

### cluster 3: 2% of solutions | same approach? [ ]

`c:while`

```python
# s723211580
n, k = list(map(int, input().split()))
count = 0
i = 1
zero = 0
rem = 0
if k % 2 == 0:
    while i <= n:
        if i % k == 0:
            zero += 1
        elif i % int(k/2) == 0:
            rem += 1
        i += 1
    print(zero ** 3 + rem ** 3)
else:
    while i <= n :
        if i % k == 0:
            count += 1
        i += 1
    print(count ** 3)
```

```python
# s614887385
N, K = map(int,input().split())
# N以下の正の整数
# Kの倍数
# a+b, b+c, c+a a < b < c
# a, b, c すべてのmodが 0 or K/2 (n=1,2,3,...) となる必要がある

# Kで割った余りが0 or K/2(偶数の時)以外ムリでは？
# Kで割った余りが0の時
ans = 0
cnt = N//K
ans += cnt ** 3
# Kで割った余りがK/2の時(偶数のみ)
if K % 2 == 0:
    n = 0
    cnt = 0
    while (n + 1/2) * K <= N:
        cnt += 1
        n += 1
    ans += cnt ** 3
print(ans)
```

### cluster 4: 2% of solutions | same approach? [ ]

`b:pow`

```python
# s201407759
a,b = map(int,input().split())

if b%2 != 0:
  print(pow(a//b,3))
else:
  print(pow(a//b,3)+pow(((a+b//2)//b),3))
```

```python
# s526266298
n, k = map(int, input().split())

ans = pow(n // k, 3)
if k % 2 == 0:
    ans += pow(n // k + (n % k >= k // 2), 3)
print(ans)
```

### cluster 5: 2% of solutions | same approach? [ ]

`c:bitwise`

```python
# s826069547
n, k = map(int, input().split())
res = (n // k) ** 3
if not k & 1:
    res += (2 * n // k - n // k) ** 3
print(res)
```

```python
# s557934097
def main():
    N, K = map(int, input().split())

    if K&1: # Kが奇数
        tmp = N//K
        print(tmp**3)
    else:   # Kが偶数
        tmp = N//K
        tmp2 = tmp
        if N%K >= K//2:
            tmp2 += 1
        print(tmp**3 + tmp2**3)

if __name__ == "__main__":
    main()
```

### cluster 6: 2% of solutions | same approach? [ ]

`c:comprehension c:for`

```python
# s066974094
[n,k] = [int(i) for i in input().split()]

if k % 2 == 0:
    mod = k // 2
    count_mod = 0
    count = 0
    for i in range(1,n+1):
        if i % k == 0:
            count += 1
            #print("zero",i)
        elif i % k == mod:
            count_mod += 1
            #print("mod",i)
    #print(count,count_mod)
    print(count**3 + count_mod ** 3)
else:
    count = 0
    for i in range(1,n+1):
        if i % k == 0:
            count += 1
    print(count ** 3)
```

```python
# s645158608
N, K = [int(v) for v in input().split()]

kcnt = [0] * K

for i in range(1, N + 1):
    kcnt[i % K] += 1

ans = 0
for a in range(1, K + 1):  # aを固定
    b = K - (a % K)
    c = K - (a % K)
    if (a + b) % K == 0 and (a + c) % K == 0 and (b + c) % K == 0:
        ans += kcnt[a%K] * kcnt[b%K] * kcnt[c%K]

print(ans)
```

### cluster 7: 2% of solutions | same approach? [ ]

`c:ternary`

```python
# s810215894
n,k=map(int,input().split())
nki=n//k
ngu=(n*2)//k-nki
print(nki**3 if k%2 else nki**3+ngu**3)
```

```python
# s152471969
n, k = list(map(int, input().split()))
if k%2 == 0:
    a = n//k
    b = a+1 if n%k >= k//2 else a
    print(a**3+b**3)
else:
    a = n//k
    print(a**3)
```

### cluster 8: 1% of solutions | same approach? [ ]

`b:pow c:for`

```python
# s827639283
N, K = map(int,input().split())

ans = 0
cnt = 0
for i in range(K, N+1, K):
    cnt += 1
ans += pow(cnt, 3)

if K % 2 == 0:
    cnt = 0
    for i in range(K//2, N+1, K):
        cnt += 1
    ans += pow(cnt, 3)
print(ans)
```

```python
# s217084158
N, K = map(int, input().split())
mod_0 = 0
mod_K2 = 0
for i in range(1, N+1):
  if i % K == 0:
    mod_0 += 1
  elif i % K == K/2:
    mod_K2 += 1

ans = pow(mod_0, 3) + pow(mod_K2, 3)
print(ans)
```

### cluster 9: 1% of solutions | same approach? [ ]

`c:for c:ternary`

```python
# s362463663
N, K = map(int, input().split())

if K == 1:
    print(N**3)
    exit()

ans = 0
for k in range(K):
    if (k * 2) % K != 0:
        continue
    M = (N // K) - (1 if k == 0 else 0)
    if N % K >= k:
        M += 1
    ans += M**3
print(ans)
```

```python
# s299548545
n,k=map(int,input().split())

a=0
b=0
for i in range(1,n+1):
    if i%k==0:
        a+=1
    elif i%k==(k//2):
        b+=1
print(a*a*a if k%2==1 else a*a*a+b*b*b)
```

### cluster 10: 1% of solutions | same approach? [ ]

`a:add b:set c:for c:set`

```python
# s966822786
N,K = map(int,input().split())
N = N+1
setK = set()
setK2 = set()
for i in range(1,N):
    if i%K == 0:
        setK.add(i)
    elif K%2 == 0 and i%K == K/2:
        setK2.add(i)
        
ans = (len(setK)) ** 3 + (len(setK2)) ** 3
print(ans)
```

```python
# s567712412
N, K = map(int, (input().split()))
ans_zero = set()
ans_notzero = set()
for i in range(1, N+1):
    if i % K == 0:
        ans_zero.add(i)

    elif i % K == K / 2:
        ans_notzero.add(i)

print(len(ans_zero) ** 3 + len(ans_notzero) ** 3)
```

### cluster 11: 1% of solutions | same approach? [ ]

`b:max c:maxmin`

```python
# s051912628
n, k = map(int, input().split())

ans = 0
if k % 2 == 0:
    a = ((n+k//2)//k)
    ans += max(0, a*(a-1)*(a-2))
    ans += a*(a-1)*3
    ans += a

a = n//k
ans += max(0, a*(a-1)*(a-2))
ans += a*(a-1)*3
ans += a


print(ans)
```

```python
# s929271404
N, K = map(int, input().split())

if K%2 == 1:
    print((N//K)**3)
else:
    print((N//K)**3 + max(0, ((N+K//2)//K))**3)
```

### cluster 12: 1% of solutions | same approach? [ ]

`c:bitwise c:ternary`

```python
# s487048411
N,K=map(int,input().split())

#a%K=A, b%K=B, c%K=C としたとき,
#A=B=C=0 か、
#A=B=C=K/2 (Kは偶数) のどちらが成り立つ

#N以下のKの倍数の数
kt=N//K

#A=B=C=0を満たす組の数
z=kt*kt*kt

#A=B=C=K/2 (Kは偶数) を満たす組の数
o=0
if K&1==0:
    an=kt+(1 if N%K>=K/2 else 0)
    o=an**3

print(z+o)
```

```python
# s134692836
n,k=map(int,input().split())
print((n//k)*(n//k)*(n//k) if k&1 else (n//k)*(n//k)*(n//k)+((n-k//2)//k+1)*((n-k//2)//k+1)*((n-k//2)//k+1))
```

### cluster 13: 1% of solutions | same approach? [ ]

`c:for m:math`

```python
# s221572391
import math
N, K = map(int,input().split())
ans = 0
ans += (N//K)**3

if K%2 == 0:
    cnt = 0
    for i in range(1,N+1):
        if i%K == int(K/2):
            cnt += 1
    ans += cnt**3
    #ans += (math.ceil(N/K))**3
print(ans)
```

```python
# s102574980
import math
N,K = list(map(int,input().split(" ")))
nums = (K) * [0]
for i in range(1,N+1):
    nums[i%K] += 1
ans = 0
for a in range(K):
    b = (K-a) % K 
    c = (K-a) % K
    if (2 * K - 2 * a) % K != 0:
        continue
    # print("a,b,c = ",a,b,c)
    # print("nums:",nums)
    ans += nums[a] * nums[b] * nums[c]

print(ans)
```

### cluster 14: 1% of solutions | same approach? [ ]

`f:math.floor m:math`

```python
# s737069921
import math
N,K=map(int,input().split())
tmp=(math.floor(N/K))
tmp2=(math.floor(2*N/K))
if K%2 != 0:
    print(tmp*tmp*tmp)
else:
    print((tmp2-tmp)*(tmp2-tmp)*(tmp2-tmp)+tmp*tmp*tmp)
```

```python
# s560768195
import sys
input = sys.stdin.readline
import math


def read():
    N, K = map(int, input().strip().split())
    return N, K


def solve(N, K):
    # Kの倍数の数
    nk = math.floor(N / K)
    if K % 2 == 1:
        return nk ** 3
    else:
        nhk = math.floor(N / (K//2))
        return nk ** 3 + (nhk - nk) ** 3


if __name__ == '__main__':
    inputs = read()
    outputs = solve(*inputs)
    if outputs is not None:
        print("%s" % str(outputs))
```

### cluster 15: 0% of solutions | same approach? [ ]

`a:count c:comprehension c:for`

```python
# s516656863
n,k = map(int, input().split())
a = [i%k for i in range(1,n+1)]
c = 0
for i in range(k):
  if (2*i) % k == 0:
  	c += a.count(i)**3
print(c)
```

### cluster 16: 0% of solutions | same approach? [ ]

`a:gcd a:map_int a:roundUp a:string b:sum c:bitwise c:class c:comprehension c:for c:recursion c:while f:heapq.heapify f:heapq.heappop f:heapq.heappush m:_collections m:bisect m:collections m:functools m:heapq m:itertools m:math m:os m:queue m:re m:string`

```python
# s559475097
# -*- coding: utf-8 -*-
import sys
import math
import os
import itertools
import string
import heapq
import _collections
from collections import Counter
from collections import defaultdict
from functools import lru_cache
import bisect
import re
import queue


class Scanner():
    @staticmethod
    def int():
        return int(sys.stdin.readline().rstrip())

    @staticmethod
    def string():
        return sys.stdin.readline().rstrip()

    @staticmethod
    def map_int():
        return [int(x) for x in Scanner.string().split()]

    @staticmethod
    def string_list(n):
        return [input() for i in range(n)]

    @staticmethod
    def int_list_list(n):
        return [Scanner.map_int() for i in range(n)]

    @staticmethod
    def int_cols_list(n):
        return [int(input()) for i in range(n)]


class Math():
    @staticmethod
    def gcd(a, b):
        if b == 0:
            return a
        return Math.gcd(b, a % b)

    @staticmethod
    def lcm(a, b):
        return (a * b) // Math.gcd(a, b)

    @staticmethod
    def roundUp(a, b):
        return -(-a // b)

    @staticmethod
    def toUpperMultiple(a, x):
        return Math.roundUp(a, x) * x

    @staticmethod
    def toLowerMultiple(a, x):
        return (a // x) * x

    @staticmethod
    def nearPow2(n):
        if n <= 0:
            return 0
        if n & (n - 1) == 0:
            return n
        ret = 1
        while(n > 0):
            ret <<= 1
            n >>= 1
        return ret

    @staticmethod
    def sign(n):
        if n == 0:
            return 0
        if n < 0:
            return -1
        return 1

    @staticmethod
    def isPrime(n):
        if n < 2:
            return False
        if n == 2:
            return True
        if n % 2 == 0:
            return False
        d = int(n ** 0.5) + 1
        for i in range(3, d + 1, 2):
            if n % i == 0:
                return False
        return True


class PriorityQueue:
    def __init__(self, l=[]):
        self.__q = l
        heapq.heapify(self.__q)
        return

    def push(self, n):
        heapq.heappush(self.__q, n)
        return

    def pop(self):
        return heapq.heappop(self.__q)


MOD = int(1e09) + 7
INF = int(1e15)


def calc(N):
    return sum(int(x) for x in str(N))


def main():
    # sys.stdin = open("sample.txt")
    N, K = Scanner.map_int()
    if K % 2 == 0:
        c1, c2 = 0, 0
        for i in range(1, N+1):
            if i % K == 0:
                c1 += 1
            if i % K == K // 2:
                c2 += 1
        print(c1 ** 3 + c2 ** 3)
    else:
        print((N // K) ** 3)
    return


if __name__ == "__main__":
    main()
```

### cluster 17: 0% of solutions | same approach? [ ]

`a:items c:dict c:for f:collections.defaultdict m:collections`

```python
# s302007121
from collections import defaultdict
n, k = map(int, input().split())
rec = defaultdict(int)
num = 0
for i in range(1, n + 1):
    if (2 * i) % k == 0:
        num += 1
    rec[i % k] += 1

for i, v in rec.items():
    if (2 * i) % k == 0:
        if v >= 1:
            num += v * (v - 1) * 3
        if v >= 2:
            num += v * (v - 1) * (v - 2)

print(num)
```

### cluster 18: 0% of solutions | same approach? [ ]

`a:update c:dict c:for f:collections.Counter m:collections`

```python
# s991255906
#!/usr/bin/env python3
import collections as cl
import sys


def II():
    return int(sys.stdin.readline())


def MI():
    return map(int, sys.stdin.readline().split())


def LI():
    return list(map(int, sys.stdin.readline().split()))


def main():
    N, K = MI()

    counter = cl.Counter()

    for i in range(1, N + 1):
        amari = i % K
        counter.update({amari: 1})

    pairs = []

    for i in range(K):
        if (i * 2) % K == 0:
            pairs.append(i)

    ans = 0

    for pair in pairs:
        count = counter[pair]
        ans += count ** 3

    print(ans)


main()
```

### cluster 19: 0% of solutions | same approach? [ ]

`a:values c:dict c:for f:collections.defaultdict m:collections`

```python
# s702199840
from collections import defaultdict

n, k = map(int, input().split())

cand_dict = defaultdict(list)
for i in range(1, n + 1):
    if ((i % k) * 2) % k == 0:
        cand_dict[i % k].append(i)

ans = 0
for i in cand_dict.values():
    ans += len(i) ** 3
print(ans)
```

### cluster 20: 0% of solutions | same approach? [ ]

`b:chr b:ord b:pow c:comprehension c:for c:slice f:itertools.accumulate m:bisect m:collections m:copy m:functools m:heapq m:itertools m:math`

```python
# s216628515
import bisect, copy, heapq, math, sys
from collections import *
from functools import lru_cache
from itertools import accumulate, combinations, permutations, product
def input():
    return sys.stdin.readline()[:-1]
def ruiseki(lst):
    return [0]+list(accumulate(lst))
def celi(a,b):
    return -(-a//b)
sys.setrecursionlimit(5000000)
mod=pow(10,9)+7
al=[chr(ord('a') + i) for i in range(26)]
direction=[[1,0],[0,1],[-1,0],[0,-1]]

n,k=map(int,input().split())
amari=[0]*k
for i in range(n):
    i+=1
    amari[i%k]+=1
# print(amari)

ans=0
for i in range(n):
    i+=1
    am=i%k
    nokori=(k-am)%k
    # print(am,nokori)
    if nokori*2%k==0:
        ans+=amari[nokori]**2
print(ans)
```

### cluster 21: 0% of solutions | same approach? [ ]

`b:chr b:ord c:comprehension c:dict c:for f:collections.defaultdict f:time.time m:bisect m:collections m:heapq m:itertools m:math m:string m:time`

```python
# s510813554
from heapq import heappush, heappop, heapify
from collections import deque, defaultdict, Counter
import itertools
from itertools import permutations, combinations, accumulate
import sys
import bisect
import string
import math
import time


def I(): return int(input())


def S(): return input()


def MI(): return map(int, input().split())


def MS(): return map(str, input().split())


def LI(): return [int(i) for i in input().split()]


def LI_(): return [int(i)-1 for i in input().split()]


def StoI(): return [ord(i)-97 for i in input()]


def ItoS(nn): return chr(nn+97)


def input(): return sys.stdin.readline().rstrip()


def show(*inp, end='\n'):
    if show_flg:
        print(*inp, end=end)


def print_matrix(mat):
    for i in range(len(mat)):
        print(*mat[i])


yn = {False: 'No', True: 'Yes'}
YN = {False: 'NO', True: 'YES'}
MOD = 10**9+7
inf = float('inf')
IINF = 10**10
l_alp = string.ascii_lowercase
u_alp = string.ascii_uppercase
ts = time.time()
sys.setrecursionlimit(10**6)
nums = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10']

show_flg = False
# show_flg = True


def main():
    N, K = MI()
    a = []
    cur = K
    half = []
    zero = []

    dic = defaultdict(int)

    for i in range(1, N+1):
        if K % 2 == 1 and i % K == 0:
            zero.append(i)
        if K % 2 == 0 and i % K == K//2:
            half.append(i)
        if K % 2 == 0 and i % K == 0:
            zero.append(i)

    a = len(zero)
    b = len(half)

    print(a ** 3 + b ** 3)


if __name__ == '__main__':
    main()
```

### cluster 22: 0% of solutions | same approach? [ ]

`b:divmod c:comprehension`

```python
# s967659681
N,K=[int(x) for x in input().split()]
if K%2:
  mod0=N//K
  print(mod0**3)
else:
  mod0,MODN=divmod(N,K)
  if MODN>=K//2:
    print(mod0**3+(mod0+1)**3)
  else:
    print((mod0**3)*2)
```

### cluster 23: 0% of solutions | same approach? [ ]

`b:min b:next c:bitwise c:comprehension c:for c:generator c:maxmin c:nested_loop`

```python
# s228816000
#!/usr/bin/env python3
import sys
INF = float("inf")


def cmb(n, r):
    r = min(r, n-r)
    if r == 0:
        return 1
    if r == 1:
        return n

    numer = [n - r + k + 1 for k in range(r)]
    denom = [k + 1 for k in range(r)]

    for p in range(2, r+1):
        pivot = denom[p - 1]
        if pivot > 1:
            offset = (n - r) % p
            for k in range(p-1, r, p):
                numer[k - offset] /= pivot
                denom[k] /= pivot

    result = 1
    for k in range(r):
        if numer[k] > 1:
            result *= int(numer[k])

    return result


def solve(N: int, K: int):

    # N以下のKの倍数の個数
    ans = (N//K)**3
    # print(ans)

    if K & 1 == 0:
        # 偶数ならK//2の倍数であってKの倍数でないものの組み合わせも必要
        ans += (N//(K//2) - N//K)**3

    print(ans)
    return


def main():

    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))  # type: int
    K = int(next(tokens))  # type: int
    solve(N, K)


if __name__ == '__main__':
    main()
```

### cluster 24: 0% of solutions | same approach? [ ]

`b:min c:for c:maxmin f:functools.reduce m:functools m:operator`

```python
# s672687208
N,K=map(int, input().split())
#1~NのKで割ったあまり
ks=0
k2s=0
for i in range(1,N+1):
    if K%2==0:
        if i%K==0:
            ks+=1
        elif i%(K//2)==0:
            k2s+=1
    else:
        if i%K==0:
            ks+=1
from operator import mul
from functools import reduce

def cmb(n,r):
    r = min(n-r,r)
    if r == 0: return 1
    over = reduce(mul, range(n, n - r, -1))
    under = reduce(mul, range(1,r + 1))
    return over // under


ans=0
if ks>=1:
    ans+=cmb(ks,1)
if ks>=2:
    ans+=cmb(ks,2)*6
if ks>=3:
    ans+=cmb(ks,3)*6
#print(ks,k2s)
if k2s>=1:
    ans+=cmb(k2s,1)
if k2s>=2:
    ans+=cmb(k2s,2)*6
if k2s>=3:
    ans+=cmb(k2s,3)*6
print(ans)
```

### cluster 25: 0% of solutions | same approach? [ ]

`b:next b:pow c:for c:generator c:nested_loop c:ternary`

```python
# s735391372
#!/usr/bin/env python3
import sys

def solve_even(N: int, K: int):
    return pow((N - (K//2)) // K + 1, 3) + pow((N - K) // K + 1, 3)

def solve(N: int, K: int):
    return pow(N // K, 3) if K % 2 else solve_even(N, K)

def main():
    def iterate_tokens():
        for line in sys.stdin:
            for word in line.split():
                yield word
    tokens = iterate_tokens()
    N = int(next(tokens))
    K = int(next(tokens))
    print(solve(N, K))

if __name__ == '__main__':
    main()
```

### cluster 26: 0% of solutions | same approach? [ ]

`b:pow b:sum c:comprehension`

```python
# s179092575
n, k = map(int, input().split())
N = [i%k for i in range(1,n+1)]
if k%2==0:
    print(pow(sum([1 for i in N if i==0]), 3)+pow(sum([1 for i in N if i==k//2]),3))
else:
    print(pow(sum([1 for i in N if i==0]), 3))
```

### cluster 27: 0% of solutions | same approach? [ ]

`b:sum c:comprehension c:for`

```python
# s658036800
N,K = [ int(it) for it in input().split() ]

li=[0]*K
for i in range(1,N+1):
  if (i*2)%K==0:
    li[i%K]+=1
print ( sum( [ v**3 for v in li ] ) )
```

### cluster 28: 0% of solutions | same approach? [ ]

`b:zip c:comprehension c:slice f:math.ceil f:math.floor m:itertools m:math`

```python
# s894894316
import sys, math
from itertools import combinations
sys.setrecursionlimit(500000)
MOD = 10**9+7

def input():
    return sys.stdin.readline()[:-1]

def mi():
    return map(int, input().split())

def ii():
    return int(input())

def i2(n):
    tmp = [list(mi()) for i in range(n)]
    return [list(i) for i in zip(*tmp)]

def main():
    N, K = mi()
    if K%2==1:
        print((N//K)**3)
    else:
        print((math.floor((N//(K//2))/2))**3+(math.ceil((N//(K//2))/2))**3)

if __name__ == '__main__':
    main()
```

### cluster 29: 0% of solutions | same approach? [ ]

`c:comprehension c:dict c:for f:collections.defaultdict m:collections`

```python
# s522291058
from collections import defaultdict
def main():
    n,k = [int(i) for i in input().split()]
    group = defaultdict(list)
    ans = 0
    for i in range(1,n+1):
        group[i%k].append(i)
    ans += len(group[0])**3
    if k%2==0:
        ans += len(group[k//2])**3
    print(ans)


if __name__ == '__main__':
    main()
```

### cluster 30: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:lambda f:math.gcd f:os.getenv m:bisect m:collections m:decimal m:heapq m:itertools m:math m:os m:queue m:scipy`

```python
# s362575540
import sys, os, math, bisect, itertools, collections, heapq, queue
from scipy.sparse.csgraph import csgraph_from_dense, floyd_warshall
from decimal import Decimal
from collections import defaultdict

# import fractions

sys.setrecursionlimit(10000000)

ii = lambda: int(sys.stdin.buffer.readline().rstrip())
il = lambda: list(map(int, sys.stdin.buffer.readline().split()))
fl = lambda: list(map(float, sys.stdin.buffer.readline().split()))
iln = lambda n: [int(sys.stdin.buffer.readline().rstrip()) for _ in range(n)]

iss = lambda: sys.stdin.buffer.readline().decode().rstrip()
sl = lambda: list(map(str, sys.stdin.buffer.readline().decode().split()))
isn = lambda n: [sys.stdin.buffer.readline().decode().rstrip() for _ in range(n)]

lcm = lambda x, y: (x * y) // math.gcd(x, y)
# lcm = lambda x, y: (x * y) // fractions.gcd(x, y)

MOD = 10 ** 9 + 7
MAX = float('inf')


def main():
    if os.getenv("LOCAL"):
        sys.stdin = open("input.txt", "r")

    N, K = il()
    pi = 0
    for n in range(1, N + 1):
        if n % K == 0:
            pi += 1

    hf = 0
    for n in range(1, N + 1):
        if n % K == K // 2:
            hf += 1

    ret = pi ** 3
    if K % 2 == 0:
        ret += hf ** 3
    print(ret)


if __name__ == '__main__':
    main()
```

### cluster 31: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:ternary m:itertools`

```python
# s652673772
import sys
import itertools
input = sys.stdin.readline


def read_values():
    return map(int, input().split())


def read_list():
    return list(read_values())


def read_lists(N):
    return [read_list() for n in range(N)]


def main():
    N, K = read_values()
    res = 0
    P = K // 2 if K % 2 == 0 else K
    for a in range(P, N + 1, P):
        k = a // K + 1
        l = (N + a) // K
        res += (l - k + 1) ** 2

    print(res)


if __name__ == "__main__":
    main()
```

### cluster 32: 0% of solutions | same approach? [ ]

`c:comprehension c:for m:bisect m:math m:queue`

```python
# s465472402
import sys
import math  # noqa
import bisect  # noqa
import queue  # noqa


def input():
    return sys.stdin.readline().rstrip()


def main():
    N, K = map(int, input().split())

    num = [0 for _ in range(K)]
    for i in range(1, N + 1):
        num[i % K] += 1

    res = 0
    for a in range(0, K):
        b = (K - a) % K
        c = (K - a) % K
        if (b + c) % K != 0:
            continue
        res += num[a] * num[b] * num[c]

    print(res)


if __name__ == '__main__':
    main()
```

### cluster 33: 0% of solutions | same approach? [ ]

`c:comprehension f:math.pow m:math`

```python
# s250737286
import math


def main():
    N, K = [int(a) for a in input().split()]

    b = int(math.pow(N // K, 3))

    if K % 2 != 0:
        print(b)
        return

    b2 = math.pow(((N - K // 2) // K) + 1, 3)
    print(int(b + b2))


if __name__ == '__main__':
    main()
```

### cluster 34: 0% of solutions | same approach? [ ]

`c:comprehension m:array m:bisect m:collections m:copy m:fractions m:functools m:heapq m:itertools m:math m:random m:re m:string m:time`

```python
# s359116167
import math,string,itertools,fractions,heapq,collections,re,array,bisect,sys,random,time,copy,functools

sys.setrecursionlimit(10**7)
inf = 10**20
eps = 1.0 / 10**13
mod = 10**9+7
dd = [(-1,0),(0,1),(1,0),(0,-1)]
ddn = [(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1)]

def LI(): return [int(x) for x in sys.stdin.readline().split()]
def LI_(): return [int(x)-1 for x in sys.stdin.readline().split()]
def LF(): return [float(x) for x in sys.stdin.readline().split()]
def LS(): return sys.stdin.readline().split()
def I(): return int(sys.stdin.readline())
def F(): return float(sys.stdin.readline())
def S(): return input()
def pf(s): return print(s, flush=True)


def main():
    n,k = LI()
    t = n // k
    r = t ** 3
    if k % 2 == 0:
        k //= 2
        tt = n // k
        if tt % 2 == 1:
            r += (tt//2+1) ** 3
        else:
            r += (tt//2) ** 3

    return r


print(main())
```

### cluster 35: 0% of solutions | same approach? [ ]

`c:comprehension m:bisect m:collections m:fractions m:heapq m:itertools m:math m:pprint`

```python
# s137936223
from collections import Counter,defaultdict,deque
from heapq import heappop,heappush,heapify
import sys,bisect,math,itertools,fractions,pprint
sys.setrecursionlimit(10**8)
mod = 10**9+7
mod2 = 998244353
INF = float('inf')
def inp(): return int(sys.stdin.readline())
def inpl(): return list(map(int, sys.stdin.readline().split()))
def inpln(n): return list(int(sys.stdin.readline()) for i in range(n))

n,k = inpl()
c = (n//k) ** 3
if k%2 == 0:
    c += ((n-(k//2))//k+1) ** 3
print(c)
```

### cluster 36: 0% of solutions | same approach? [ ]

`c:comprehension m:bisect m:collections m:functools m:itertools`

```python
# s972850733
from sys import exit, setrecursionlimit, stderr
from functools import reduce
from itertools import *
from collections import defaultdict
from bisect import bisect

def read():
  return int(input())

def reads():
  return [int(x) for x in input().split()]

N, K = reads()
# a == b == c == 0 (mod K)
ans = (N // K) ** 3

if K % 2 == 0:
  # a == b == c == K/2 mod K
  ans += ((N + (K//2)) // K) ** 3

print(ans)
```

### cluster 37: 0% of solutions | same approach? [ ]

`c:for f:math.ceil f:math.floor m:math`

```python
# s882768481
from math import floor
from math import ceil

N, K = map(int, input().split())
ans = 0
for i in range(1, N+1):
    if (i*2) % K == 0:
        m = floor((N+i)/K) - ceil((1+i)/K) + 1
        n = floor((N-i)/K) - ceil((1-i)/K) + 1
        ans += m*n
print(ans)
```

### cluster 38: 0% of solutions | same approach? [ ]

`c:for f:math.floor f:math.pow m:math`

```python
# s661464758
import math

nk = input().split()
n = int(nk[0])
k = int(nk[1])
res = 0

if k % 2 == 1:
    # a b c equiv 0 mod k
    res = int(math.pow(math.floor(n / k), 3))
else:
    mk0 = 0
    mkk2 = 0
    for i in range(1, n+1):
        if i % k == 0:
            mk0 += 1
        if i % k == (k / 2):
            mkk2 += 1
    res = int(math.pow(mk0, 3) + math.pow(mkk2, 3))

print(res)
```

### cluster 39: 0% of solutions | same approach? [ ]

`c:for f:math.floor f:time.time m:bisect m:collections m:decimal m:functools m:heapq m:itertools m:math m:operator m:random m:time`

```python
# s962833247
# -*- coding: utf-8 -*-
import bisect
import heapq
import math
import random
import sys
from collections import Counter, defaultdict, deque
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal
from functools import lru_cache, reduce
from itertools import combinations, combinations_with_replacement, product, permutations
from operator import add, mul, sub

sys.setrecursionlimit(10000)


def read_int():
    return int(input())


def read_int_n():
    return list(map(int, input().split()))


def read_float():
    return float(input())


def read_float_n():
    return list(map(float, input().split()))


def read_str():
    return input().strip()


def read_str_n():
    return list(map(str, input().split()))


def error_print(*args):
    print(*args, file=sys.stderr)


def mt(f):
    import time

    def wrap(*args, **kwargs):
        s = time.time()
        ret = f(*args, **kwargs)
        e = time.time()

        error_print(e - s, 'sec')
        return ret

    return wrap


@mt
def slv(N, K):
    ans = 0
    for a in range(1, N+1):
        if (a + a % K) % K != 0:
            continue
        n = math.floor(((N-(K-a) % K))/K)
        m = math.floor((N-(a % K))/K)
        if (K-a) % K != 0:
            n += 1
        if a % K != 0:
            m += 1
        ans += n * m

    return ans


def main():
    N, K = read_int_n()
    print(slv(N, K))


if __name__ == '__main__':
    main()
```

### cluster 40: 1% of solutions | same approach? [ ]

`c:for m:bisect m:collections m:heapq m:math`

```python
# s969442312
# -*- coding: utf-8 -*-
import sys
import math
from bisect import bisect_left
from bisect import bisect_right
import collections
input = sys.stdin.readline

# bisect_left(lists, 3)
# bisect_right(lists, 3)

def main():
	N, K = map(int, input().split(" "))

	ans = 0
	ans2 = 0
	for i in range(1, N+1):
		if i % K == 0:
			#print(i)
			ans += 1
		elif K % 2 == 0 and i % K == K/2:
			#print(i)
			ans2 += 1
	
	print(ans*ans*ans + ans2*ans2*ans2)

	
	
if __name__ == "__main__":
	main()
```

```python
# s552633743
import sys
from collections import defaultdict, deque
import bisect
from heapq import *
from math import factorial, ceil, floor
sys.setrecursionlimit(200000)
input = sys.stdin.readline

# N, M, = map(int, input().split())
# N = int(input())
# L = [int(v) for v in input().split()]
# L = [[int(v) for v in input().split()] for _ in range(N)]
# L = [int(input()) for _ in range(N)]
# L = [list(input().strip())  for _ in range(N)]
# S = input().strip()

N, K, = map(int, input().split())

m = [0] * K
for v in range(1, N + 1):
    m[v % K] += 1

ans = 0
for v in range(1, K + 1):
    b = (K - v) % K
    c = (K - v) % K
    if (b + c) % K != 0:
        continue
    ans += m[v % K] * m[b] * m[c]
print(ans)
```

### cluster 41: 0% of solutions | same approach? [ ]

`c:for m:math m:typing`

```python
# s571667077
import math
from typing import List, Any


def read_int() -> int:
    return int(input().strip())


def read_ints() -> List[int]:
    return list(map(int, input().strip().split(' ')))


def solve() -> Any:
    """
    x = a+b
    y = b+c
    z = a+c
    """
    N, K = read_ints()
    answer = 0
    for a in range(1, N+1):
        complement = K-(a%K)
        if 2*complement%K == 0:
            if N-complement >= 0:
                answer += ((N-complement)//K+1)**2
    return answer


if __name__ == '__main__':
    print(solve())
```

### cluster 42: 0% of solutions | same approach? [ ]

`c:for m:scipy`

```python
# s090215778
from scipy.special import comb

n, k = map(int, input().split())
cnt1 = 0
cnt2 = 0

if k%2 == 1:
    for i in range(1, n+1):
        if i%k == 0:
            cnt1 += 1
    print(cnt1**3)
else :
    for i in range(1, n+1):
        if i%k == 0:
            cnt1 += 1
        elif i%k == k//2:
            cnt2 += 1
    print(cnt1**3+cnt2**3)
```

### cluster 43: 0% of solutions | same approach? [ ]

`c:lambda`

```python
# s984681846
# -*- coding: utf-8 -*-
#ARC102C
import sys

#n= int(input())
tmp = input().split()
n,k = list(map(lambda a: int(a), tmp))

if(k%2==1):
	tmp=n//k
	ans=tmp*tmp*tmp
else:
	tmp=n//k
	ans=tmp*tmp*tmp
	tmp=(n+k//2)//k
	ans+=tmp*tmp*tmp

print(ans)
```

### cluster 44: 0% of solutions | same approach? [ ]

`c:lambda c:ternary m:collections m:itertools m:math m:os`

```python
# s313759311
def main():
    from sys import setrecursionlimit, stdin
    from os import environ
    from collections import defaultdict, deque, Counter
    from math import ceil, floor
    from itertools import accumulate, combinations, combinations_with_replacement
    setrecursionlimit(10**6)
    dbg = (lambda *something: print(*something)) if 'TERM_PROGRAM' in environ else lambda *x: 0
    input = lambda: stdin.readline().rstrip()
    LMIIS = lambda: list(map(int,input().split()))
    II = lambda: int(input())
    P = 10**9+7
    INF = 10**9+10
    N,K = LMIIS()
    ans = 0

    if K % 2 == 1:
        print((N//K)**3)
        return
    
    
    

    #(N//K) ありうるKの倍数の数(0以外)

    #a,b,c,全部がKの倍数 のパターン
    ans += (N//K)**3
    #a,b,c,全部がKの倍数+K//2　のパターン
    ans += ((N-K//2)//K+1)**3
    print(ans)


    


    





    
main()
```

### cluster 45: 0% of solutions | same approach? [ ]

`c:try`

```python
# s891405078
a, b=map(int, input().split())
try:
    c = a // (b // 2)
    c = c //2 + c%2
except Exception as  e:
    c = 0
if b % 2 == 1:
    c = 0
try:
    d = a // b
except Exception as e:
    d = 0
print(c**3 + d**3)
```

### cluster 46: 0% of solutions | same approach? [ ]

`c:try m:mypc`

```python
# s354492085
USE_STDIO = False

if not USE_STDIO:
    try: import mypc
    except: pass

def main():
    n, k = map(int, input().split(' '))
    ans = 0

    x = n // k
    ans += x ** 3

    if k % 2 == 0:
        x = (n + k // 2) // k
        ans += x ** 3
    print(ans)


if __name__ == '__main__':
    main()
```

### cluster 47: 0% of solutions | same approach? [ ]

`c:try m:typing`

```python
# s138965763
#!/usr/bin/env python3
import sys
try: from typing import Any, Union, List, Tuple, Dict
except ImportError: pass
sys.setrecursionlimit(10**6)
def debug(*args): print(*args, file=sys.stderr)
def exit(): sys.exit(0)

N, K = map(int, input().split())

if K % 2 == 1:
    NK = N // K
    NK2 = 0
else:
    NK = N // K
    NK2 = N // (K//2) - NK
debug(NK, NK2)
print(NK**3 + NK2**3)
```

### cluster 48: 0% of solutions | same approach? [ ]

`f:math.factorial m:math`

```python
# s686406240
import math
def per(n,r):
    return math.factorial(n)//math.factorial(n-r)

n,k=map(int,input().split())

if k%2==0:
    #偶数の時
    amari1=n//k
    amari2=n//(k-k//2)-amari1
    ans=amari1**3+amari2**3
else:
    amari=n//k
    ans=amari**3
print(ans)
```

### cluster 49: 0% of solutions | same approach? [ ]

`f:scipy.special.comb m:scipy`

```python
# s227196651
from scipy.special import comb
# a = comb(n, r)
n,k=map(int,input().split())
p=n//k
q=p+1
ans=0
ans1 = (comb(p, 3, exact=True)+comb(p, 2, exact=True))*6+p
ans2 = (comb(q, 3, exact=True)+comb(q, 2, exact=True))*6+q
ans+=ans1
if k%2==0:
    if k*p+k//2>n:
        ans+=ans1
    else:
        ans+=ans2
# print(p)
# print(q)
print(ans)
```

### cluster 50: 0% of solutions | same approach? [ ]

`m:bisect m:collections m:copy m:functools m:heapq m:itertools m:math m:operator`

```python
# s486593424
from sys import stdin
import sys
import math
from functools import reduce
import functools
import itertools
from collections import deque,Counter,defaultdict
from operator import mul
import copy
# ! /usr/bin/env python
# -*- coding: utf-8 -*-
import heapq
sys.setrecursionlimit(10**6)
INF =  float("inf")
import bisect

N, K = list(map(int, input().split()))

if K % 2 == 1:
    print((N // K)**3)
else:
    print(((N // (K //2)) - (N // K))** 3 + (N // K)**3)
```

### cluster 51: 0% of solutions | same approach? [ ]

`m:bisect m:collections m:copy m:heapq m:itertools m:math m:queue`

```python
# s028301442
import bisect
import math
import sys
from collections import Counter, defaultdict, deque
from copy import copy, deepcopy
from heapq import heapify, heappop, heappush
from itertools import combinations, permutations
from queue import Queue

read = sys.stdin.read
readline = sys.stdin.readline 
readlines = sys.stdin.readlines 

def SI():
    return int(readline())
def MI():
    return map(int, readline().split())
def MLI():
    return map(int, open(0).read().split())

inf = float("inf")


def main():
    N, K = MI()
    num_factor_K = N // K
    ret = num_factor_K ** 3
    
    if K % 2 == 0:
        num_factor_half_K = N // K
        if N % K >= K // 2:
            num_factor_half_K += 1
        ret += num_factor_half_K ** 3
        
    print(ret)
    

if __name__ == "__main__":
    main()
```

### cluster 52: 0% of solutions | same approach? [ ]

`m:bisect m:collections m:fractions m:heapq m:itertools m:math m:numpy`

```python
# s833722180
import sys
input=sys.stdin.readline
sys.setrecursionlimit(10 ** 6)
from collections import defaultdict
from collections import Counter
import fractions
import math
from collections import deque
from bisect import bisect_left
from bisect import insort_left
import itertools
from heapq import heapify
from heapq import heappop
from heapq import heappush
import heapq
import numpy as np
INF = float("inf")
#d = defaultdict(int)
#d = defaultdict(list)
#N = int(input())
#A = list(map(int,input().split()))
#S = list(input())
#S.remove("\n")
#N,M = map(int,input().split())
#S,T = map(str,input().split())
#A = [int(input()) for _ in range(N)]
#S = [input() for _ in range(N)]
#A = [list(map(int,input().split())) for _ in range(N)]
N,K = map(int,input().split())
if K % 2 == 1:
    x = N // K
    print(x**3)
else:
    k = K // 2
    x = N // k
    if x % 2 == 0:
        y = x // 2
        print(2*(y**3))
    else:
        y = x // 2
        print(y**3+(y+1)**3)
```

### cluster 53: 0% of solutions | same approach? [ ]

`m:math`

```python
# s719324464
#!/usr/bin/env python
# coding: utf-8

# In[6]:


import math


# In[1]:


N,K = map(int, input().split())


# In[10]:


if K%2 == 0:
    ans = (N//K)**3 + (N//(K//2) - N//K)**3
else:
    ans = (N//K)**3
print(ans)


# In[ ]:
```

### cluster 54: 0% of solutions | same approach? [ ]

`m:numpy`

```python
# s862983139
import numpy as np

N, K = map(int,input().split())

n_set = 0
if K % 2 == 0:
  if N >= K/2:
  	n_modhalf = (N - K/2) // K + 1
  	n_set += n_modhalf ** 3
  
n_modK = N // K
n_set += n_modK ** 3

print(int(n_set))
```

## p03261 (298 solutions, 56 clusters)

### cluster 0: 16% of solutions | same approach? [ ]

`c:for`

```python
# s817835110
n=int(input())
w = []
flag = "Yes"
s = input()
w.append(s)
l = s[-1]
for _ in range(n-1):
    s=input()
    if s in w:
        flag = "No"
    else:
        w.append(s)
        if s[0] != l:
            flag = "No"
        else:
            l = s[-1]
print(flag)
```

```python
# s726709891
N = int(input())

L = []

ans = "Yes"
for i in range(N):
    w = input()
    if i != 0:
        if w in L or L[-1][-1] != w[0]:
            ans = "No"
            break
    L.append(w)

print(ans)
```

### cluster 1: 30% of solutions | same approach? [ ]

`b:set c:comprehension c:for c:set`

```python
# s705704511
N = int(input())
A = [input() for _ in range(N)]
if len(set(A)) != N:
  print("No")
  exit()
for i, a in enumerate(A):
  if i == 0:
    continue
  if a[0] != A[i-1][-1]:
    print("No")
    exit()
print("Yes")
```

```python
# s698034218
n=int(input())
w=[input() for _ in range(n)]
f=True
for i in range(1,n):
	if w[i-1][-1] == w[i][0]:
		f=True
	else:
		f=False
		break
if f==False:
	f=False
elif len(list(set(w))) == len(w):
	f=True
else:
	f=False
if f:
	print('Yes')
else:
	print('No')
```

### cluster 2: 5% of solutions | same approach? [ ]

`c:comprehension c:for`

```python
# s605855873
n = int(input())
l = [input() for i in range(n)]
n_l = [l[0]]
ans = "Yes"
for i in range(1,n):
    if l[i] not in n_l:
        n_l.append(l[i])
    else:
        ans = "No"
        break

    if l[i-1][-1] == l[i][0]:
        continue
    else:
        ans = "No"

print(ans)
```

```python
# s529838179
n = int(input())
w = [input() for _ in range(n)]
flag = True
used = []
used.append(w[0])
for i in range(n-1):
    if w[i][-1] != w[i+1][0]:
        flag = False
    elif w[i][-1] == w[i+1][0]:
        if w[i+1] not in used:
            used.append(w[i+1])
        else:
            flag = False
if flag:
    print("Yes")
else:
    print("No")
```

### cluster 3: 6% of solutions | same approach? [ ]

`a:add b:set c:for c:set`

```python
# s764647516
def main():
    n = int(input())
    s = set()

    for i in range(n):
        w = input()
        if w in s:
            print("No")
            break
        s.add(w)

        if i != 0:
            if w[0] != last:
                print("No")
                break
                
        if i == n-1:
            print("Yes")
            break

        last = w[-1]

if __name__ == "__main__":
    main()
```

```python
# s686845723
import sys
def input(): return sys.stdin.readline().rstrip()

def main():
    N = int(input())

    pre = input()
    said = set([pre])
    for _ in range(N - 1):
        W = input()
        if W in said or pre[-1] != W[0]:
            print('No')
            exit()
        pre = W
        said.add(W)
    print('Yes')

if __name__ == '__main__':
    main()
```

### cluster 4: 5% of solutions | same approach? [ ]

`c:comprehension c:for c:nested_loop`

```python
# s709248828
n = int(input())
w = [input() for _ in range(n)]

for i in range(1, n):
    for j in range(i):
        if w[j] == w[i]:
            print('No')
            exit()
    if w[i][0] != w[i-1][-1]:
        print('No')
        exit()
print('Yes')
```

```python
# s592054591
N = int(input())
W = [input()for i in range(N)]

tmp = 'a'
ans = 'Yes'
for i in range(N):
    word = list(W[i])
    if (i > 0) and  (word[0] != tmp):
        ans = 'No' 
    #print(ans)
    tmp = word[len(word)-1]

for i in range(N):
    for j in range(i+1,N):
        if W[j] == W[i]:
            ans = 'No'

print(ans)
```

### cluster 5: 4% of solutions | same approach? [ ]

`a:count c:comprehension c:for`

```python
# s345596187
n = int(input())
a = [input() for i in range(n)]
ans = 'Yes'
for i in range(n):
    if a.count(a[i])!=1:
        ans = 'No'
        break
for i in range(n-1):
    if a[i][-1] != a[i+1][0]:
        ans = 'No'
        break
print(ans)
```

```python
# s906399509
# coding: utf-8
from sys import stdin
import sys

N = int(stdin.readline().rstrip())
Ws = [ stdin.readline().rstrip() for _ in range(N) ]

def main():
    for i in range(1,len(Ws)):
        if Ws.count(Ws[i]) > 1 or Ws[i-1][-1:] != Ws[i][0:1] :
            print("No")
            sys.exit()
    print("Yes")
if __name__ == '__main__':
    main()
```

### cluster 6: 2% of solutions | same approach? [ ]

`c:for c:nested_loop`

```python
# s287497235
n=int(input())
s=[]
f_l_checker=True
s.append(input())
for i in range(1,n):
    s.append(input())
    if f_l_checker:
        if s[i][0]==s[i-1][-1]:
            for j in range(i):
                if s[j]==s[i]:
                    f_l_checker=False
        else:
            f_l_checker=False
if f_l_checker:
    print("Yes")
else :
    print("No")
```

```python
# s178544309
n=int(input())
W=[]
for i in range(n):
    W.append(input())

ha=0
for i in range(n-1):
    if W[i][len(W[i])-1]!=W[i+1][0] :
        ha=1
for i in range(n):
    for j in range(i+1,n):
        if W[i]==W[j] :
            ha=1

if ha==0 :
    print("Yes")
else:
    print("No")
```

### cluster 7: 2% of solutions | same approach? [ ]

`c:for c:slice`

```python
# s530473448
N = int(input())
ls = []
ans = ('Yes')
for i in range(N):
    ls.append(input())
for i in range(1,N):
    if ls[i] in ls[:i]:
        ans = ('No')
        break
    else:
        if ls[i][0] == ls[i-1][-1]:
            continue
        else:
            ans = ('No')
            break
print(ans)
```

```python
# s779999811
N = int(input())
w = [input()]

for i in range(N-1):
  wd = input()
  if wd in w or w[-1][-1:] != wd[0]:
    print('No')
    exit()
  else:
    w.append(wd)
  
print('Yes')
```

### cluster 8: 2% of solutions | same approach? [ ]

`a:count c:for`

```python
# s828868859
n = int(input())
a = []
for i in range(n):
  a.append(input())
  if i > 0 and (a[i - 1][-1] != a[i][0] or a.count(a[i]) == 2):
    print("No")
    break
else:
  print("Yes")
```

```python
# s595632210
a = int(input())
b_list =[]
for i in range(a):
    b = input()
    b_list.append(b)
def again(p,q):
    #p=a int
    #q= b_list list
    count = 0
    for i in range(p):
        if  q.count(q[i]) == 2:
            return False
            break
        else:
            count += 1
    if count == p:
        return True

def tail_head(p,q):
    count = 0
    for i in range(p-1):
        if q[i][len(q[i])-1]== q[i+1][0]:
            count += 1
        else:
            return False
            break
        if count == p-1:
                return True
                
if again(a,b_list) and tail_head(a,b_list):
    print('Yes')
else:
    print('No')
```

### cluster 9: 2% of solutions | same approach? [ ]

`a:add b:set c:comprehension c:for c:set c:ternary`

```python
# s262736994
#!/usr/bin/env pypy3


def get_line():
    return input()


def get_tokens():
    return get_line().split()


def get_ints():
    return [int(_) for _ in get_tokens()]


def main():
    n, = get_ints()
    w = []
    for i in range(n):
        v = get_line()
        w.append(v)

    s = set()
    ok = True
    s.add(w[0])
    last_v = w[0]
    for i in range(1, n):
        v = w[i]
        if v[0] != last_v[-1]:
            ok = False
        if v in s:
            ok = False
        s.add(v)
        last_v = v

    print('Yes' if ok else 'No')


if __name__ == '__main__':
    main()
```

```python
# s365247575
n = int(input())
lw = [input() for _ in range(n)]

cond = True
used = set()
last = lw[0][0]
for w in lw:
    if w in used or last != w[0]:
        cond = False
        break
    used.add(w)
    last = w[-1]

print("Yes" if cond else "No")
```

### cluster 10: 2% of solutions | same approach? [ ]

`c:dict c:for`

```python
# s034020159
n = int(input())

p = {}
pre = str(input())
p[pre] = 1
pre = pre[len(pre)-1]

ret = True

for i in range(n-1) :
    w = str(input())

    if pre != w[0] :
        ret = False

    if w in p :
        ret = False
    else:
        p[w] = 1
        
    pre = w[len(w)-1]

if ret :
    print("Yes")
else:
    print("No")
```

```python
# s554946593
n = int(input())
a = []
d = {}
for i in range(n):
  w = input()
  if w in d:
    print('No')
    exit()
  d[w] = 1
  a.append(w)
for i in range(n-1):
  if a[i][-1] != a[i+1][0]:
    print('No')
    break
else:
  print('Yes')
```

### cluster 11: 2% of solutions | same approach? [ ]

`a:most_common c:comprehension c:dict c:for f:collections.Counter m:collections`

```python
# s395684150
import collections

number = int(input())
word = [input() for i in range(number)]

for i in range(number-1):
    if word[i][-1] == word[i+1][0]:
        continue
    else:
        print("No")
        exit()

word = collections.Counter(word)

if word.most_common()[0][1] != 1:
    print("No")
else:
    print("Yes")
```

```python
# s094905735
from collections import Counter
n = int(input())
w = [input() for i in range(n)]
c = Counter(w).most_common()
if c[0][1]!=1: ans = "No"
else:
	last,ans = w[0][-1],"Yes"
	for i in w[1:]:
		if last!=i[0]: ans = "No"
		last = i[-1]
print(ans)
```

### cluster 12: 1% of solutions | same approach? [ ]

`b:set c:for c:set c:slice`

```python
# s572221277
import sys
n=int(input())
w=[]
w1=[]
w2=[]
for i in range(n):
    a=input()
    w1.append(a)
    w.append(list(a))
if len(set(w1))!=n:
    print("No")
    sys.exit()
for i in range(n):
    if i==0:
        w2.append(w[i][-1])
    elif i==(n-1):
        w2.append(w[i][0])
    else:
        w2.append(w[i][0])
        w2.append(w[i][-1])
for i in range(0,((n-1)*2),2):
    x=w2[i:2+i]
    if len(set(x))!=1:
        print("No")
        sys.exit()
print("Yes")
```

```python
# s494651500
N = int(input())
shiritori = []

for i in range(N):
    word = input()
    shiritori.append(word)
    if i == 0:
        pass
    else:
        if shiritori[i].startswith(shiritori[i-1][-1:]):
            pass
        else:
            print("No")
            exit()


if len(set(shiritori)) == N:
    print("Yes")
else:
    print("No")
```

### cluster 13: 1% of solutions | same approach? [ ]

`c:comprehension c:for c:slice`

```python
# s799412057
N=int(input())
W=[input() for i in range(N)]
flag='Yes'
for i in range(1,N):
  if W[i-1][-1] != W[i][0] or W[i] in W[:i]:
    flag='No'
print(flag)
```

```python
# s143315631
n = int(input())
lst = [input() for _ in range(n)]

for i in range(1, len(lst)):
    if lst[i][0] != lst[i-1][-1]:
        print('No')
        break
    if lst[i] in lst[:i]:
        print('No')
        break
else:
    print('Yes')
```

### cluster 14: 1% of solutions | same approach? [ ]

`c:for c:ternary`

```python
# s407466317
N = int(input())

W_list = []
check = True

for i in range(N):
  W = input()
  if i == 0:
    W_list.append(W)
    continue
    
  if W in W_list:
    check = False
    break
    
  if W_list[i-1][-1] != W[0]:
    check = False
    break
    
  W_list.append(W)
    
print("Yes" if check else "No")
```

```python
# s279882861
n = int(input())

ws = [input()]
f = True

for _ in range(n-1):
    w = input()
    if w not in ws and ws[-1][-1] == w[0]:
        ws.append(w)
    else:
        f = False
        break

print('Yes' if f else 'No')
```

### cluster 15: 1% of solutions | same approach? [ ]

`a:sort c:comprehension c:for c:sort`

```python
# s290572788
N = int(input())
prev = input()
lst = [prev]
flg = True
for i in range(N-1):
    w = input()
    lst.append(w)
    if w[0] != prev[-1]:
        flg = False
    prev = w

lst.sort()
for i in range(N-1):
    if lst[i+1] == lst[i]:
        flg = False
        break

if flg:
    print("Yes")
else:
    print("No")
```

```python
# s203831882
N = int(input())
A = [input() for _ in range(N)]
b=A[0][0]
for i in range(N):
  if b==A[i][0]:
    b=A[i][-1]
  else:
    print("No")
    exit()
A.sort()
for i in range(N-1):
  if A[i]==A[i+1]:
    print("No")
    exit()
print("Yes")
```

### cluster 16: 1% of solutions | same approach? [ ]

`b:all b:set b:zip c:comprehension c:set c:slice`

```python
# s489279944
import sys

input = sys.stdin.readline


def main():
    n = int(input())
    w = [input().strip() for _ in range(n)]
    if len(w) == len(set(w)) and all([i[-1] == j[0] for i, j in zip(w[:-1], w[1:])]):
        print("Yes")
    else:
        print("No")


if __name__ == "__main__":
    main()
```

```python
# s563679895
n = int(input())
W = [input() for i in range(n)]
if len(set(W)) != n:
	print("No")
	exit()
if all(x[-1] == y[0] for x, y in zip(W, W[1:])):
	print("Yes")
else:
	print("No")
```

### cluster 17: 1% of solutions | same approach? [ ]

`b:all b:set c:comprehension c:set c:ternary`

```python
# s184321611
n = int(input())
w = list(input() for _ in range(n))
flag = False

if n == len(set(w)):
    if all([w[i - 1][-1] == w[i][0] for i in range(1, n)]):
        flag = True

print('Yes' if flag else 'No')
```

```python
# s753149382
n =int(input())
w = list(input() for i in range(n))
if len(set(w))!=n:
  print('No')
else:
  if all(w[i][-1]==w[i+1][0] for i in range(n-1)):
    print('Yes')
  else:
    print('No')
```

### cluster 18: 1% of solutions | same approach? [ ]

`b:enumerate c:comprehension c:for`

```python
# s150130140
def main():
    N = int(input())
    word_list=[input() for i in range(N)]
    already_list = []
    for i, word in enumerate(word_list):
        if(i==0):
            already_list.append(word)
            continue
        if(word not in already_list and word[0] == word_list[i-1][len(word_list[i-1])-1]):
            already_list.append(word)
        else:
            print('No')
            return
    print('Yes')




if __name__ == "__main__":
    main()
```

```python
# s324614713
n = int(input())
words = [input() for _ in range(n)]
prev = words[0]
memory = []
ans = 'Yes'
for i,w in enumerate(words):
  if i == 0:
    memory.append(w)
    continue
  if prev[-1] != w[0]:
    ans = 'No'
    break
  prev = w
  if w in memory:
    ans = 'No'
    break
  memory.append(w)
print(ans)
```

### cluster 19: 1% of solutions | same approach? [ ]

`b:set c:comprehension c:for c:set c:slice c:slice_step`

```python
# s134120438
L=[input()for x in' '*int(input())];b=0;p=L[0]
for i in L[1:]:b|=p[-1]!=i[0];p=i
print('YNeos'[len(set(L))<len(L)or b::2])
```

```python
# s472025955
st = set()
cant = False
prev = "-"
for i in range(int(input())):
        s = input()
        if (prev!="-" and prev!=s[0]) or s in st: cant = True
        prev = s[-1]
        st.add(s)
print("YNeos"[cant::2])
```

### cluster 20: 1% of solutions | same approach? [ ]

`c:dict c:for f:collections.defaultdict m:collections`

```python
# s240982033
from collections import defaultdict 

n = int(input())
dic = defaultdict(int)
s = [""] * n
flag = True
for i in range(n):
    s[i] = input()
    if i != 0:
        if s[i - 1][len(s[i - 1]) - 1] != s[i][0]:
            flag = False
    
    if dic[s[i]] != 0:
        flag = False
    dic[s[i]] += 1
print("Yes" if flag == True else "No")
```

```python
# s901190271
from collections import defaultdict

n = int(input())
words_count = defaultdict(int)

last_word = input()
words_count[last_word] += 1
for _ in range(n - 1):
    word = input()
    if word[0] != last_word[-1]:
        print("No")
        exit()
    if words_count[word] > 0:
        print("No")
        exit()
    words_count[word] += 1
    last_word = word

print("Yes")
```

### cluster 21: 0% of solutions | same approach? [ ]

`a:add b:zip c:comprehension c:for c:set c:slice`

```python
# s689012763
n = int(input())

words = [input() for _ in range(n)]

spoken = {words[0]}

for x, y in zip(words, words[1:]):
    if y[0] != x[-1]:
        print("No")
        exit()
    if y in spoken:
        print("No")
        exit()
    spoken.add(y)
else:
    print("Yes")
```

### cluster 22: 0% of solutions | same approach? [ ]

`a:add c:comprehension c:for c:set`

```python
# s335767035
N = int(input())
W = [input() for i in range(N)]

vocab = {W[0]}
for i in range(1, N):
    if W[i] in vocab:
        print("No")
        exit()
    vocab.add(W[i])

    if W[i-1][-1] != W[i][0]:
        print("No")
        exit()
print("Yes")
```

### cluster 23: 0% of solutions | same approach? [ ]

`a:add c:for c:set c:ternary`

```python
# s222216020
n = int(input())
a = input()
s = {a}
a = a[-1]
c = 1
for _ in range(n-1):
    b = input()
    if a == b[0]:
        a = b[-1]
        c += 1
        s.add(b)
    else:
        print('No')
        break
else:
    print('Yes' if len(s) == c else 'No')
```

### cluster 24: 0% of solutions | same approach? [ ]

`a:count b:all c:comprehension c:for c:lambda c:slice c:ternary f:os.getenv m:math m:os m:string`

```python
# s083608516
import sys
import os
import math
import string

ii = lambda: int(sys.stdin.buffer.readline().rstrip())
il = lambda: list(map(int, sys.stdin.buffer.readline().split()))
fl = lambda: list(map(float, sys.stdin.buffer.readline().split()))
iln = lambda n: [int(sys.stdin.buffer.readline().rstrip()) for _ in range(n)]

iss = lambda: sys.stdin.buffer.readline().decode().rstrip()
sl = lambda: list(map(str, sys.stdin.buffer.readline().decode().split()))
isn = lambda n: [sys.stdin.buffer.readline().decode().rstrip() for _ in range(n)]

MOD = 10 ** 9 + 7


def main():
    if os.getenv("LOCAL"):
        sys.stdin = open("input.txt", "r")

    N = ii()
    W = [iss() for _ in range(N)]
    s = W[0]
    r1 = True
    for i in range(1, N):
        if s[-1:] != W[i][0:1]:
            r1 = False
        s = W[i]

    print('Yes' if r1 and all([W.count(w) == 1 for w in W]) else 'No')


if __name__ == '__main__':
    main()
```

### cluster 25: 0% of solutions | same approach? [ ]

`a:count c:for c:slice`

```python
# s801453081
# B
N = int(input())

W = []
re = 'Yes'
last = ''
for i in range(N):
    W.append(input())
    if last != '' and last != W[i][0:1]:
        re = 'No'
    elif W.count(W[i]) >= 2:
        re = 'No'
    last = W[i][-1]
        
print(re)
```

### cluster 26: 0% of solutions | same approach? [ ]

`a:get a:items a:join b:bin b:enumerate b:id b:repr b:set c:comprehension c:dict c:for c:global c:nested_loop c:recursion c:set c:slice c:while f:inspect.currentframe m:array m:collections m:inspect m:itertools m:math`

```python
# s754014407
import sys
import math
import collections
import itertools
import array
import inspect

# Set max recursion limit
sys.setrecursionlimit(1000000)


# Debug output
def chkprint(*args):
    names = {
        id(v): k
        for k, v in inspect.currentframe().f_back.f_locals.items()
    }
    print(', '.join(
        names.get(id(arg), '???') + ' = ' + repr(arg) for arg in args))


# Binary converter
def to_bin(x):
    return bin(x)[2:]


def li_input():
    return [int(_) for _ in input().split()]


def gcd(n, m):
    if n % m == 0:
        return m
    else:
        return gcd(m, n % m)


def gcd_list(L):
    v = L[0]

    for i in range(1, len(L)):
        v = gcd(v, L[i])

    return v


def lcm(n, m):
    return (n * m) // gcd(n, m)


def lcm_list(L):
    v = L[0]

    for i in range(1, len(L)):
        v = lcm(v, L[i])

    return v


# Width First Search (+ Distance)
def wfs_d(D, N, K):
    """
    D: 隣接行列(距離付き)
    N: ノード数
    K: 始点ノード
    """

    dfk = [-1] * (N + 1)
    dfk[K] = 0

    cps = [(K, 0)]
    r = [False] * (N + 1)
    r[K] = True
    while len(cps) != 0:
        n_cps = []
        for cp, cd in cps:
            for i, dfcp in enumerate(D[cp]):
                if dfcp != -1 and not r[i]:
                    dfk[i] = cd + dfcp
                    n_cps.append((i, cd + dfcp))
                    r[i] = True

        cps = n_cps[:]

    return dfk


# Depth First Search (+Distance)
def dfs_d(v, pre, dist):
    """
    v:  現在のノード
    pre: １つ前のノード
    dist: 現在の距離

    以下は別途用意する
    D: 隣接リスト(行列ではない)
    D_dfs_d: dfs_d関数で用いる，始点ノードから見た距離リスト
    """

    global D
    global D_dfs_d

    D_dfs_d[v] = dist

    for next_v, d in D[v]:
        if next_v != pre:
            dfs_d(next_v, v, dist + d)

    return


def sigma(N):
    ans = 0
    for i in range(1, N + 1):
        ans += i
    return ans


def comb(n, r):
    if n - r < r: r = n - r
    if r == 0: return 1
    if r == 1: return n

    numerator = [n - r + k + 1 for k in range(r)]
    denominator = [k + 1 for k in range(r)]

    for p in range(2, r + 1):
        pivot = denominator[p - 1]
        if pivot > 1:
            offset = (n - r) % p
            for k in range(p - 1, r, p):
                numerator[k - offset] /= pivot
                denominator[k] /= pivot

    result = 1
    for k in range(r):
        if numerator[k] > 1:
            result *= int(numerator[k])

    return result


# --------------------------------------------

dp = None


def main():
    N = int(input())
    S = [input() for _ in range(N)]

    if len(set(S)) != N:
        print("No")
        return

    i = 0
    while i < len(S) - 1:
        if S[i][-1] != S[i + 1][0]:
            print("No")
            return
        i += 1
    
    print("Yes")


main()
```

### cluster 27: 0% of solutions | same approach? [ ]

`a:items b:max c:comprehension c:dict c:for c:maxmin c:ternary f:collections.Counter m:collections`

```python
# s280093403
n=int(input())
w=[input() for _ in range(n)]
j=True
t=w[0][-1]
for i in range(1,n):
    if w[i][0]!=t:
        j=False
    else:
        t=w[i][-1]
from collections import Counter
c=Counter(w)
x=[list(c.items())[i][1] for i in range(len(list(c.items())))]
if max(x)>1:
    j=False
print("Yes" if j else "No")
```

### cluster 28: 0% of solutions | same approach? [ ]

`a:keys b:dict c:dict c:for m:functools m:math`

```python
# s866730400
import sys
input = sys.stdin.readline
import math
from functools import reduce


def read():
    N = int(input().strip())
    W = []
    for i in range(N):
        w = input().strip()
        W.append(w)
    return N, W


def solve(N, W):
    used = dict()
    for w in W:
        if w in used.keys():
            return "No"
        used[w] = True
    for i in range(N-1):
        if W[i][-1] != W[i+1][0]:
            return "No"
    return "Yes"


if __name__ == '__main__':
    inputs = read()
    outputs = solve(*inputs)
    if outputs is not None:
        print("%s" % str(outputs))
```

### cluster 29: 1% of solutions | same approach? [ ]

`a:keys c:comprehension c:dict c:for`

```python
# s132935084
N = int(input())

w = list(input() for i in range(N))
a = {}
a[w[0]] = 1
flag = 0
for i in range(1,N):
    if w[i-1][-1] != w[i][0]:
        flag = 1
        break
    if w[i] in a:
        flag = 1
        break
    a[w[i]] = 1
if flag == 0:
    print("Yes")
else:
    print("No")
```

```python
# s777715082
n = int(input())
ws = [input() for _ in range(n)]

ans = 'Yes'
w = ws[0]
end = w[-1]
w_map = {w:1}
for i in range(1, n):
    w_next = ws[i]
    if not w_next in w_map.keys():
        w_map[w_next] = 1
    else:
        ans = 'No'
        break
    if w_next[0] != end:
        ans = 'No'
        break
    w = w_next
    end = w[-1]
print(ans)
```

### cluster 30: 0% of solutions | same approach? [ ]

`a:pop c:for c:while`

```python
# s308978873
N = int(input())
W = []
head = ''
ans = "Yes"
for i in range(N):
    W.append(input())
while len(W) != 0:
    word = W[-1]
    W.pop()
    if word in W or (head != '' and word[-1] != head):
        ans = "No"
        break
    head = word[0]
print(ans)
```

### cluster 31: 0% of solutions | same approach? [ ]

`a:startswith b:set c:comprehension c:for c:set m:typing`

```python
# s973687320
from typing import List


def answer(n: int, w: List[str]) -> str:
    if len(set(w)) != len(w):
        return 'No'

    for i in range(1, len(w)):
        if not w[i].startswith(w[i - 1][-1]):
            return 'No'

    return 'Yes'


def main():
    n = int(input())
    w = [input() for _ in range(n)]
    print(answer(n, w))


if __name__ == '__main__':
    main()
```

### cluster 32: 0% of solutions | same approach? [ ]

`a:values b:all c:comprehension c:dict c:for f:collections.Counter m:collections`

```python
# s328975231
import sys
from collections import Counter

input = sys.stdin.readline


def main():
    N = int(input())
    W = [""] * N
    for i in range(N):
        W[i] = input().rstrip()

    condition_1 = True
    for i in range(N - 1):
        if W[i][-1] != W[i + 1][0]:
            condition_1 = False

    c = Counter(W)
    values = c.values()
    condition_2 = all(v == 1 for v in values)

    if condition_1 and condition_2:
        ans = "Yes"
    else:
        ans = "No"
    print(ans)


if __name__ == "__main__":
    main()
```

### cluster 33: 0% of solutions | same approach? [ ]

`a:values b:max c:dict c:for c:maxmin f:collections.Counter m:collections`

```python
# s133463356
# 初期入力
import sys
#input = sys.stdin.readline  #文字列では使わない
N = int(input())
w =[]
for i in range(N):
    x =input().strip()
    w.append(x)

#重複回答チェック
from collections import Counter
c =Counter(w)
c_k =list(c.values())
ans =""
if max(c_k) >=2:
    print("No")
    sys.exit()
    
ans ="Yes"
for i in range(N-1):
    if w[i][-1] != w[i+1][0]:
        ans ="No"
        break
print(ans)
```

### cluster 34: 0% of solutions | same approach? [ ]

`a:values b:set b:sorted c:dict c:for c:set c:sort f:collections.Counter m:collections`

```python
# s628406957
# -*- coding: utf-8 -*-
"""
Created on Sat Sep  8 18:33:41 2018
ABC109B
@author: maezawa
"""
import collections
n = int(input())
words = []
for i in range(n):
    words.append(input())

samew = collections.Counter(words)
sn = sorted(samew.values())
if sn[0] != 1 or len(set(sn)) != 1:
    print('No')
else:
    ans = 'Yes'
    for i in range(n-1):
        if words[i][-1] == words[i+1][0]:
            continue
        else:
            ans = 'No'
            break
    print(ans)
```

### cluster 35: 0% of solutions | same approach? [ ]

`a:values c:comprehension c:dict c:for`

```python
# s159792497
N = int(input())
Dict = {}
flag = 0 

first_f = input()
Dict[first_f]=1
last_f = first_f[-1]

for _ in range(N-1):
  f = input()
  if f[0]!=last_f:
    flag=1
    break
  else:
    if f in Dict:
      Dict[f]+=1
    else:
      Dict[f]=1
  last_f = f[-1]
      
l = [i for i in list(Dict.values()) if i>=2]
if len(l)>=1:
  flag=1
if flag==1:
  print("No")
else:
  print("Yes")
```

### cluster 36: 0% of solutions | same approach? [ ]

`b:any c:comprehension c:for`

```python
# s669493226
n=int(input())
w=[input() for i in range(n)]
def C(w):
    for i in range(1, n):
        if not(list(w[i])[0]==list(w[i-1])[-1]):
            return False
        if any(w[i]==w[j] for j in range(i)):
            return False
    return True
if C(w):
    print('Yes')
else:
    print('No')
```

### cluster 37: 0% of solutions | same approach? [ ]

`b:enumerate c:for c:nested_loop`

```python
# s589183909
import sys
N = int(input())
s = []
for i in range(N):
    s.append(input())
for i, s0 in enumerate(s):
    for j, s1 in enumerate(s):
        if i != j and s0 == s1:
            print('No')
            sys.exit()
s0 = s[0]
for i in range(1, len(s)):
    s1 = s[i]
    if s0[-1] != s1[0]:
        print('No')
        sys.exit()
    s0 = s1
print('Yes')
```

### cluster 38: 0% of solutions | same approach? [ ]

`b:set b:sorted c:comprehension c:for c:set c:sort`

```python
# s933956838
n = int(input())
p = [input() for i in range(n)]
if sorted(set(p))!=sorted(p):
    print("No")
    exit()
else:
    for i in range(n-1):
        if p[i][len(p[i])-1]!=p[i+1][0]:
            print("No")
            exit()
    else:
        print("Yes")
```

### cluster 39: 0% of solutions | same approach? [ ]

`b:set c:comprehension c:for c:lambda c:set m:bisect m:collections m:copy m:heapq m:itertools m:math m:string`

```python
# s423917452
import bisect, collections, copy, heapq, itertools, math, string, sys
input = lambda: sys.stdin.readline().rstrip() 
sys.setrecursionlimit(10**7)
INF = float('inf')
def I(): return int(input())
def F(): return float(input())
def SS(): return input()
def LI(): return [int(x) for x in input().split()]
def LI_(): return [int(x)-1 for x in input().split()]
def LF(): return [float(x) for x in input().split()]
def LSS(): return input().split()

def resolve():
    N = I()
    W = [SS() for _ in range(N)]

    ans = 'Yes'
    for i in range(N - 1):
        if W[i][-1] != W[i+1][0]:
            ans = 'No'
            break

    if len(set(W)) < len(W):
        ans = 'No'

    print(ans)

if __name__ == '__main__':
    resolve()
```

### cluster 40: 0% of solutions | same approach? [ ]

`b:set c:comprehension c:for c:set m:array m:bisect m:collections m:copy m:fractions m:functools m:heapq m:itertools m:math m:random m:re m:string m:time`

```python
# s665510687
import math,string,itertools,fractions,heapq,collections,re,array,bisect,sys,random,time,copy,functools

sys.setrecursionlimit(10**7)
inf = 10**20
eps = 1.0 / 10**13
mod = 10**9+7
dd = [(-1,0),(0,1),(1,0),(0,-1)]
ddn = [(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1)]

def LI(): return [int(x) for x in sys.stdin.readline().split()]
def LI_(): return [int(x)-1 for x in sys.stdin.readline().split()]
def LF(): return [float(x) for x in sys.stdin.readline().split()]
def LS(): return sys.stdin.readline().split()
def I(): return int(sys.stdin.readline())
def F(): return float(sys.stdin.readline())
def S(): return input()
def pf(s): return print(s, flush=True)


def main():
    n = I()
    ws = [S() for _ in range(n)]
    s = set(ws)
    if len(s) != n:
        return 'No'
    for i in range(n-1):
        if ws[i][-1] != ws[i+1][0]:
            return 'No'

    return 'Yes'


print(main())
```

### cluster 41: 0% of solutions | same approach? [ ]

`b:set c:comprehension c:set c:while`

```python
# s976817103
def si():

    n = int(input()) 
    tk = [input() for i in range(n)]
    tu = len(set(tk))
    l =[]
    k = []

 
        
    oo = 0


    while oo < tu:
        t = tk[oo]
        l.append(t[0])
        k.append(t[-1])
        oo += 1
        
    oo = 0


    while oo < tu-1:
        if k[oo] != l[oo+1]:
            return False
        
        oo += 1


    if tu != n:
        return False
    
    return True
    
if si():
    print("Yes")
else:
    print("No")
```

### cluster 42: 0% of solutions | same approach? [ ]

`b:sorted c:comprehension c:for c:sort`

```python
# s697043963
#!/usr/bin/env python3
import sys
read = sys.stdin.buffer.read
readline = sys.stdin.buffer.readline
readlines = sys.stdin.buffer.readlines
n = int(input())
w = [input() for _ in range(n)]
s = sorted(w)
flag = 0
for i in range(n-1):
    if s[i] == s[i+1]:
        flag = 1
for i in range(n-1):
    #if w[i] in w[:i-1]: flag = 1
    if w[i+1][0] != w[i][-1]:flag = 1
if flag:print("No")
else: print("Yes")
```

### cluster 43: 0% of solutions | same approach? [ ]

`c:bitwise c:for c:set`

```python
# s589771182
n=int(input())-1
tmp=input()
wordset={tmp}
#print(wordset)
for i in range(n):
  w=input()
  if w in wordset or w[0]!=tmp[-1]:
    print('No')
    exit()
  else:
    wordset=wordset|{w}
    tmp=w
  #print(wordset)
print('Yes')
```

### cluster 44: 0% of solutions | same approach? [ ]

`c:comprehension c:for c:ternary`

```python
# s983276872
N=int(input())
A=[input() for i in range(N)]

t=[]
last=A[0][0]
f=True
for a in A:
	if last==a[0] and a not in t:
		last=a[-1]
		t.append(a)
	else:
		f=False
print('Yes' if f else 'No')
```

### cluster 45: 0% of solutions | same approach? [ ]

`c:comprehension c:for m:heapq m:itertools m:math m:operator`

```python
# s200685569
# -*- coding: utf-8 -*-

import math
import sys
import heapq
from operator import itemgetter
import itertools
input = sys.stdin.readline

# a = int(input().rstrip())
# a, b = map(int, input().rstrip().split())
# D = list(map(int, input().rstrip().split()))
# H = [int(input().rstrip()) for _ in range(L)]
# DD = [[0 for j in range(100)] for i in range(200)]
# dict = {} ## dictionary

# a = sorted(a, key=lambda x: x[1]))
# if __name__ == '__main__':


N = int(input().rstrip())
str_s = [str(input().rstrip()) for _ in range(N)]

prev_s = [str_s[0]]
for i in range(1, N):
	if prev_s[i-1][-1] != str_s[i][0] or str_s[i] in prev_s:
		print("No")
		exit()
	else:
		prev_s.append(str_s[i])
print("Yes")
```

### cluster 46: 0% of solutions | same approach? [ ]

`c:dict c:for c:try`

```python
# s642122378
N = int(input())
m = {}
prv = "!"
ok = True
for i in range(N):
    s = input()
    
    try:
        m[s]
        ok = False
    except:
        m[s] = True
        
        if prv == "!" or prv[-1] == s[0]:
            prv = s
        else:
            ok = False

if ok: print("Yes")
else: print("No")
```

### cluster 47: 0% of solutions | same approach? [ ]

`c:for c:lambda`

```python
# s545506199
import sys

stdin = sys.stdin

ni = lambda: int(ns())
ns = lambda: stdin.readline().rstrip()
na = lambda: list(map(int, stdin.readline().split()))

# code here
N = ni()
W = []
w = input()
l = w[-1]
W.append(w)
for i in range(N-1):
    w = input()
    if w in W:
        print('No')
        break

    if not w[0] == l:
        print('No')
        break

    l = w[-1]
    W.append(w)
else:
    print('Yes')
```

### cluster 48: 0% of solutions | same approach? [ ]

`c:for c:lambda c:nested_loop`

```python
# s631885078
import sys
 
stdin = sys.stdin
 
ni = lambda: int(ns())
na = lambda: list(map(int, stdin.readline().split()))
ns = lambda: stdin.readline().rstrip()  # ignore trailing spaces
 
n = ni()
 
ss = []
for i in range(n):
    ss.append(ns())
 
for i in range(n):
    for j in range(i):
        if ss[i] == ss[j]:
            print("No")
            sys.exit(0)
 
for i in range(n-1):
    if ss[i][-1] != ss[i+1][0]:
        print("No")
        sys.exit(0)
 
print("Yes")
```

### cluster 49: 0% of solutions | same approach? [ ]

`c:for c:nested_loop c:slice`

```python
# s452481466
a = int(input())
flg = 0
b =[]
c = ""
for i in range(a):
    s = str(input())
    for j in b:
        if s == j:
            flg = 1
    if i != 0:
        if s[0:1] != c[-1:]:
            flg = 1
    c = s
    b.append(s)
if flg == 0:
    print("Yes")
else:
    print("No")
```

### cluster 50: 0% of solutions | same approach? [ ]

`c:for c:nested_loop c:while`

```python
# s786936450
n = int(input())
list_w = list()
for i in range(n):
    list_w.append(input())
a = 0
i = 0
while i <= n-2:
    x = list_w[i]
    y = list_w[i+1]
    if x[-1] != y[0]:
        a += 1
        break
    if i > 0:
        for j in range(i):
            if x == list_w[j - 1]:
                a += 1
                break
    i += 1
if a == 0:
    print('Yes')
else:
    print('No')
```

### cluster 51: 0% of solutions | same approach? [ ]

`c:for c:slice c:ternary`

```python
# s135685596
N = int(input())
A = list()
cnt = 0
A.append(input())
for i in range(N-1):
  x = input()
  if x in A:
    cnt = 1
  elif A[i][-1:] != x[0]:
    cnt = 1
  A.append(x)
print('Yes' if cnt == 0 else 'No')
```

### cluster 52: 0% of solutions | same approach? [ ]

`c:for m:bisect m:collections m:heapq m:itertools m:math`

```python
# s675506677
def main():
    import sys
    input = sys.stdin.readline
    sys.setrecursionlimit(10**7)
    from collections import Counter, deque
    #from collections import defaultdict
    from itertools import combinations, permutations, accumulate, groupby, product
    from bisect import bisect_left,bisect_right
    from heapq import heapify, heappop, heappush
    from math import floor, ceil
    #from operator import itemgetter

    #inf = 10**17
    #mod = 10**9 + 7

    n = int(input())
    w = input().rstrip()
    a = [w]
    for i in range(1, n):
        w = input().rstrip()
        if w in a:
            print('No')
            break
        if a[-1][-1] != w[0]:
            print('No')
            break
        a.append(w)
    else:
        print('Yes')

if __name__ == '__main__':
    main()
```

### cluster 53: 0% of solutions | same approach? [ ]

`c:for m:copy m:itertools m:math`

```python
# s744189096
# -*- coding: utf-8 -*-
 
import math
import itertools
import sys
import copy
 
# 入力
#A, B, C, D = map(int, input().split())
#L = list(map(int, input().split()))
#S = list(str(input()))
N = int(input())
W = []
for _ in range(N) :
  W.append(str(input()))
#print (W)

wl = []
for i in range(N) :
  if W[i] not in wl :
    wl.append(W[i])
  else :
    print ("No")
    exit()
  if i > 0 :
    if W[i-1][-1] != W[i][0] :
      print ("No")
      exit()
print ("Yes")
```

### cluster 54: 0% of solutions | same approach? [ ]

`c:for m:fileinput`

```python
# s750126524
import fileinput

n = int(input())

ws = list()
ws.append(input())
for i in range(n - 1):
    w = input()
    if w in ws or ws[-1][-1] != w[0]:
        print("No")
        exit()
    ws.append(w)

print("Yes")
```

### cluster 55: 0% of solutions | same approach? [ ]

`c:ternary c:while`

```python
# s583884736
N = int(input())

judge = True
w = input()

word_list = [w]
count = 0

while judge and count < N-1:
    w = input()
    if w[0] == word_list[count][-1] and not(w in word_list):
        count += 1
        word_list.append(w)
    else:
        judge = False
        break

print("Yes" if judge else "No")
```
