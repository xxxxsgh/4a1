import json,sys,urllib.request,concurrent.futures as c,subprocess
def j(u): return json.loads(subprocess.check_output(['curl','-s','-m','20',u]))
def g(a):
    f=j('https://api.polyhaven.com/files/'+a);o=[]
    for k,s in (('Diffuse','diff'),('nor_gl','nor'),('arm','arm')):
        if k in f: 
            u=f[k]['1k']['jpg']['url']; subprocess.run(['curl','-s','-m','40','-o',f'tex/{a}_{s}.jpg',u]); o.append(s)
    return a,o
with c.ThreadPoolExecutor(12) as e:
    for r in e.map(g,sys.argv[1:]): print(*r)
