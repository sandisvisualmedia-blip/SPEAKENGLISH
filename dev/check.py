#!/usr/bin/env python3
"""Pārbaude pirms publicēšanas. Palaiž: python3 dev/check.py
Ja kāds punkts neizdodas, beidz ar kļūdas kodu 1, un versija netiek publicēta."""
import json, os, re, subprocess, sys, tempfile

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDX = os.path.join(ROOT, "index.html")
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


# ---------- 1. Faili un sintakse ----------
html = open(IDX, encoding="utf-8").read()
scripts = [s for s in re.findall(r"<script>(.*?)</script>", html, re.S) if len(s) > 2000]
check("Galvenais skripts atrasts", len(scripts) == 1)
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(scripts[0] if scripts else "")
r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
check("JavaScript sintakse bez kļūdām", r.returncode == 0, r.stderr.strip()[:300])
r = subprocess.run(["node", "--check", os.path.join(ROOT, "sw.js")], capture_output=True, text=True)
check("Service worker (sw.js) sintakse", r.returncode == 0, r.stderr.strip()[:300])
try:
    man = json.load(open(os.path.join(ROOT, "manifest.json"), encoding="utf-8"))
    icons_ok = all(os.path.exists(os.path.join(ROOT, i["src"])) for i in man["icons"])
    check("manifest.json derīgs un ikonas eksistē", man.get("start_url") and icons_ok)
except Exception as e:
    check("manifest.json derīgs un ikonas eksistē", False, str(e))
check("iPhone ikona un manifest pieslēgti", 'rel="manifest"' in html and "apple-touch-icon" in html
      and os.path.exists(os.path.join(ROOT, "icon-180.png")))
check("Testa āķis ievietojams", "/* ---------- start ---------- */" in html)

# Testam pievienojam piekļuvi iekšējiem datiem (tikai pagaidu kopijā)
test_html = html.replace("/* ---------- start ---------- */",
                         "window.__T={L:()=>L,U:UNITS,st:()=>st,K,start:startLesson,FL,DG:()=>DG,dlg:startDialog,DLG,snd:startSound,SOUNDS,due:srsDue,practice:startPractice};", 1)
tmpdir = tempfile.mkdtemp()
tpath = os.path.join(tmpdir, "index.html")
open(tpath, "w", encoding="utf-8").write(test_html)
for fn in os.listdir(ROOT):
    if fn.endswith((".png", ".json", ".js")):
        try:
            os.symlink(os.path.join(ROOT, fn), os.path.join(tmpdir, fn))
        except FileExistsError:
            pass
URL = "file://" + tpath

ANSWER = """(()=>{const L=__T.L();if(!L||L.phase!=='ans')return 'skip';const e=L.ex[L.i];
 if(e.t==='tip')return 'intro';
 if(e.t==='pair'){document.querySelector('[data-opt="'+e.opts.indexOf(e.it[0])+'"]').click()}
 if(e.t==='speak'){document.querySelector('[data-act=nospeak]').click();return 'speak'}
 if(e.t==='choose'){document.querySelector('[data-opt="'+e.opts.indexOf(e.it[0])+'"]').click()}
 else if(e.t==='listen'){document.querySelector('[data-opt="'+e.opts.indexOf(e.it[1])+'"]').click()}
 else if(e.t==='type'){const t=document.querySelector('#tin');t.value=e.it[0];t.dispatchEvent(new Event('input',{bubbles:true}))}
 else if(e.t==='build'){const w=e.it[0].replace(/[?!.,]/g,'').split(' ');const used=[];w.forEach(x=>{const k=e.tiles.findIndex((y,i)=>y===x&&!used.includes(i));used.push(k);document.querySelector('[data-tile="'+k+'"]').click()})}
 else if(e.t==='match'){e.L.forEach((x,i)=>{document.querySelector('[data-m="L'+i+'"]').click();document.querySelector('[data-m="R'+e.R.indexOf(x)+'"]').click()});return 'match'}
 if(e.t!=='intro'&&e.t!=='tip')document.querySelector('#cta').click();
 return e.t})()"""
CLICK_CTA = "document.querySelector('#cta').click()"


