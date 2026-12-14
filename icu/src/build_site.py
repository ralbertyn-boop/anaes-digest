import re, html, json, sys
md=open(sys.argv[1] if len(sys.argv)>1 else 'src/digest-2026-12.md').read()
J={'ICM':('Intensive Care Medicine','a'),'AJRCCM':('AJRCCM','b'),'CCM':('Critical Care Medicine','n'),'CC':('Critical Care','e'),'AIC':('Annals of Intensive Care','g'),'NEJM':('NEJM','x'),'LANCET':('The Lancet','y')}
TAGS='|'.join(sorted(J,key=len,reverse=True))
def inline(s):
    s=html.escape(s,quote=False)
    s=re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)',lambda m:f'<a href="{m.group(2)}" target="_blank" rel="noopener">{m.group(1)}</a>',s)
    s=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
    s=re.sub(r'\*(.+?)\*',r'<em>\1</em>',s)
    return s
def chip(t):
    n,c=J[t]; return f'<span class="j j-{c}"><i></i>{html.escape(n)}</span>'
parts=re.split(r'^## (.+)$',md,flags=re.M)
intro=parts[0]; secs=[(parts[i].strip(),parts[i+1]) for i in range(1,len(parts),2)]
takeaways=[];sections=[];also='';notcov=''
for name,body in secs:
    if name=='Top takeaways':
        for l in body.strip().split('\n'):
            m=re.match(r'- \*\*(.+?) \[('+TAGS+r')\]:\*\* (.+)',l)
            takeaways.append((m.group(1),m.group(2),m.group(3)))
    elif name.startswith('Also in'): also=body
    elif name=='Not covered': notcov=body
    else:
        items=[]
        for blk in body.strip().split('\n\n'):
            lines=blk.split('\n')
            m=re.match(r'\*\*\[('+TAGS+r')\]\*\* \[\*\*(.+?)\*\*\]\((\S+?)\)(.*)$',lines[0])
            tag,title,url,rest=m.groups()
            items.append(dict(tag=tag,title=title,url=url,meta=rest.strip(),text=' '.join(lines[1:])))
        sections.append((name,items))
n_items=sum(len(i) for _,i in sections)
slug=lambda s:re.sub(r'[^a-z]+','-',s.lower()).strip('-')
# HTML pieces
tk=''.join(f'<li data-j="{J[t][1]}"><span class="dot d-{J[t][1]}" title="{html.escape(J[t][0])}"></span><div><strong>{inline(h)}:</strong> {inline(x)}</div></li>' for h,t,x in takeaways)
topics=''.join(f'<a href="#{slug(n)}">{html.escape(n.split(":")[0])}</a>' for n,_ in sections)
secs_html=''
for name,items in sections:
    li=''
    for it in items:
        meta=inline(it['meta'].strip('() ').strip()) if it['meta'].startswith(' (') or it['meta'].startswith('(') else inline(it['meta'])
        kind=''
        mk=re.match(r'^(Editorial|Science letter|Guideline|Core topic|Research communication|Pro-con|Review|Position paper|Scoping review) — (.+)$',it['title'])
        if mk: kind,it['title']=mk.group(1),mk.group(2); it['title']=it['title'][0].upper()+it['title'][1:]
        kh=f'<span class="kind">{kind.lower() if kind!="Pro-con" else "pro–con debate"}</span>' if kind else ''
        li+=(f'<article class="item" data-j="{J[it["tag"]][1]}" data-id="{html.escape(it["url"])}" data-jn="{html.escape(J[it["tag"]][0])}">'
             f'<header><div class="tags">{chip(it["tag"])}{kh}<button class="save" type="button" aria-pressed="false" aria-label="Save article"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3.5h12v17l-6-4.2-6 4.2z"/></svg><span>Save</span></button></div><h3><a href="{it["url"]}" target="_blank" rel="noopener">{inline(it["title"])}</a></h3>'
             f'<p class="meta">{meta}</p></header><p>{inline(it["text"])}</p></article>')
    secs_html+=f'<section id="{slug(name)}" class="topic"><h2>{html.escape(name)} <span class="count">{len(items)}</span></h2>{li}</section>'
also_html=''.join(f'<li data-j="{J[m.group(1)][1]}">{chip(m.group(1))} {inline(m.group(2))}</li>' for m in re.finditer(r'- \*\*\[('+TAGS+r')\]\*\* (.+)',also))
nc_html=''.join(f'<li>{inline(l[2:])}</li>' for l in notcov.strip().split('\n'))
intro_paras=[p for p in intro.strip().split('\n\n')]
about=''.join(f'<p>{inline(p)}</p>' for p in intro_paras[1:])
filters=''.join(f'<button class="f" data-j="{c}" aria-pressed="false"><i class="d-{c}"></i>{html.escape(n)}</button>' for t,(n,c) in J.items())
tpl=open('src/site_template.html').read()
out=(tpl.replace('{{TAKEAWAYS}}',tk).replace('{{TOPICS}}',topics).replace('{{SECTIONS}}',secs_html)
     .replace('{{ALSO}}',also_html).replace('{{NOTCOVERED}}',nc_html).replace('{{ABOUT}}',about)
     .replace('{{FILTERS}}',filters).replace('{{N}}',str(n_items)))
if not also_html.strip():  # ALSO_EMPTY: drop the empty 'Also in these issues' section
    import re as _re
    out=_re.sub(r'\s*<section id="also">.*?</section>','',out,count=1,flags=_re.S)
open('site/index.html','w').write(out)
print(n_items,len(sections),len(takeaways))

# MIRROR: also publish the app inside the main site at /icu/ (anaes-digest.netlify.app/icu/)
import shutil, os
dst=os.path.join('..','site','icu'); os.makedirs(dst,exist_ok=True)
for f in os.listdir('site'): shutil.copy2(os.path.join('site',f),os.path.join(dst,f))
print('mirrored to',dst)
