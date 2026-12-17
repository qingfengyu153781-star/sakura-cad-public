import {readFile,realpath} from 'node:fs/promises'
import {execFile} from 'node:child_process'
import {promisify} from 'node:util'
import {fileURLToPath} from 'node:url'
import path from 'node:path'
export const name='sakura-cad'
export const inject=['tools','skills']
const root=fileURLToPath(new URL('.',import.meta.url))
const standard="Sakura 公开版 室内 CAD 制作标准｜输出仅为审图校样，非施工发行版。配合对照图、家具数据库和项目资料库使用，效果更佳。先核实资料来源、尺寸和视向，缺失信息标为试配。\n1. 先核对平面原始资料、毫米单位、净面、方向、层高及洞口；参考图只借鉴表现，不能搬用尺寸与布局。仅支持正交矩形房间；斜墙、曲墙、梁柱、错层另行人工处理。未知参数标为试配，不伪造实测值。\n2. 默认四类平面加八张有实际内容的立面，按用户明确范围调整。禁止轴号圆圈、贯穿轴线和家具平面正文的立面索引。保留真实尺寸链。不得以大样或空墙凑页。\n3. 优先选用有来源且视向、尺寸匹配的家具，不拉伸、不用文字或空框冒充。按用途补柜门分缝、木纹、织物、展示架、灯具和桌面陈设，避免重复堆饰。补台面物品不等于另增岛台。核对朝向、前后遮挡、桌腿间透空与越墙越顶。\n4. 逐墙反查家具平面：落地件、固定架、台面物品与门窗位置相符；高位投影用虚线，重合层注明标高。整页和局部都看，检查压线、尺寸数字、失效引用、空场景、素材回退和自动观察线。发现问题改源图再出图，不涂改截图。\n5. 冻结用户认可页。局改用 revise，核对联动页与四格式指纹；遇 FROZEN_CHANGE 不自行扩大授权。新项目用 publish。核对 DWG 重开、DXF、PNG、PDF、书签和归档；预览不等于原生交付。\n6. 人工复核：真实家具型号、柜门五金行程、拉椅后净距、固定与加工节点、设备开孔、排烟、给排水、防水检修、材料色差、纹理方向、现场收口、实际打印和施工审批。交付逐项列出未核事项。机器零错误不代表视觉认可或施工批准。"
const descriptions={
 intake:'室内项目输入：房间净面、洞口配对、标高与资料边界',
 layout:'家具选型、布置与门扇、通道避让',
 draw:'平面、立面、视向、材质及遮挡出图',
 review:'按制图标准检查纸样、失效引用及图文压线',
 revise:'冻结已认可页、局部修改及版本回归',
 publish:'原生回读、四格式归档及人工复查边界'
}
const candidates=Object.entries(descriptions).map(([id,description])=>({name:'sakura-'+id,description,provider:name,source:'bundled',rank:600,invocation:{modelInvocable:true,userInvocable:true},resourceBase:{kind:'directory',path:root},locator:new URL('./skills/'+id+'/SKILL.md',import.meta.url)}))
async function execute(args,exec){
 const action=args.action
 if(!['init','check','generate','preview','publish','revise','help'].includes(action))throw Error('unknown action')
 if(action==='help')return {result:JSON.stringify({standard,skills:candidates.map(c=>c.name),actions:['init','check','generate','preview','publish','revise'],input:'project JSON under session cwd',output:'new folder name'})}
 const cwd=exec?.agent?.session?.header?.cwd || exec?.agent?.cwd
 if(!cwd||!path.isAbsolute(cwd))throw Error('session cwd required')
 const dir=await realpath(cwd)
 if(typeof args.output!=='string'||!(/^[a-zA-Z0-9_一-龥][a-zA-Z0-9_.一-龥-]{0,63}$/u.test(args.output))||args.output.endsWith('.'))throw Error('output: new folder name only')
 const argv=['-B','-E','-s',path.join(root,'engine','run.py'),action,path.join(dir,args.output)]
 if(action!=='init'){
  if(typeof args.project!=='string'||path.isAbsolute(args.project)||!args.project.endsWith('.json'))throw Error('relative project.json required')
  const file=await realpath(path.resolve(dir,args.project));const rel=path.relative(dir,file)
  if(rel.startsWith('..')||path.isAbsolute(rel))throw Error('outside workspace')
  argv.push('--project',file)
  if(action==='revise'){
   if(typeof args.prior!=='string'||!args.prior||path.isAbsolute(args.prior)||!/^E-[16]\d{2}(,E-[16]\d{2})*$/.test(args.allow||''))throw Error('relative prior and comma-separated allow list required')
   const prior=await realpath(path.resolve(dir,args.prior));const diff=path.relative(dir,prior)
   if(!diff||diff.startsWith('..')||path.isAbsolute(diff))throw Error('invalid prior')
   argv.push('--prior',prior,'--allow',...args.allow.split(','))
  }
 }
 try{
  const {stdout}=await promisify(execFile)(process.env.SAKURA_CAD_PYTHON||'python',argv,{cwd:root,shell:false,windowsHide:true,timeout:900000,signal:exec?.signal});return {result:stdout.trim()}
 }catch(e){if(e.stdout?.trim().startsWith('{'))return {result:e.stdout.trim()};throw Error(String(e.stderr||e.message).slice(-900))}
}
export function apply(ctx){
 ctx.skills.registerProvider(()=>({name,list:async()=>candidates,get:async c=>{const entry=candidates.find(v=>v.name===c.name);if(!entry)throw Error('unknown skill');return {...entry,content:standard+'\n\n'+await readFile(entry.locator,'utf8')}}}))
 ctx.tools.register({name:'sakura_cad',description:'Sakura 公开版 室内 CAD。配合对照图、家具数据库和项目资料库使用，效果更佳。先用 help 读制作标准，按阶段加载 sakura-* 技能。默认4平面+8立面，去轴网，家具与陈设平立面互查；冻结认可页，整页及局部审图。仅审图校样，安装、净距与施工审批须人工复核。init 样例，check 预检，generate DXF，preview 预览，publish 四格式，revise 授权局改。使用新目录。',timeoutMs:930000,parameters:{type:'object',required:['action'],additionalProperties:false,properties:{prior:{type:'string',description:'revise 旧出版目录相对路径'},allow:{type:'string',description:'revise 允许变更的图号，逗号分隔'},action:{type:'string',enum:['help','init','check','generate','preview','publish','revise']},project:{type:'string',description:'会话内项目 JSON 相对路径'},output:{type:'string',description:'未使用的单级输出目录名'}}},output:{schema:{type:'object',properties:{result:{type:'string'}},required:['result'],additionalProperties:false},render:(_,v)=>[{type:'text',text:v.result}]},isConcurrencySafe:()=>false,execute})
}
