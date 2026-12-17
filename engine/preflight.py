import sys,json
from pathlib import Path
from model import validate,load
if __name__=='__main__':
 if len(sys.argv)!=3:raise SystemExit('python engine/preflight.py PROJECT.json NEW_REPORT.json')
 try: report=validate(load(sys.argv[1]))
 except (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError) as ex: report={'errors':1,'issues':[{'code':'INVALID_INPUT','detail':str(ex),'severity':'error'}]}
 with Path(sys.argv[2]).open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
 print('errors',report['errors'],'issues',len(report['issues']));sys.exit(int(bool(report['errors'])))