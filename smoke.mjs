import {apply} from '@local/sakura-cad-public'
import assert from 'node:assert/strict'
import {readFile} from 'node:fs/promises'
let provider,tool
apply({tools:{register(def){tool=def}},skills:{registerProvider(fn){provider=fn()}}})
const skills=await provider.list();assert.equal(skills.length,6)
for(const candidate of skills){const item=await provider.get(candidate);assert(item.content.includes(candidate.name));console.log(item.name,item.content.length)}
assert.equal(tool.name,'sakura_cad');const exec={agent:{session:{header:{cwd:process.cwd()}}}}
const call=async(action,output,project)=>JSON.parse((await tool.execute({action,output,project},exec)).result)
const prefix='case'+Date.now();assert.equal((await call('init',prefix)).status,'template');const f=prefix+'/project.json'
await assert.rejects(call('check','../bad',f));await assert.rejects(call('generate',prefix,f));console.log('output traversal and overwrite rejected')
assert.equal((await call('check',prefix+'c',f)).errors,0);const result=await call('generate',prefix+'g',f);assert.equal(result.sheets.length,12);const report=JSON.parse(await readFile(result.report,'utf8'));assert(report.issues.some(i=>i.code==='EMPTY_SCENE'));console.log(result)