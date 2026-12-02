"""iPhone engine check: runs Macaron in WebKit (the engine inside Safari on iPhone)
with iPhone 13 and iPhone SE settings, on GitHub's computers.
  - layout check on every main page, sub page and pop-up (edges, overlaps, cut text, see-through bars)
  - search: the fast index must give the same results as checking every food
  - adding a food, the 3D hot pot and drink drawings, glass blur support, page errors
Writes OUT/iphone_report.txt (last line IPHONE ENGINE OK when clean) and OUT/shots/*.jpg.
Usage: python3 tests/iphone/check.py http://localhost:8765/index.html report"""
import json,datetime,sys,os,time
from playwright.sync_api import sync_playwright
URL=sys.argv[1] if len(sys.argv)>1 else "http://localhost:8765/index.html"
OUT=sys.argv[2] if len(sys.argv)>2 else "report"
os.makedirs(OUT+"/shots",exist_ok=True)
K=datetime.date.today().isoformat()
prof={"name":"Mei","sex":"female","age":21,"height":160,"weight":67,"goal":60.5,"activity":"1.2","pace":"-0.5"}
base={"visits":{K:1},"insight":K,"lang":"en","theme":"light","flags":{"m1":1,"tour":1,"nudge":1},"tipSeen":{K:1}}
LINT=r"""(()=>{const W=innerWidth,H=innerHeight,out={edge:[],scrollbar:[],tight:[],overlap:[],seethrough:[],cut:[]};
const cs=e=>getComputedStyle(e);
const clip=e=>{let r=e.getBoundingClientRect();let a={l:r.left,t:r.top,r:r.right,b:r.bottom};for(let p=e.parentElement;p;p=p.parentElement){const s=cs(p);if(s.overflowX!=='visible'||s.overflowY!=='visible'){const q=p.getBoundingClientRect();a={l:Math.max(a.l,q.left),t:Math.max(a.t,q.top),r:Math.min(a.r,q.right),b:Math.min(a.b,q.bottom)}}}a.l=Math.max(a.l,0);a.t=Math.max(a.t,0);a.r=Math.min(a.r,W);a.b=Math.min(a.b,H);return(a.r-a.l>2&&a.b-a.t>2)?a:null};
const vis=e=>{if(e.checkVisibility&&!e.checkVisibility({checkOpacity:true,checkVisibilityCSS:true}))return null;const r=e.getBoundingClientRect();if(r.width<2||r.height<2)return null;return clip(e)};
const name=e=>e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+(e.className&&typeof e.className==='string'?'.'+e.className.trim().split(/\s+/).slice(0,2).join('.'):'')+' '+(e.innerText||e.getAttribute('aria-label')||'').trim().slice(0,30).replace(/\n/g,' ');
const inX=e=>{for(let p=e.parentElement;p;p=p.parentElement){const s=cs(p);if(/(auto|scroll)/.test(s.overflowX)&&p.scrollWidth>p.clientWidth+2)return true}return false};
const scY=e=>{for(let p=e.parentElement;p;p=p.parentElement){const s=cs(p);if(/(auto|scroll)/.test(s.overflowY)&&p.scrollHeight>p.clientHeight+2)return p}return null};
const fx=e=>e.closest('.cheer,.burst,.conf,.spark,.fx,[aria-hidden=true]');
const stk=e=>{for(let p=e;p;p=p.parentElement){const s=cs(p).position;if(s==='sticky'||s==='fixed')return p}return null};
const solid=p=>{const s=cs(p),m=s.backgroundColor.match(/[\d.]+/g)||[];const a=m.length>3?+m[3]:(m.length?1:0);return a>=.97||(s.backdropFilter&&s.backdropFilter.includes('blur(')&&parseFloat(s.backdropFilter.split('blur(')[1])>=10&&a>=.18)};
const card=c=>{const s=cs(c),m=s.backgroundColor.match(/[\d.]+/g)||[];const a=m.length>3?+m[3]:(m.length?1:0);return a>.05||parseFloat(s.borderLeftWidth)>0};
const root=[...document.querySelectorAll('.sheet:not([hidden]) .panel, #sportPop:not([hidden]) .cCard')].filter(e=>vis(e)).pop()||document.querySelector('main')||document.body;
const els=[...root.querySelectorAll('button,a,input,select,textarea,.chip')].filter(e=>!fx(e));
for(const e of els){const r=vis(e);if(!r||inX(e))continue;const R=e.getBoundingClientRect();if(R.width>=W-4)continue;
  if(R.left<8||R.right>W-8)out.edge.push([name(e),Math.round(R.left),Math.round(W-R.right)]);
  const sc=scY(e);if(sc&&sc!==document.scrollingElement&&sc!==document.body){const q=sc.getBoundingClientRect();if(q.right-R.right<6&&q.width<W)out.scrollbar.push([name(e),'in '+name(sc).slice(0,24),Math.round(q.right-R.right)])}
  const c=e.parentElement&&e.parentElement.closest('.card,.cCard,li,.swrow,.bo');if(c&&card(c)){const q=c.getBoundingClientRect();const g=Math.min(R.left-q.left,q.right-R.right);if(g<6&&q.width>R.width+20&&!inX(c))out.tight.push([name(e),'in '+name(c).slice(0,30),Math.round(g)])}}
const texts=[...root.querySelectorAll('h1,h2,h3,h4,p,b,small,span,label,button,strong,em')].filter(e=>!fx(e)&&(e.innerText||'').trim().length>1&&[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim().length>1)).map(e=>[e,vis(e)]).filter(x=>x[1]&&!inX(x[0]));
const ov=(p,q,m)=>Math.min(p.right,q.right)-Math.max(p.left,q.left)>m&&Math.min(p.bottom,q.bottom)-Math.max(p.top,q.top)>m;
const rects=(e,c)=>[...e.getClientRects()].map(r=>({left:Math.max(r.left,c.l),right:Math.min(r.right,c.r),top:Math.max(r.top,c.t),bottom:Math.min(r.bottom,c.b)})).filter(r=>r.right-r.left>1&&r.bottom-r.top>1);
for(let i=0;i<texts.length;i++)for(let j=i+1;j<texts.length;j++){const[a,ca]=texts[i],[b,cb]=texts[j];if(a.contains(b)||b.contains(a))continue;let hit=false;for(const p of rects(a,ca))for(const q of rects(b,cb))if(ov(p,q,4))hit=true;if(!hit)continue;const sa=stk(a),sb=stk(b);if(sa!==sb){const f=!sa?sb:!sb?sa:sa.contains(sb)?sb:sa;if(solid(f))continue;out.seethrough.push([name(a),name(b),'over '+name(f).slice(0,24)]);continue}out.overlap.push([name(a),name(b)])}
out.narrow=[];for(const[e,c]of texts){const s=cs(e);if(e.scrollWidth>e.clientWidth+2&&s.textOverflow==='ellipsis')out.cut.push(name(e));if(/^(B|H3|H4|STRONG)$/.test(e.tagName)&&e.closest('li,.bo,.swrow,.mrRow,.row')){const lh=parseFloat(s.lineHeight)||parseFloat(s.fontSize)*1.25,r=e.getBoundingClientRect(),words=(e.innerText||'').trim().split(/\s+/).length;if(r.height>lh*1.6&&r.width<130&&words<=4)out.narrow.push([name(e),Math.round(r.width)])}}
for(const im of root.querySelectorAll('canvas,img.dpic,.art,svg.fig')){const c=vis(im);if(!c||fx(im))continue;const si=stk(im),p={left:c.l,right:c.r,top:c.t,bottom:c.b};for(const[t,ct]of texts){if(im.contains(t)||t.contains(im)||t.closest('button')?.contains(im))continue;if(!rects(t,ct).some(q=>ov(p,q,6)))continue;const st=stk(t);if(si!==st&&solid(si||st))continue;out.overlap.push(['picture '+name(im),name(t)])}}
for(const k in out)out[k]=[...new Map(out[k].map(x=>[JSON.stringify(x),x])).values()];return out})()"""
PAGES=[("today top","location.hash='today'",0),("today mid","location.hash='today'",700),("today bottom","location.hash='today'",1800),
 ("plan meals","location.hash='plan'",0),("plan exercise","location.hash='plan';setTimeout(()=>document.querySelector('[data-act=planSub][data-v=ex]')?.click(),300)",0),
 ("progress","location.hash='progress'",0),("progress food","location.hash='progress';setTimeout(()=>document.querySelector('[data-act=progTab][data-v=food]').click(),300)",0),("progress body","location.hash='progress';setTimeout(()=>document.querySelector('[data-act=progTab][data-v=body]').click(),300)",0),
 ("me","location.hash='me'",0),("me mac","location.hash='me';setTimeout(()=>setMePg('mac'),300)",0),("me badges","location.hash='me';setTimeout(()=>setMePg('badges'),300)",0),("me ranks","location.hash='me';setTimeout(()=>setMePg('ranks'),300)",0),("me settings","location.hash='me';setTimeout(()=>setMePg('set'),300)",0),("me data","location.hash='me';setTimeout(()=>setMePg('data'),300)",0),("me learn","location.hash='me';setTimeout(()=>setMePg('learn'),300)",0),
 ("add sheet","location.hash='today';setTimeout(()=>document.querySelector('#fab').click(),300)",0),
 ("search","location.hash='today';setTimeout(()=>document.querySelector('[data-act=openDish][data-t=local]').click(),300)",0),
 ("sweet swaps","location.hash='today';setTimeout(()=>{closeSheets(true);sweetG=0;renderSweet();openSheet('#sweetSheet')},300)",0),
 ("sweet swaps ice cream","setTimeout(()=>document.querySelector('[data-act=sweetG][data-i=\"1\"]').click(),200)",0),
 ("sport","closeSheets(true);setTimeout(()=>openSport(today()),300)",0),
 ("mixed rice","closeSport();closeSheets(true);setTimeout(()=>openMixed({from:'build'}),300)",0)]+[
 (f"build {k}",f"closeSheets(true);setTimeout(()=>{{openBuild('{k}');for(const i of {ids})bSet(i,1)}},300)",0) for k,ids in [('yog',"['gy','straw','gran','honey']"),('salad',"['mix','gc','eg','ct','cz']"),('sub',"['ho','tk','eg','let','may']"),('toast',"['wh','bu','fe','av']"),('rice',"['wr','fc','fe','sg','cg']"),('kbbq',"['samg','gprw','kimc','ssmj']"),('drink',"['teh','evap','ice','prl']"),('hotpot',"['btom','fbeef','tofu']")]]+[("progress overview","closeSheets(true);location.hash='progress';setTimeout(()=>document.querySelector('[data-act=progTab][data-v=overview]')?.click(),300)",0),
 ("entry popup","location.hash='today';setTimeout(()=>document.querySelector('[data-act=toggle]')?.click(),400)",0),
 ("calc","closeSheets(true);S.open=null;renderToday();renderCalc();openSheet('#calcSheet')",0),
 ("feel","closeSheets(true);renderFeel();openSheet('#feelSheet')",0),
 ("suggest","closeSheets(true);suggest(['lunch'])",0),
 ("care","closeSheets(true);openCare('skip',2)",0),
 ("ins over","closeSheets(true);openIns('over',300,targets(S.profile),today(),1)",0),
 ("goal","closeSheets(true);location.hash='me';setTimeout(()=>goalOpen(),300)",0),
 ("plan wiz meals","closeSheets(true);location.hash='plan';setTimeout(()=>openPlanWiz('meals'),300)",0),
 ("plan wiz ex","closeSheets(true);setTimeout(()=>openPlanWiz('ex'),300)",0),
 ("cool down","closeSheets(true);location.hash='plan';setTimeout(()=>openCool(S.plan.days.find(d=>d.exercise).exercise,today()),300)",0),
 ("how card","closeSheets(true);location.hash='plan';setTimeout(()=>{document.querySelector('[data-act=planSub][data-v=ex]')?.click();setTimeout(()=>howShow(today(),0),300)},300)",0),
 ("search tray","document.querySelectorAll('#howPop').forEach(x=>x.remove());closeSheets(true);location.hash='today';setTimeout(()=>{document.querySelector('[data-act=openDish][data-t=local]').click();setTimeout(()=>document.querySelector('#flist button')?.click(),400)},300)",0),
 ("profile edit","closeSheets(true);setTimeout(()=>openOnb(),300)",0)]
