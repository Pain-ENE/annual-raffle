const assert=require('node:assert/strict')
const rows=parse('工号,姓名\n001,陈晨\n002,陈晨\n003,李林')
assert.equal(rows[0][0],'001')
let c={rows,title:'测试',prizes:[['奖','3']],show:'first'}
validate(c)
assert.throws(()=>validate({...c,show:'last'}))
assert.throws(()=>validate({...c,rows:rows.concat(rows)}))
assert.throws(()=>validate({...c,prizes:[['奖','4']]}))
let seq=[4294967295,4294967294,0,1],trace=[]
const crypto={getRandomValues(a){a[0]=seq.shift();return a}}
assert.equal(pick(rows,trace)[0],'003')
assert.equal(trace.length,2)
assert.equal(pick(rows,trace)[0],'001')
assert.equal(pick(rows,trace)[0],'002')
assert.equal(rows.length,0)
console.log('通过：前导零、重名、重复编号、超额、拒绝边界、全员不重复')