DLG_STEP = """(()=>{const G=__T.DG();if(!G)return 'none';if(G.end)return 'end';
 const nx=document.querySelector('[data-act=dnext]');if(nx){nx.click();return 'next'}
 const op=document.querySelector('[data-act=dopts]');if(op){op.click();return 'showopts'}
 const o=document.querySelector('[data-dopt]');if(o&&G.opts){const k=G.opts.findIndex(x=>x.ok);document.querySelector('[data-dopt="'+k+'"]').click();return 'pick'}
 return 'wait'})()"""


def play_dialog(pg, u, mode):
    try:
        pg.evaluate(f"__T.dlg({u},'{mode}')")
        for _ in range(200):
            r = pg.evaluate(DLG_STEP)
            if r == "end":
                pg.evaluate(CLICK_CTA)
                return True
            if r in ("wait", "none"):
                pg.wait_for_timeout(120)
    except Exception:
        pass
    return False


def play_sound(pg, sid):
    try:
        pg.evaluate(f"__T.snd('{sid}')")
        for _ in range(80):
            if pg.evaluate("!!document.querySelector('.lbody .done')"):
                pg.evaluate(CLICK_CTA)
                return True
            t = pg.evaluate(ANSWER)
            if t != "speak":
                pg.evaluate(CLICK_CTA)
    except Exception:
        pass
    return False


def play_lesson(pg, ui, li):
    try:
        pg.evaluate(f"__T.st().hearts=5;__T.start({ui},{li})")
        for _ in range(150):
            if pg.evaluate("!!document.querySelector('.lbody .done')"):
                pg.evaluate(CLICK_CTA)
                return True
            t = pg.evaluate(ANSWER)
            if t != "speak":
                pg.evaluate(CLICK_CTA)
    except Exception:
        pass
    return False