SETUP="document.querySelectorAll('#onb').forEach(x=>x.hidden=true);for(const n of ['Nasi lemak','Teh tarik','Roti canai']){const f=FOODS.find(x=>x.name.startsWith(n));if(f)day(today()).entries.push(entryOf(f,'lunch'))}day(today()).water=3;saveDay(today());renderToday();genPlan(today(),{start:'today',where:{breakfast:'home',lunch:'out',dinner:'out'},style:'Mostly eating out',budget:'RM10 to RM20',place:'At home, no equipment',equip:['chair','mat'],eqFor:'home',minutes:'30',knees:'no',focus:['auto'],level:'Beginner',diff:'easy'},true)"
SEARCH_QS=["n","na","nas","nasi","nasi lemak","nasi l","noodle","noodles","chicken rice","teh","teh o","kopi o kosong","coke","100 plus","7-eleven","roti canai","mee","mi","tom yam","banh mi","bak kut teh","boat noodle","fruit","buah","hot pot","火锅","叻沙","鸡饭","咖啡","面","ayam","sayur","sup","economy rice","chap fan","bubble tea","ice cream","cake","mora","llaollao","zzzq","kaya toast","milo","yee mee","char kway teow","laksa","sushi","ramen","egg","telur"]
RUN="qs=>qs.map(q=>{document.querySelector('#q').value=q;renderDish();return dList.map(x=>x[1]).join(',')})"
lines=[];bad=0;OUTSIDE=set()
def log(s):
    print(s,flush=True);lines.append(s)
