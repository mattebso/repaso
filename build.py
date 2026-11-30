#!/usr/bin/env python3
"""Parse `es :: en` lines from the Spanish Obsidian vault into cards.json, then git push."""
import os,re,json,hashlib,subprocess,sys
V=os.path.expanduser("~/Library/Mobile Documents/iCloud~md~obsidian/Documents/Spanish"); R=os.path.dirname(os.path.abspath(__file__))
# iCloud evicts files to 'dataless'; reads then fail with EDEADLK. Download each file first.
for root,_,fs in os.walk(V):
    for f in fs:
        if f.endswith('.md'): subprocess.run(['brctl','download',os.path.join(root,f)])
import time; time.sleep(5)
cards={}
for root,_,fs in os.walk(V):
    if "/_system" in root or "/." in root: continue
    for f in fs:
        if not f.endswith(".md"): continue
        rel=os.path.relpath(os.path.join(root,f),V)
        for line in open(os.path.join(root,f),encoding="utf-8"):
            m=re.match(r"^\s*[-*]?\s*(.+?)\s*::\s*(.+?)\s*$",line)
            if not m or "`" in line: continue
            es,en=m.group(1),m.group(2)
            d=re.search(r"\((\d{4}-\d\d-\d\d)\)",en); en=re.sub(r"\s*\(\d{4}-\d\d-\d\d\)","",en)
            k=hashlib.sha1(es.lower().encode()).hexdigest()[:10]
            cards[k]={"id":k,"es":es,"en":en,"src":rel[:-3],"date":d.group(1) if d else ""}
json.dump(sorted(cards.values(),key=lambda c:c["date"]),open(R+"/cards.json","w"),ensure_ascii=False,indent=1)
print(len(cards),"cards")
if "--push" in sys.argv:
    subprocess.run("git add -A && git commit -qm 'update cards' && git push -q",shell=True,cwd=R)
