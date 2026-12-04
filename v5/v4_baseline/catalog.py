from math import prod
from functools import reduce
from operator import xor
# Each tuple: task ID, paradigm, independent oracle, Python body, C++ body.
TASKS = [
('robot_sum','recursion',sum, 'def rec(n):\n    if n == 0: return 0\n    return a[n-1]+rec(n-1)\nreturn rec(len(a))', 'std::function<ll(int)> rec=[&](int n)->ll {if(n==0)return 0;return a.at(n-1)+rec(n-1);}; return rec(a.size());'),
('product','recursion',prod,'def rec(n):\n    if n==0: return 1\n    return a[n-1]*rec(n-1)\nreturn rec(len(a))','std::function<ll(int)> rec=[&](int n)->ll{if(n==0)return 1;return a.at(n-1)*rec(n-1);};return rec(a.size());'),
('positive_count','iteration',lambda a:sum(x>0 for x in a),'s=0\nfor x in a:\n    if x>0: s+=1\nreturn s','ll s=0;for(ll x:a)if(x>0)++s;return s;'),
('even_count','iteration',lambda a:sum(x%2==0 for x in a),'s=0\nfor x in a:\n    if x%2==0: s+=1\nreturn s','ll s=0;for(ll x:a)if(x%2==0)++s;return s;'),
('absolute_sum','iteration',lambda a:sum(map(abs,a)),'s=0\nfor x in a: s+=abs(x)\nreturn s','ll s=0;for(ll x:a)s+=std::abs(x);return s;'),
('square_sum','iteration',lambda a:sum(x*x for x in a),'s=0\nfor x in a: s+=x**2\nreturn s','ll s=0;for(ll x:a)s+=x*x;return s;'),
('first_zero','search',lambda a:a.index(0) if 0 in a else -1,'for i,x in enumerate(a):\n    if x==0:return i\nreturn -1','for(size_t i=0;i<a.size();++i)if(a[i]==0)return i;return -1;'),
('first_positive','search',lambda a:next((i for i,x in enumerate(a) if x>0),-1),'i=0\nwhile i<len(a):\n    if a[i]>0:return i\n    i+=1\nreturn -1','int i=0;while(i<(int)a.size()){if(a[i]>0)return i;++i;}return -1;'),
('minimum','arrays',lambda a:min(a,default=0),'if not a:return 0\nm=a[0]\nfor x in a:\n    if x<m:m=x\nreturn m','if(a.empty())return 0;ll m=a[0];for(ll x:a)if(x<m)m=x;return m;'),
('maximum','arrays',lambda a:max(a,default=0),'if not a:return 0\nm=a[0]\nfor x in a:\n    if x>m:m=x\nreturn m','if(a.empty())return 0;ll m=a[0];for(ll x:a)if(x>m)m=x;return m;'),
('adjacent_changes','arrays',lambda a:sum(x!=y for x,y in zip(a,a[1:])),'s=0\nfor i in range(1,len(a)):\n    if a[i]!=a[i-1]:s+=1\nreturn s','ll s=0;for(size_t i=1;i<a.size();++i)if(a[i]!=a[i-1])++s;return s;'),
('distinct_count','collections',lambda a:len(set(a)),'seen=[]\nfor x in a:\n    if x not in seen:seen.append(x)\nreturn len(seen)','V seen;for(ll x:a)if(std::find(seen.begin(),seen.end(),x)==seen.end())seen.push_back(x);return seen.size();'),
('median_lower','sorting',lambda a:sorted(a)[(len(a)-1)//2] if a else 0,'b=list(a)\nfor i in range(len(b)):\n    for j in range(i+1,len(b)):\n        if b[j]<b[i]:b[i],b[j]=b[j],b[i]\nreturn b[(len(b)-1)//2] if b else 0','V b=a;for(size_t i=0;i<b.size();++i)for(size_t j=i+1;j<b.size();++j)if(b[j]<b[i])std::swap(b[i],b[j]);return b.empty()?0:b[(b.size()-1)/2];'),
('second_smallest','sorting',lambda a:sorted(a)[1] if len(a)>1 else 0,'b=list(a)\nfor i in range(1,len(b)):\n    j=i\n    while j>0 and b[j]<b[j-1]:\n        b[j],b[j-1]=b[j-1],b[j]\n        j-=1\nreturn b[1] if len(b)>1 else 0','V b=a;for(size_t i=1;i<b.size();++i){size_t j=i;while(j>0&&b[j]<b[j-1]){std::swap(b[j],b[j-1]);--j;}}return b.size()>1?b[1]:0;'),
('letter_a_count','strings',lambda a:''.join(chr(97+x%3) for x in a).count('a'),'s="".join(chr(97+x%3) for x in a)\nn=0\nfor c in s:\n    if c=="a":n+=1\nreturn n','std::string s;for(ll x:a)s+=char(97+(x%3+3)%3);ll n=0;for(char c:s)if(c==\'a\')++n;return n;'),
('palindrome','strings',lambda a:int([x%3 for x in a]==[x%3 for x in reversed(a)]),'s="".join(chr(97+x%3) for x in a)\nfor i in range(len(s)//2):\n    if s[i]!=s[-1-i]:return 0\nreturn 1','std::string s;for(ll x:a)s+=char(97+(x%3+3)%3);for(size_t i=0;i<s.size()/2;++i)if(s[i]!=s[s.size()-1-i])return 0;return 1;'),
('fleet_object','OOP',sum,'class Fleet:\n    def __init__(self):self.total=0\n    def add(self,x):self.total+=x\nf=Fleet()\nfor x in a:f.add(x)\nreturn f.total','struct Fleet{ll total=0;void add(ll x){total+=x;}};Fleet f;for(ll x:a)f.add(x);return f.total;'),
('counter_object','OOP',lambda a:sum(x<0 for x in a),'class Counter:\n    def __init__(self):self.n=0\n    def add(self,x):\n        if x<0:self.n+=1\nc=Counter()\nfor x in a:c.add(x)\nreturn c.n','struct Counter{ll n=0;void add(ll x){if(x<0)++n;}};Counter c;for(ll x:a)c.add(x);return c.n;'),
('prefix_peak','prefix aggregation',lambda a:max([0]+[sum(a[:i]) for i in range(1,len(a)+1)]),'s=0\nm=0\nfor x in a:\n    s+=x\n    m=max(m,s)\nreturn m','ll s=0,m=0;for(ll x:a){s+=x;m=std::max(m,s);}return m;'),
('xor_parity','bitwise',lambda a:reduce(xor,(x&1 for x in a),0),'s=0\nfor x in a:s^=x&1\nreturn s','ll s=0;for(ll x:a)s^=(x&1);return s;')]
# Additional tasks; all contracts operate on bounded integer vectors.
TASKS += [
('negative_count','iteration',lambda a:sum(x<0 for x in a),'s=0\nfor x in a:\n    if x<0:s+=1\nreturn s','ll s=0;for(ll x:a)if(x<0)++s;return s;'),
('odd_count','iteration',lambda a:sum(x%2!=0 for x in a),'s=0\nfor x in a:\n    if x%2!=0:s+=1\nreturn s','ll s=0;for(ll x:a)if(x%2!=0)++s;return s;'),
('last_zero','search',lambda a:max([i for i,x in enumerate(a) if x==0],default=-1),'r=-1\nfor i,x in enumerate(a):\n    if x==0:r=i\nreturn r','ll r=-1;for(size_t i=0;i<a.size();++i)if(a[i]==0)r=i;return r;'),
('range_width','arrays',lambda a:max(a)-min(a) if a else 0,'if not a:return 0\nlo=hi=a[0]\nfor x in a:\n    lo=min(lo,x)\n    hi=max(hi,x)\nreturn hi-lo','if(a.empty())return 0;ll lo=a[0],hi=a[0];for(ll x:a){lo=std::min(lo,x);hi=std::max(hi,x);}return hi-lo;'),
('positive_sum','iteration',lambda a:sum(x for x in a if x>0),'s=0\nfor x in a:\n    if x>0:s+=x\nreturn s','ll s=0;for(ll x:a)if(x>0)s+=x;return s;'),
('negative_sum','iteration',lambda a:sum(x for x in a if x<0),'s=0\nfor x in a:\n    if x<0:s+=x\nreturn s','ll s=0;for(ll x:a)if(x<0)s+=x;return s;'),
('zero_count','iteration',lambda a:a.count(0),'s=0\nfor x in a:\n    if x==0:s+=1\nreturn s','ll s=0;for(ll x:a)if(x==0)++s;return s;'),
('descending_pairs','arrays',lambda a:sum(x>y for x,y in zip(a,a[1:])),'s=0\nfor i in range(1,len(a)):\n    if a[i-1]>a[i]:s+=1\nreturn s','ll s=0;for(size_t i=1;i<a.size();++i)if(a[i-1]>a[i])++s;return s;'),
('nonzero_count','iteration',lambda a:sum(bool(x) for x in a),'s=0\nfor x in a:\n    if x!=0:s+=1\nreturn s','ll s=0;for(ll x:a)if(x!=0)++s;return s;'),
('sum_cubes','iteration',lambda a:sum(x**3 for x in a),'s=0\nfor x in a:s+=x*x*x\nreturn s','ll s=0;for(ll x:a)s+=x*x*x;return s;')]
CONTRACTS = dict(zip([t[0] for t in TASKS], ['sum all elements; empty 0','product; empty 1','count positive','count even','sum absolute values','sum squares','first zero index or -1','first positive index or -1','minimum or 0','maximum or 0','count unequal adjacent pairs','count distinct values','lower median or 0','second sorted element or 0 if fewer than two','map x to a+(x mod 3), count a','map x to a+(x mod 3), palindrome 1 or 0','sum using fleet object','count negatives using counter object','maximum prefix sum including empty prefix','XOR of low bits','count negative','count odd','last zero index or -1','max minus min or 0','sum positive values','sum negative values','count zero','count descending adjacent pairs','count nonzero','sum cubes']))
# Partition whole tasks before evaluating. Related tasks still share concepts.
VALIDATION={'product','first_positive','maximum','distinct_count','second_smallest','counter_object'}
TEST={t[0] for t in TASKS[24:]}
def split(task):return 'test' if task in TEST else 'validation' if task in VALIDATION else 'development'