try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        errs = []

        def new_page(width=375, storage=None):
            ctx = b.new_context(viewport={"width": width, "height": 812}, reduced_motion="reduce")
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route("**/fonts.g*/**", lambda r: r.abort())
            if storage is not None:
                pg.add_init_script("localStorage.setItem('runa2', %s)" % json.dumps(json.dumps(storage)))
            pg.goto(URL)
            pg.wait_for_timeout(400)
            return pg

        # ---------- 2. Saturs ----------
        pg = new_page()
        bad = pg.evaluate("""(()=>{const out=[];__T.U.forEach((u,ui)=>u.l.forEach((l,li)=>{
          if(l.i.length<4)out.push(u.t+'/'+l.t+': mazāk par 4 frāzēm');
          const seen=new Set();l.i.forEach(it=>{
            if(!Array.isArray(it)||it.length!==3||it.some(x=>typeof x!=='string'||!x.trim()))out.push(u.t+'/'+l.t+': bojāta frāze '+JSON.stringify(it));
            if(seen.has(it[0]))out.push(u.t+'/'+l.t+': dubultā frāze '+it[0]);seen.add(it[0])})}));return out})()""")
        check("Saturs: visas frāzes pilnas, bez dublikātiem, ≥4 katrā nodarbībā", not bad, "; ".join(bad)[:400])
        nles = pg.evaluate("__T.FL.length")
        badd = pg.evaluate("""(()=>{const out=[];__T.DLG.forEach(d=>{if(!__T.U[d.u])out.push(d.t+': nav nodaļas');
          d.l.forEach((ln,i)=>{if(ln[0]==='n'){if(!ln[1]||!ln[2])out.push(d.t+' #'+i+': tukša rinda')}
            else if(ln[0]==='m'){if(!ln[1][0]||!ln[1][1]||ln[2].length<2||ln[2].some(w=>!w[0]||!w[1]||w[0]===ln[1][0]))out.push(d.t+' #'+i+': bojāta atbilde')}
            else out.push(d.t+' #'+i+': nezināms tips')})});return out})()""")
        check("Sarunas: visas rindas un atbilžu varianti pilni", not badd, "; ".join(badd)[:400])
        badp = pg.evaluate("""(()=>{const out=[];__T.U.forEach(u=>u.l.forEach(l=>l.i.forEach(it=>{const r=it[2].replace(/\\{(th|dh|w|ae)\\}/g,'');if(/[{}]/.test(r))out.push(it[2]);
          const en=it[0].toLowerCase();if(/\\bth/.test(en)&&!/\\{(th|dh)\\}/.test(it[2]))out.push('trūkst th: '+it[0]);if(/\\bw(?!ho)/.test(en)&&!/\\{w\\}/.test(it[2]))out.push('trūkst w: '+it[0])})));return out})()""")
        check("Izruna: th un w vārdiem ir pareizā atzīme (nevis „ze”, „s”, „v”)", not badp, "; ".join(badp)[:400])

            # ---------- 3. Pirmā atvēršana ----------
        errs.clear()
        vis = pg.evaluate("document.querySelector('[data-ob=\"1\"]')!==null")
        pg.evaluate("document.querySelector('[data-ob=\"1\"]').click()")
        pg.fill("#obn", "Tests")
        pg.evaluate("document.querySelector('[data-ob=\"2\"]').click()")
        pg.evaluate("document.querySelector('[data-ob=\"3\"]').click()")
        pg.wait_for_timeout(300)
        check("Iepazīšanās ekrāns un vārda ievade strādā",
              vis and pg.evaluate("__T.st().onboard&&__T.st().name==='Tests'") and not errs, "; ".join(errs)[:300])

        # ---------- 4. Nepareiza atbilde un sirsniņas ----------
        errs.clear()
        pg.evaluate("__T.st().hearts=5;__T.start(0,0)")
        for _ in range(40):
            t = pg.evaluate("__T.L().ex[__T.L().i].t")
            if t in ("choose", "listen"):
                break
            pg.evaluate(ANSWER); pg.evaluate(CLICK_CTA)
        before = pg.evaluate("__T.st().hearts"); exlen = pg.evaluate("__T.L().ex.length")
        pg.evaluate("""(()=>{const L=__T.L(),e=L.ex[L.i];const ans=e.t==='choose'?e.it[0]:e.it[1];
          document.querySelector('[data-opt="'+e.opts.findIndex(o=>o!==ans)+'"]').click();document.querySelector('#cta').click()})()""")
        check("Nepareiza atbilde: −1 sirsniņa, sarkanais panelis, jautājums atkārtojas",
              pg.evaluate("__T.st().hearts") == before - 1 and pg.evaluate("document.querySelector('#lfoot').classList.contains('bad')")
              and pg.evaluate("__T.L().ex.length") == exlen + 1 and not errs, "; ".join(errs)[:300])
        pg.evaluate("__T.st().hearts=1")
        pg.evaluate(CLICK_CTA)
        for _ in range(40):
            t = pg.evaluate("__T.L()&&__T.L().ex[__T.L().i].t")
            if t in ("choose", "listen"):
                break
            pg.evaluate(ANSWER); pg.evaluate(CLICK_CTA)
        pg.evaluate("""(()=>{const L=__T.L(),e=L.ex[L.i];const ans=e.t==='choose'?e.it[0]:e.it[1];
          document.querySelector('[data-opt="'+e.opts.findIndex(o=>o!==ans)+'"]').click();document.querySelector('#cta').click();document.querySelector('#cta').click()})()""")
        check("Sirsniņas beidzas: parādās „Sirsniņas beigušās” logs",
              "Sirsniņas beigušās" in pg.evaluate("document.querySelector('#mbox').innerText") and not errs)
        pg.evaluate("document.querySelector('[data-act=leave]').click()")

        # ---------- 5. Visas nodarbības līdz galam ----------
        errs.clear()
        failed = []
        lessons = pg.evaluate("__T.FL")
        for ui, li in lessons:
            if not play_lesson(pg, ui, li):
                failed.append(f"{ui+1}.{li+1}")
        check(f"Visas {nles} nodarbības izspēlējamas līdz beigām bez kļūdām",
              not failed and not errs, ("neizdevās: " + ", ".join(failed) + " " + "; ".join(errs))[:400])
        errs.clear()
        failed = []
        for d in pg.evaluate("__T.DLG.map(d=>d.u)"):
            for mode in ("read", "listen", "speak"):
                if not play_dialog(pg, d, mode):
                    failed.append(f"{d+1}:{mode}")
        check("Visas sarunas izejamas visos 3 līmeņos (lasot, pēc dzirdes, runājot)", not failed and not errs,
              ("neizdevās: " + ", ".join(failed) + " " + "; ".join(errs))[:400])
        errs.clear()
        failed = [x for x in pg.evaluate("__T.SOUNDS.map(x=>x.id)") if not play_sound(pg, x)]
        check("Izrunas skola: visas 6 skaņas izejamas", not failed and not errs, (", ".join(failed) + " " + "; ".join(errs))[:300])
        errs.clear()
        pg.evaluate("Object.values(__T.st().srs).forEach(r=>r.d='2000-01-01');__T.st().mist={}")
        pg.evaluate("document.querySelector('[data-tab=path]').click()")
        due_ok = pg.evaluate("__T.due().length>0&&!!document.querySelector('.card.srs')")
        pg.evaluate("__T.practice()")
        rev_ok = False
        for _ in range(80):
            if pg.evaluate("!!document.querySelector('.lbody .done')"):
                pg.evaluate(CLICK_CTA); rev_ok = True; break
            t = pg.evaluate(ANSWER)
            if t != "speak":
                pg.evaluate(CLICK_CTA)
        check("Atkārtošana: aizmirstie vārdi parādās un atkārtošanu var izspēlēt", due_ok and rev_ok and not errs, "; ".join(errs)[:300])
        st = pg.evaluate("__T.st()")
        check("XP, dzintari un progress saglabājas", st["xp"] > 0 and len(st["done"]) == nles and st["amber"] > 50)
        pg.reload(); pg.wait_for_timeout(500)
        check("Progress paliek pēc lapas pārlādes", pg.evaluate("Object.keys(__T.st().done).length") == nles)

        # ---------- 6. Visas cilnes ----------
        errs.clear()
        empty = []
        for tab in ["path", "words", "league", "teacher", "shop", "profile"]:
            pg.evaluate(f"document.querySelector('[data-tab={tab}]')?document.querySelector('[data-tab={tab}]').click():null")
            if tab == "shop":
                pg.evaluate("document.querySelector('#sAmber').click()")
            pg.wait_for_timeout(200)
            if len(pg.evaluate("document.querySelector('#view').innerText").strip()) < 20:
                empty.append(tab)
        check("Visas cilnes atveras (Mācīties, Vārdi, Līga, Skolotājs, Veikals, Profils)",
              not empty and not errs, ("tukšas: " + ", ".join(empty) + " " + "; ".join(errs))[:300])

        # ---------- 7. Veca saglabātā progresa saderība ----------
        errs.clear()
        old = {"name": "Mamma", "onboard": True, "xp": 45, "amber": 60, "hearts": 3, "streak": 2,
               "last": "2026-12-08", "done": {"u0l0": 1, "u0l1": 2}, "seen": {"Hello": 3}, "days": {"2026-12-08": 45}}
        pg2 = new_page(storage=old)
        ok_old = pg2.evaluate("__T.st().name==='Mamma'&&__T.st().done.u0l0===1&&document.querySelectorAll('.node').length>5")
        check("Vecais mammas progress ielādējas un nepazūd", ok_old and not errs, "; ".join(errs)[:300])

        # ---------- 8. Šaurs telefons (360px) ----------
        errs.clear()
        pg3 = new_page(width=360, storage=old)
        over = pg3.evaluate("document.documentElement.scrollWidth>innerWidth+1")
        pg3.evaluate("__T.start(0,0)"); pg3.wait_for_timeout(200)
        over2 = pg3.evaluate("document.documentElement.scrollWidth>innerWidth+1")
        check("Nekas neiziet ārpus ekrāna uz maza telefona (360px)", not over and not over2 and not errs)

        b.close()
except Exception as e:
    check("Pārlūka tests izpildījās līdz galam", False, str(e).splitlines()[0][:300])

# ---------- Atskaite ----------
print("\nPĀRBAUDE PIRMS PUBLICĒŠANAS")
print("=" * 60)
for name, ok, detail in results:
    print(("✅ " if ok else "❌ ") + name + ("" if ok or not detail else "\n     → " + detail))
failed = [r for r in results if not r[1]]
print("=" * 60)
print(f"{len(results) - len(failed)}/{len(results)} punkti izpildīti.")
if failed:
    print("NEPUBLICĒT: ir kļūdas.")
    sys.exit(1)
print("Viss kārtībā: var publicēt.")