def fail(s):
    global bad
    bad+=1;log("  FAIL "+s)
def open_app(p,dev,theme="light",home=False):
    d=dict(p.devices[dev]);d.pop("default_browser_type",None);d["device_scale_factor"]=2
    if home: d["viewport"]={"width":d["viewport"]["width"],"height":852}   # added to the Home Screen: no Safari bars
    b=p.webkit.launch();c=b.new_context(**d);pg=c.new_page();errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e)[:160]))
    pg.on("request",lambda r:OUTSIDE.add(r.url.split('?')[0][:90]) if not r.url.startswith(("http://localhost","data:","blob:")) and "ytimg.com" not in r.url and "youtube.com" not in r.url else None)
    pf=dict(base,theme=theme)
    pg.add_init_script(f"localStorage.setItem('tingkat:profile',{json.dumps(json.dumps(prof))});localStorage.setItem('tingkat:prefs',{json.dumps(json.dumps(pf))});")
    pg.goto(URL+"#today");pg.wait_for_timeout(3500)
    return b,pg,errs
with sync_playwright() as p:
    log(f"WebKit check | {time.strftime('%Y-%m-%d %H:%M UTC',time.gmtime())}")
    for dev,theme,shots,home in (("iPhone 16","light",True,True),("iPhone 16","light",False,False),("iPhone SE (3rd gen)","light",False,False),("iPhone 16","dark",True,True)):
        b,pg,errs=open_app(p,dev,theme,home)
        ev=lambda c:pg.evaluate("s=>window.__ev(s)",c)
        log(f"\n== {dev} {'Home Screen app' if home else 'in Safari'}, {theme} ({ev('innerWidth')}x{ev('innerHeight')})")
        if theme=="light":
            # ---- add a food the way a person does: open Search, type, tap the food, tap Add ----
            try:
                ev("document.querySelectorAll('#onb').forEach(x=>x.hidden=true)")
                n0=ev("day(today()).entries.length")
                pg.locator("#fab").tap();pg.wait_for_timeout(900)
                pg.locator("[data-act=openDish][data-t=local]:visible").first.tap();pg.wait_for_timeout(1200)
                pg.locator("#q").fill("nasi lemak");pg.wait_for_timeout(700)
                pg.locator("#flist li.drow button[data-act=addDish]").first.tap(timeout=8000);pg.wait_for_timeout(900)
                if shots: pg.screenshot(path=f"{OUT}/shots/flow_food_card.jpg",type="jpeg",quality=55)
                pg.locator("button[data-act=cGo]:visible").first.tap(timeout=8000);pg.wait_for_timeout(1500)
                n1=ev("day(today()).entries.length")
                log(f"  add food by tapping: entries {n0} -> {n1}")
                if n1<=n0: fail("tapping a food and Add did not log it")
                if shots: pg.screenshot(path=f"{OUT}/shots/flow_after_add.jpg",type="jpeg",quality=55)
            except Exception as e: fail("add food: "+str(e)[:200])
            ev("closeSheets(true)");pg.wait_for_timeout(600)
        ev(SETUP)
        if theme=="light":
            # ---- search: index vs checking every food ----
            try:
                ev("closeSheets(true);document.querySelector('[data-act=openDish][data-t=local]').click()");pg.wait_for_timeout(3000)
                ready=ev("hxOk()&&!!HX.tk")
                a=pg.evaluate(f"qs=>window.__ev('('+{json.dumps(RUN)}+')('+JSON.stringify(qs)+')')",SEARCH_QS)
                full=pg.evaluate(f"qs=>window.__ev('(()=>{{const keep=HX;HX=null;try{{return ('+{json.dumps(RUN)}+')('+JSON.stringify(qs)+')}}finally{{HX=keep}}}})()')",SEARCH_QS)
                d=[q for q,x,y in zip(SEARCH_QS,a,full) if x!=y]
                t=ev("(()=>{let w=0;for(const q of ['n','na','nas','nasi','nasi l','noodle','chicken rice','teh']){document.querySelector('#q').value=q;const t=performance.now();renderDish();w=Math.max(w,performance.now()-t)}return w})()")
                log(f"  search: index ready {ready}, {len(SEARCH_QS)} searches, {len(d)} different from checking every food, slowest keystroke {t:.0f} ms")
                if not ready or d: fail(f"search index (different: {d[:5]})")
                if t>150: fail(f"search slow in WebKit: {t:.0f} ms")
            except Exception as e: fail("search: "+str(e)[:160])
            # ---- drawings on canvas (3D hot pot, drink) ----
            for k,ids in (("hotpot","['btom','fbeef','tofu','enoki']"),("drink","['teh','evap','ice','prl']")):
                try:
                    ev(f"closeSheets(true);setTimeout(()=>{{openBuild('{k}');for(const i of {ids})bSet(i,1)}},300)");pg.wait_for_timeout(4500)
                    px=ev("(()=>{const c=document.querySelector('canvas.bpic')||[...document.querySelectorAll('canvas')].filter(c=>c.offsetWidth>100&&!c.classList.contains('spk')).pop();if(!c)return -1;const x=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<x.length;i+=16)if(x[i]>20)n++;return n/(x.length/16)})()")
                    log(f"  {k} drawing: {px*100:.0f}% of the canvas painted")
                    if px<0.08: fail(f"{k} drawing looks empty ({px})")
                    if shots: pg.screenshot(path=f"{OUT}/shots/build_{k}_drawn.jpg",type="jpeg",quality=55)
                except Exception as e: fail(f"{k} drawing: "+str(e)[:160])
            ev("closeSheets(true)");pg.wait_for_timeout(500)
            # ---- glass blur: the style must be accepted (painting it needs a GPU, which these test computers lack) ----
            g=ev("(()=>{const e=document.createElement('div');e.style.cssText='-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px)';document.body.appendChild(e);const s=getComputedStyle(e);const r=(s.backdropFilter||s.webkitBackdropFilter||'');e.remove();return r})()")
            log(f"  glass blur style: {g or 'NOT SUPPORTED'} (accepted; the blur itself is only painted on a real phone, so glass looks see-through in these screenshots)")
            if "blur" not in (g or ""): fail("glass blur not supported")
        # ---- layout on every page ----
        found=0
        for name,code,scroll in (PAGES if theme=="light" else PAGES[:16]):
            n0=len(errs)
            try:
                ev("document.querySelectorAll('.tipPop,#tipPop,.cheer,.toast').forEach(x=>x.remove())");ev(code);pg.wait_for_timeout(1400)
                ev(f"window.scrollTo(0,{scroll});const m=document.querySelector('#main');if(m)m.scrollTop={scroll}");pg.wait_for_timeout(500)
                ev("document.querySelectorAll('.tipPop,#tipPop,.cheer,.toast').forEach(x=>x.remove())")
                r=ev(LINT)
                if shots: pg.screenshot(path=f"{OUT}/shots/{theme}_{name.replace(' ','_')}.jpg",type="jpeg",quality=55)
                c={k:len(v) for k,v in r.items() if k!="narrow" and v}
                if c:
                    found+=sum(c.values());log(f"  layout {name}: {c}")
                    for k,v in r.items():
                        if k!="narrow":
                            for x in v[:3]:log(f"      {k}: {x}")
            except Exception as e: fail(f"{name}: {str(e)[:140]}")
            if len(errs)>n0: fail(f"page error on {name}: {errs[n0:][:2]}")
        if found: fail(f"{found} layout findings on {dev} {theme}")
        else: log(f"  layout: all {len(PAGES) if theme=='light' else 16} pages clean")
        if errs: fail(f"page errors: {errs[:3]}")
        b.close()
    log(f"\noutside websites contacted (YouTube videos the person taps are fine): {sorted(OUTSIDE) or 'none'}")
    if OUTSIDE: fail("the app contacted outside websites (it should work fully offline)")
    log("\n"+("IPHONE ENGINE OK" if not bad else f"IPHONE ENGINE: {bad} problem(s)"))
open(OUT+"/iphone_report.txt","w").write("\n".join(lines)+"\n")
sys.exit(0)
