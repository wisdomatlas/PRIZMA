from pathlib import Path
import sqlite3, json, re, hashlib, unicodedata, argparse
import pymupdf
p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=Path('.'));p.add_argument('--output',type=Path,default=Path('.'));a=p.parse_args()
root=a.output; (root/'database').mkdir(parents=True,exist_ok=True);(root/'reports').mkdir(exist_ok=True);(root/'public/covers').mkdir(parents=True,exist_ok=True)
files=[]
for n in range(1,5):
 matches=list(a.source.glob(f'Kalbin Zümrüt Tepeleri {n} - *.pdf'))
 if len(matches)!=1: raise SystemExit(f'Cilt {n}: tam bir PDF gerekli: {matches}')
 files.append(matches[0])
# Conservative substitutions observed in volume 3; ambiguous glyphs remain for review.
fix=str.maketrans({'ù':'ğ','ø':'İ','÷':'ğ','ý':'ı','þ':'ş','Ý':'İ','Þ':'Ş','ú':'İ'})
def clean(t,n):
 t=unicodedata.normalize('NFC',t)
 if n==3: t=t.translate(fix)
 lines=t.splitlines(); lines=[x for x in lines if not ('____' in x and (re.search(r'\d',x) or 'Kalbin' in x))]
 return '\n'.join(lines).strip()
tmp=root/'database/kzt.tmp.sqlite';tmp.unlink(missing_ok=True)
c=sqlite3.connect(tmp);c.executescript('''CREATE TABLE books(id INTEGER PRIMARY KEY,filename TEXT,pages INTEGER,sha256 TEXT); CREATE TABLE pages(book_id INTEGER,pdf_page INTEGER,printed_page INTEGER,raw_text TEXT,clean_text TEXT,PRIMARY KEY(book_id,pdf_page)); CREATE TABLE sections(id TEXT PRIMARY KEY,book_id INTEGER,level INTEGER,title TEXT,start_page INTEGER,end_page INTEGER,parent_id TEXT,kind TEXT,body TEXT);''')
report=[]
for n,f in enumerate(files,1):
 with pymupdf.open(f) as d:
  toc=d.get_toc(); c.execute('INSERT INTO books VALUES(?,?,?,?)',(n,f.name,len(d),hashlib.sha256(f.read_bytes()).hexdigest())); texts=[]
  for i,page in enumerate(d,1):
   raw=page.get_text(); t=clean(raw,n);texts.append(t);c.execute('INSERT INTO pages VALUES(?,?,?,?,?)',(n,i,i-1,raw,t))
  d[0].get_pixmap(matrix=pymupdf.Matrix(1.2,1.2),alpha=False).save(root/f'public/covers/{n}.png')
  stack={}; counts={}; index=False
  for j,(level,title,start) in enumerate(toc):
   title=' '.join(title.split()); low=title.casefold(); kind='article'
   if j<2:kind='front'
   elif 'indeks' in low or 'i̇ndeks' in low or 'kaynakların' in low: index=True;kind='index'
   elif index:kind='index'
   elif low=='takdim':kind='preface'
   elif level>1:kind='subsection'
   end=next((x[2]-1 for x in toc[j+1:] if x[0]<=level and x[2]>start),len(d));end=max(start,end)
   sid=f'kzt-{n}-{j+1:03}'; parent=stack.get(level-1);stack[level]=sid
   body='\n\n'.join(texts[start-1:end]);c.execute('INSERT INTO sections VALUES(?,?,?,?,?,?,?,?,?)',(sid,n,level,title,start,end,parent,kind,body));counts[kind]=counts.get(kind,0)+1
  report.append({'volume':n,'pages':len(d),'bookmarks':len(toc),'types':counts,'empty_pages':sum(not t for t in texts),'same_page_bookmarks':sum(toc[i][2]==toc[i-1][2] for i in range(1,len(toc)))})
 c.commit()
assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok';c.close();tmp.replace(root/'database/kzt.sqlite')
(root/'reports/import-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False,indent=2))
