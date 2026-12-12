"""Rebuild source catalog from supplied PDFs. Usage: python tools/extract_topics.py /path/to/pdfs"""
import fitz, re, json, sys, hashlib, unicodedata, collections, pathlib, csv
BASE=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(__file__).resolve().parents[1]/'data'; OUT.mkdir(exist_ok=True)
rows=[]; audits={}; source=''
def clean(t): return re.sub(r'\s+',' ',t).strip()
def norm(t): return clean(unicodedata.normalize('NFKC',t).casefold().replace('–','-').replace('—','-')).replace(' & ',' and ')
def add(root,path,title,p,code='',kind='topic'):
 title=clean(title); path=[clean(x) for x in path if clean(x)]
 if not title:return
 rows.append(dict(root=root,path=path,title=title,source=source,page=p,code=code,kind=kind))
def doc(name):
 global source
 source=name; d=fitz.open(BASE/name); audits[name]={'pages':len(d),'entries':0};return d
def lines(p):
 return [(clean(''.join(s['text'] for s in l['spans'])), l['spans'][0]['size'],l['bbox'][0],l['bbox'][1],l['spans'][0]['font']) for b in p.get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] if l['spans']]
def blocks(p):
 return [(clean(" ".join("".join(s["text"] for s in l["spans"]) for l in b["lines"])),b["lines"][0]["spans"][0]["size"],b["bbox"][0],b["bbox"][1],b["lines"][0]["spans"][0]["font"]) for b in p.get_text("dict")["blocks"] if "lines" in b and b["lines"] and b["lines"][0]["spans"]]
def spans(p):return [(clean(s['text']),s['size'],s['bbox'][0],s['bbox'][1],s['font']) for b in p.get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for s in l['spans'] if clean(s['text'])]
def eq(a,b):return abs(a-b)<.06
# Java atlas numbered entries
D=doc('Core-and-Advanced-Java-Topic-Atlas.pdf'); nums=[]
for i in range(6,112):
 p=D[i]; chapter=group=code='';
 for t,s,x,y,f in spans(p):
  if eq(s,28):chapter=t
  elif eq(s,15):group=t
  elif re.fullmatch(r'\d{4}',t):code=t
  elif code and eq(s,12.3):add('Java',[chapter,group],t,i+1,code);nums.append(int(code));code=''
print('Java IDs',len(nums),len(set(nums)), 'missing',sorted(set(range(1,2061))-set(nums))[:30])
# Spring checklist
D=doc('spring_spring_boot_complete_topic_checklist.pdf')
for i in range(4,66):
 p=D[i]; area=' '.join(t for t,s,x,y,f in lines(p) if eq(s,24)); group=''
 for t,s,x,y,f in lines(p):
  m=re.match(r'^(\d+\.\d+)\s+(.+)',t)
  if m:group=m[2]
  elif eq(s,11) and x>65 and group:add('Spring & Spring Boot',[area,group],t,i+1)
# Spring guide: bookmarked topics + learning checklist
D=doc('Spring_and_Spring_Boot_Interview_Guide.pdf'); part=''
for level,t,p in D.get_toc():
 if level==1 and re.match(r'Part \d+',t):part=t.split('·',1)[-1].strip()
 if level!=2 or not re.match(r'^\d{3}\s*·',t):continue
 code,title=map(str.strip,t.split('·',1)); add('Spring & Spring Boot',[part],title,p,code)
 active=False
 for txt,s,x,y,f in blocks(D[p-1]):
  if txt=='WHAT TO LEARN':active=True;continue
  if txt=='UNDER THE HOOD':break
  if active and eq(s,10.4):add('Spring & Spring Boot',[part,title],txt,p,kind='subtopic')
# Architecture (longer edition first, then shorter edition with same section/group)
for name,first,last,heading,group_size,item_size in [('Software-Design-Patterns-by-Layer.pdf',2,56,27,18,15),('Software-Architecture-Topics.pdf',1,19,28,15,12.5)]:
 D=doc(name)
 for i in range(first,last):
  p=D[i]; area=' '.join(t for t,s,x,y,f in lines(p) if eq(s,heading)); group=''
  for t,s,x,y,f in (blocks(p) if name=="Software-Architecture-Topics.pdf" else lines(p)):
   if eq(s,group_size):group=t
   elif eq(s,item_size) and group:add('Software Architecture & Patterns',[area,group],t,i+1)
# AI: shared numbered module/topic, matching checklist in both PDFs
for name in ['AI-Full-Stack-Topics.pdf','AI-Full-Stack-Roadmap.pdf']:
 D=doc(name); module=''
 for lev,t,p in D.get_toc():
  if lev==1 and re.match(r'^\d{2}\s',t):module=re.sub(r'^\d{2}\s+','',t)
  if lev!=2 or not re.match(r'^\d{2}\.\d{2}\s',t):continue
  code,title=t.split(maxsplit=1); add('AI Full Stack',[module],title,p,code)
  txt=D[p-1].get_text().splitlines(); active=False; item=[]
  def flush():
   if item:add('AI Full Stack',[module,title],' '.join(item),p,kind='subtopic');item.clear()
  for t in txt:
   t=t.strip()
   if t=='What to learn':active=True;continue
   if t=='Proofs of concept':break
   if active:
    if re.fullmatch(r'0[123]',t):flush()
    else:item.append(t)
  flush()
