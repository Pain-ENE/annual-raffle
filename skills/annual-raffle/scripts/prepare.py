"""Read the two-sheet form or structured agent input without external dependencies."""
import base64,json,sys,zipfile,re,posixpath,unicodedata,hashlib
import xml.etree.ElementTree as ET
from pathlib import Path
from raffle import require,root,read
themes=['red','blue','paper','jade','noir','mist']
names=['鎏金盛典','星轨之夜','幸运票根','青山明月','黑金颁奖礼','晨雾']
def theme_key(value):
    s=str(value).strip().rstrip('号')
    if s in themes:return s
    if s in names:return themes[names.index(s)]
    require(s.isdigit() and 1<=int(s)<=6,'请选择 01 至 06 号模板')
    return themes[int(s)-1]
def form(path):
    with zipfile.ZipFile(path) as z:
        require(sum(x.file_size for x in z.infolist())<=40*1024**2,'表格解压后过大')
        def xml(name):
            b=z.read(name)
            require(b'<!DOCTYPE' not in b.upper(),'不支持此 XML')
            return ET.fromstring(b)
        def string(el):return ''.join(t.text or '' for t in el.iterfind('.//{*}t'))
        ss=[string(x) for x in xml('xl/sharedStrings.xml')] if 'xl/sharedStrings.xml' in z.namelist() else []
        rel={x.get('Id'):x.get('Target') for x in xml('xl/_rels/workbook.xml.rels')}
        sheets={}
        for sh in xml('xl/workbook.xml').findall('.//{*}sheet'):
            rid=next(v for k,v in sh.attrib.items() if k.endswith('}id'))
            sheets[sh.get('name')]=posixpath.normpath(posixpath.join('xl',rel[rid])).lstrip('/')
        def table(name,head):
            require(name in sheets,'未找到 '+name+'，请识别用户实际表头后整理输入')
            out=[]
            for row in xml(sheets[name]).iterfind('.//{*}row'):
                n=int(row.get('r'))
                if n<8:continue
                vals={}
                for c in row.findall('{*}c'):
                    col=re.sub('[0-9]','',c.get('r'))
                    require(c.find('{*}f') is None and c.get('t')!='e',name+str(n)+' 行含公式或错误，请核对实际值')
                    v=c.findtext('{*}v','')
                    if c.get('t')=='s':v=ss[int(v)]
                    if c.get('t')=='inlineStr':v=string(c)
                    if v.strip():
                        require(col in 'BCD' and len(col)==1,name+str(n)+' 行有额外列，请核对')
                        vals[col]=v.strip()
                r=[vals.get(k,'') for k in 'BCD']
                if n==8:require(r==head,name+' 表头改变，请按实际列解析')
                elif vals:out.append(r)
            return out
        return dict(rows=table('参与名单',['唯一编号','姓名','部门或其他标识（可选）']),prizes=table('奖项设置',['奖项名称','中奖人数','奖品名称']))
def normalize(data):
    cfg=dict(theme=theme_key(data.get('theme','06')),title=str(data.get('title') or '星光同行 · 年度盛典').strip(),demo=False,prepared=True)
    cfg.update(mode=data.get('mode','roll'),sound=data.get('sound',True),font=data.get('font','auto'),seconds=data.get('seconds',4),accent=data.get('accent',''))
    require(cfg['mode'] in ('roll','scratch') and cfg['font'] in ('auto','sans','serif') and cfg['seconds'] in (2,4,7) and type(cfg['sound']) is bool,'请检查开奖方式、字体、时长和音效')
    require(not cfg['accent'] or re.fullmatch('#[a-fA-F0-9]{6}',cfg['accent']),'按钮颜色须为六位十六进制色值')
    rows=[];ids=set();prizes=[];errors=[]
    def clean(s):return '' if s is None else str(s).strip()
    for i,r in enumerate(data.get('rows',[]),1):
        if isinstance(r,str):r=[r]
        require(isinstance(r,list) and 1<=len(r)<=3,'名单第%d条列数错误'%i)
        code,name,dept=([clean(x) for x in r]+['',''])[:3]
        key=unicodedata.normalize('NFKC',code or name).lower()
        if not key:errors.append('名单第%d条需要编号或姓名'%i)
        elif key in ids:errors.append('名单第%d条编号或姓名重复，请提供不同编号'%i)
        ids.add(key)
        rows.append([code or name,name if code else '',dept])
    if not rows:errors.append('请提供参与名单')
    for i,p in enumerate(data.get('prizes',[]),1):
        require(isinstance(p,list) and 1<=len(p)<=3,'奖项格式不正确')
        label,count,gift=([clean(x) for x in p]+['',''])[:3]
        if not label:errors.append('第%d轮缺奖项名称'%i)
        if not re.fullmatch('[1-9][0-9]*',count):errors.append((label or '第%d轮'%i)+'需要中奖人数（正整数）')
        if not gift:errors.append((label or '第%d轮'%i)+'缺奖品名称，可填不展示')
        prizes.append([label,count,'' if gift=='不展示' else gift])
    if not prizes:errors.append('请提供每个奖项的人数与奖品')
    require(not errors,'；'.join(errors[:12]))
    require(sum(int(p[1]) for p in prizes)<=len(rows),'总名额超过参与人数，请调整')
    require(cfg['title'] and len(cfg['title'])<=50,'标题须为1至50字')
    show=data.get('show','auto')
    require(show in ('auto','first','last','all'),'展示模式错误')
    if show=='last':require(all(r[1] for r in rows),'仅显示姓名时每人均需有姓名')
    public=[(r[0] if show=='first' else r[1] if show=='last' else ' · '.join(x for x in r[:3 if show=='all' else 2] if x)) for r in rows]
    require(len(set(public))==len(rows),'大屏显示有重名，请改用编号')
    cfg.update(rows=[[r[0],v] for r,v in zip(rows,public)],show='last',prizes=prizes)
    require(all(len(v)<=80 and not re.search(r'[\x00-\x1f\ufffd]',v) for r in cfg['rows']+prizes for v in r),'字段过长或含控制字符')
    for k in ['logo','back']:
        if data.get(k):
            b=Path(data[k]).read_bytes()
            typ='png' if b.startswith(b'\x89PNG\r\n\x1a\n') else 'jpeg' if b.startswith(b'\xff\xd8\xff') else 'webp' if b[:4]==b'RIFF' and b[8:12]==b'WEBP' else ''
            require(typ and len(b)<=5242880,'请使用 5 MB 以内的 PNG、JPEG 或 WebP')
            cfg[k]='data:image/'+typ+';base64,'+base64.b64encode(b).decode()
    return cfg
