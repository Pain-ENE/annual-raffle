import sys,json,hashlib,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def require(condition,msg):
    if not condition: raise ValueError(msg)
def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def verify(lock,log):
    require(lock==log['lock'] and lock['version']==1,'锁定信息不一致')
    pool=lock['rows'][:]
    import unicodedata
    require(pool and len({unicodedata.normalize('NFKC',r[0]).lower() for r in pool})==len(pool),'编号重复或空名单')
    prizes=lock['prizes']
    require(prizes and all(p[0] and int(p[1])>0 for p in prizes) and sum(int(p[1]) for p in prizes)<=len(pool),'奖项无效')
    rounds=log['rounds']
    require(len(rounds)<=len(prizes),'轮数超限')
    for i,r in enumerate(rounds):
        expected=[]
        for x in r['trace']:
            require(type(x)==int and 0<=x<2**32 and len(expected)<int(prizes[i][1]),'非法随机值或多余记录')
            n=len(pool)
            if x>=2**32//n*n: continue
            j=x%n
            expected.append(pool[j])
            pool[j]=pool[-1]
            pool.pop()
        require(expected==r['winners'] and len(expected)==int(prizes[i][1]),'第%d轮回放失败'%(i+1))
    require(len(rounds)==len(prizes),'记录不完整，仅核对了 %s 轮'%len(rounds))
    print('回放一致，%d 轮，%d 人中奖。不能据此证明未重开或随机来源。'%(len(rounds),len(lock['rows'])-len(pool)))
def build(theme,out,title):
    require(theme in ('red','blue','paper','jade','noir','mist'),'模板名称错误')
    cfg=dict(title=title,theme=theme,show='all',demo=True,rows=[['A%03d'%i] for i in range(1,101)],prizes=[['三等奖','3','随行杯'],['二等奖','2','无线耳机'],['一等奖','1','平板电脑']])
    src=(root/'assets/stage.html').read_text(encoding='utf8').replace('LICENSE_HERE',(root/'LICENSE').read_text()).replace('CONFIG_HERE',json.dumps(cfg,ensure_ascii=False).replace('<',r'\u003c'))
    with open(out,'x',encoding='utf8') as f:f.write(src)
def test(path):
    src=Path(path).read_text(encoding='utf8')
    code=src.split('<script>')[1].split('</script>')[0]
    subprocess.run(['node','--check'],input=code,text=True,check=True)
    js=code[code.index('function check'):code.index('let mode=cfg')]+code[code.index('function pick'):code.index('function celebrate')]
    conf=src.split('<script id="config" type="application/json">')[1].split('</script>')[0]
    subprocess.run(['node'],input=js+'\nvalidate('+json.dumps(json.loads(conf))+');\n'+(root/'scripts/test.js').read_text(),text=True,check=True)
    print('网页 SHA-256',hashlib.sha256(Path(path).read_bytes()).hexdigest())
if __name__=='__main__':
    try:
        cmd,*args=sys.argv[1:]
        if cmd=='build': build(*args)
        elif cmd=='test':test(*args)
        elif cmd=='verify':verify(*map(read,args))
        else:raise ValueError('build / test / verify')
    except Exception as e:sys.exit('未通过：'+str(e))