# interactive maps: use actual checkbox labels, hierarchy based on indentation and previous topic
for name in ['System_Design_LLD_HLD_Theorems_Topic_Map.pdf','Topic_Map_OneNote.pdf']:
 D=doc(name); toc={}; part='';section='';is_ll=name.startswith('System_')
 for lev,t,p in D.get_toc():
  if lev==1:part=re.sub(r'^Part [A-F]:\s*','',re.sub(r'\s*\(\d+\)$','',t))
  if lev==2:toc[p]=(part,re.sub(r'^[A-F]\d+\s+','',re.sub(r'\s*\(\d+\)$','',t)))
 current=None;parent=''; n=0
 for i,p in enumerate(D):
  if i+1 in toc:current=toc[i+1];parent=''
  if not current:continue
  part,section=current; root='System Design' if is_ll or part=='System Design' else 'Data Structures & Algorithms'; group=[part,section]
  for w in p.widgets() or []:
   if not re.fullmatch(r'(r|t|law)\d+',w.field_name or ''):continue
   label=w.field_label; n+=1
   if not label:continue
   # On main map, checkbox left edge for a subtopic is 12 points farther in.
   x=w.rect.x0; sub=is_ll and w.field_name.startswith('r') and (60<x<70 or 326<x<336)
   if sub and parent:add(root,group+[parent],label,i+1,w.field_name,'subtopic')
   else:parent=label;add(root,group,label,i+1,w.field_name)
 print(name,'checkboxes',n)
# AWS: heading and item font, two columns already in reading order
D=doc('AWS_Learning_Topic_Checklist.pdf')
for i in range(1,len(D)):
 area='';last=False
 for t,s,x,y,f in lines(D[i]):
  if eq(s,19):area=(area+' '+t).strip() if last else t;last=True
  elif eq(s,10.5) and area:add('AWS',[area],t,i+1);last=False
  else:last=False
# system design detailed roadmap: 98 numbered sections and bullets
D=doc('System_Design_Mastery_Roadmap-with-topics-list.pdf');phase='';section='';n=0
for i in range(4,len(D)):
 ls=lines(D[i]); combined=[]
 for t,s,x,y,f in ls:
  if combined and combined[-1][0].startswith('\uf0b7') and not t.startswith('\uf0b7') and eq(s,9) and x>=60 and y-combined[-1][3]<16:
   old=combined[-1];combined[-1]=(old[0]+' '+t,old[1],old[2],y,old[4])
  else:combined.append((t,s,x,y,f))
 for t,s,x,y,f in combined:
  if re.match(r'^PHASE \d+\s*[-–]',t):phase=t;continue
  m=re.match(r'^(\d{1,2})\.\s+(.+)',t)
  if m and eq(s,14):section=m[2];add('System Design',['Mastery roadmap',phase],section,i+1,m[1]);n+=1;continue
  if t.startswith('\uf0b7') and len(t)>1 and section:add('System Design',['Mastery roadmap',phase,section],t[1:],i+1,kind='subtopic')
print('Mastery sections',n)
# exact title deduplication across same root for independent topics; contextual subtopics use parent name.
# All occurrences retain provenance and navigation aliases. No fuzzy merging.
bykey={}; nodes={}; source_counts=collections.Counter(); occurrence_counts=collections.Counter()
def ident(t):return hashlib.sha256(t.encode()).hexdigest()[:24]
for r in rows:
 source_counts[r['source']]+=1
 # Merge exact title within root, but subtopic labels in explicit topic contexts keep context.
 k=r['root']+'|'+norm(r['title'])
 if r['kind']=='subtopic':k+='|'+norm(r['path'][-1] if r['path'] else '')
 id=ident(k);r['id']=id
 if id not in nodes:nodes[id]={'id':id,'title':r['title'],'root':r['root'],'sources':[],'path':r['path']}
 n=nodes[id]; n['sources'].append({'file':r['source'],'page':r['page'],'code':r['code'],'path':r['path']})
 occurrence_counts[r['root']]+=1
# tree contains paths and topic IDs, group folders unified by normalized path
roots={}
for r in rows:
 cur=roots.setdefault(r['root'],{'name':r['root'],'children':{},'items':{}})
 for name in r['path']:
  cur=cur['children'].setdefault(norm(name),{'name':name,'children':{},'items':{}})
 cur['items'][r['id']]=r['title']
def tree(n):return {'name':n['name'],'children':[tree(c) for c in n['children'].values()],'items':[{'id':i,'title':t} for i,t in n['items'].items()]}
for f,a in audits.items():a['entries']=source_counts[f];a['unique_pages']=len({r['id'] for r in rows if r['source']==f})
summary={'sources':audits,'roots':dict(collections.Counter(n['root'] for n in nodes.values())),'occurrences':len(rows),'unique':len(nodes),'policy':'Exact normalized title within technology; explicit subtopics also keyed by parent title. All source occurrences retained; no semantic fuzzy merging.'}
json.dump({'tree':[tree(x) for x in roots.values()],'topics':nodes,'audit':summary},open(OUT/'catalog.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(summary,open(OUT/'audit.json','w'),ensure_ascii=False,indent=2)
with open(OUT/'source-coverage.csv','w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['PDF','Page','Technology','Hierarchy','Topic','Source ID','Notebook ID']);w.writerows([r['source'],r['page'],r['root'],' > '.join(r['path']),r['title'],r['code'],r['id']] for r in rows)
expected={'Core-and-Advanced-Java-Topic-Atlas.pdf':2060,'spring_spring_boot_complete_topic_checklist.pdf':1488,'Software-Design-Patterns-by-Layer.pdf':679,'Software-Architecture-Topics.pdf':431,'AI-Full-Stack-Topics.pdf':600,'AI-Full-Stack-Roadmap.pdf':600,'System_Design_LLD_HLD_Theorems_Topic_Map.pdf':3784,'Topic_Map_OneNote.pdf':1474,'AWS_Learning_Topic_Checklist.pdf':434}
for f,expected_count in expected.items():assert source_counts[f]==expected_count,(f,source_counts[f],expected_count)
assert set(nums)==set(range(1,2061))
print(json.dumps(summary,indent=2))