def generate(data,out):
    c=normalize(data)
    stage=(root/'assets/stage.html').read_text(encoding='utf8')
    require(hashlib.sha256(stage.encode('utf8')).hexdigest() ==
            '1dbf29963f6c63f91ced90e442119331a1e1cd8e28da6e3b8091c91dca641f94',
            '模板与已审计版本不一致，请核对来源和变更')
    html=stage.replace('LICENSE_HERE',(root/'LICENSE').read_text()).replace('CONFIG_HERE',json.dumps(c,ensure_ascii=False).replace('<',r'\u003c'))
    dst=Path(out);report=dst.with_suffix('.审计.md')
    require(not dst.exists() and not report.exists() and dst.suffix=='.html','请指定新的 .html 文件名')
    with dst.open('x',encoding='utf8') as f:f.write(html)
    content=dst.read_bytes()
    saved=content.decode('utf8').replace('\r\n','\n')
    require(saved==html,'网页写入不完整')
    marker='<script id="config" type="application/json">'
    payload=saved.partition(marker)[2].partition('</script>')[0]
    require(json.loads(payload)==c,'输出与已核对的名单或奖项配置不一致')
    checks='静态检查通过。已核对模板摘要、名单唯一性、展示冲突、名额及写入的活动配置。未执行网页脚本，未进行浏览器实测。'
    left=len(c['rows'])
    summary=['# 年会抽奖 · 开场前检查','模板 %02d %s，%d 人，%d 轮。'%(themes.index(c['theme'])+1,names[themes.index(c['theme'])],left,len(c['prizes']))]
    for i,(label,count,gift) in enumerate(c['prizes'],1):
        summary.append('    第%d轮  %s  %s 位  %s  轮前剩余者本轮入选概率 %s/%s'%(i,label,count,gift or '不展示奖品',count,left))
        left-=int(count)
    summary.append('默认揭晓方式为'+('滚动' if c['mode']=='roll' else '刮刮乐')+'，音效'+('开启' if c['sound'] else '关闭')+'。每轮先生成并记录获奖结果，再播放动效。刮除范围、音效与提前揭晓都不参与随机选取。')
    summary.extend([checks,'网页 SHA-256  '+hashlib.sha256(content).hexdigest(),'每个唯一编号一个资格。每次使用浏览器安全随机源取 32 位无符号整数。在剩余 n 人时，仅接受小于 floor(2³²/n) × n 的数。每种余数出现次数相同，故随机源均匀独立时，下标等概率。用池末位补位后删除末位，跨轮不放回。动画在抽取后显示。','由见证人核对名单、保管首轮前的 lock.json。每轮导出记录，最后将完整 audit-N.json 和原锁定文件交给智能体回放。文件含个人信息，限制访问。刷新会清空进度。回放可检查一致性，无法证明名单真实、随机值未伪造或没有重开。'])
    report.write_text('\n\n'.join(summary),encoding='utf8')
    print(summary[1],checks)
if __name__=='__main__':
    try:
        src=sys.argv[1]
        d=form(src) if src.lower().endswith('.xlsx') else read(src)
        if len(sys.argv)>3:
            changes=read(sys.argv[3])
            for index,gift in changes.pop('gifts',{}).items():
                require(1<=int(index)<=len(d['prizes']),'奖品轮次错误')
                prize=d['prizes'][int(index)-1]
                prize[2:]=[gift]
            d.update(changes)
        generate(d,sys.argv[2])
    except Exception as exc:sys.exit('未完成：'+str(exc))
