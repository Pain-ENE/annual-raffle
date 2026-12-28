from pathlib import Path
import json
a=Path(__file__).resolve().parents[1]/'assets'
names='陈星 周雨 林夏 方圆 叶宁 李然 王晨 顾言 蒋航 高原 云溪 陆森'.split()
cfg=dict(theme='THEME_KEY',title='星光同行 · 年度盛典',show='all',rows=[[f'{i:03}',n] for i,n in enumerate(names,1)],prizes=[['三等奖','3','随行保温杯'],['二等奖','2','无线耳机'],['一等奖','1','平板电脑']],preview=True)
stage=(a/'stage.html').read_text(encoding='utf8').replace('LICENSE_HERE',(a.parent/'LICENSE').read_text()).replace('CONFIG_HERE',json.dumps(cfg,ensure_ascii=False).replace('<',r'\u003c'))
demo="""
function startPreview(){
 if(finish)finish()
 lock={};rounds=[];pool=cfg.rows.slice()
 $('board').hidden=$('boardFoot').hidden=true
 $('stage').hidden=$('liveFoot').hidden=false
 display()
}
startPreview()
let horizontal=null
document.addEventListener('pointerdown',e=>{horizontal=busy||e.target.closest('button')||!$('board').hidden?null:e.clientX})
document.addEventListener('pointerup',e=>{
 if(horizontal===null||busy||Math.abs(e.clientX-horizontal)<80)return
 parent.postMessage(e.clientX<horizontal?'next-style':'back-style','*')
})
document.addEventListener('keydown',e=>{
 if(!$('board').hidden||!['ArrowLeft','ArrowRight'].includes(e.key))return
 parent.postMessage(e.key==='ArrowLeft'?'back-style':'next-style','*')
})
addEventListener('message',e=>{
 if(e.source!==parent||!['spin','rub','list','reset'].includes(e.data))return
 startPreview()
 if(e.data==='list'){
  rounds=[{winners:pool.slice(0,3)},{winners:pool.slice(3,5)},{winners:pool.slice(5,6)}]
  historyList()
 }else if(e.data!=='reset'){
  mode=e.data==='spin'?'roll':'scratch';buttonState();$('go').click()
 }
})
"""
stage=stage.replace('</script></html>',demo+'</script></html>')
styles=list(zip(['red','blue','paper','jade','noir','mist'],['鎏金盛典','星轨之夜','幸运票根','青山明月','黑金颁奖礼','晨雾'],['#ec6659','#3f97ff','#e7af53','#3fb39d','#af8854','#a5b8fc']))
s=(a/'gallery-shell.html').read_text(encoding='utf8').replace('STAGE_SOURCE',json.dumps(stage,ensure_ascii=False).replace('<',r'\u003c')).replace('STYLE_LIST',json.dumps(styles,ensure_ascii=False))
(a/'选款手册.html').write_text(s,encoding='utf8')
