"""Optional offline QA. Requires Python 3.10+, Playwright and Chrome."""
from pathlib import Path
import math, platform, sys
from playwright.sync_api import sync_playwright
import importlib.metadata as pkg

ROOT=Path(__file__).resolve().parents[1]
URL=(ROOT/'index.html').as_uri()
assert (ROOT/'inputs/lamp.svg').read_text(encoding='utf-8').strip() in (ROOT/'index.html').read_text(encoding='utf-8')
def ref(a):
    t=math.radians(a)
    p=40*math.cos(t)
    h=14+40*math.sin(t)
    return p,h,20+.56*h,22+p+.28*h

edges=[ref(i)[3] for i in range(91)]
def qa(p,w,h):
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.on('request',lambda r: errors.append('unexpected network request') if r.url.startswith(('http:','https:')) else None)
    p.goto(URL)
    assert p.locator('#angle').input_value()=='60'
    assert p.locator('#adjust').get_attribute('data-target')=='71'
    p.locator('#adjust').click()
    assert p.locator('#angle').input_value()=='71'
    assert p.locator('#adjust').is_hidden()
    p.locator('#angle').press('Home')
    assert p.locator('#projection').inner_text()=='40.0'
    p.locator('#angle').press('ArrowRight')
    assert p.locator('#angle').input_value()=='1'
    p.locator('#angle').press('End')
    assert p.locator('#projection').inner_text()=='0.0'
    p.locator('#angle').press('ArrowLeft')
    assert p.locator('#angle').input_value()=='89'
    for a in (0,30,45,60,90):
        p.locator(f'.angles [data-a="{a}"]').click()
        assert p.locator('#angle').input_value()==str(a)
    for f in ('sage','graphite','clay'):
        p.locator(f'[data-finish="{f}"]').click()
        assert p.locator('#angle').input_value()=='90'
        assert p.locator('[data-finish][aria-pressed="true"]').get_attribute('data-finish')==f
    p.locator('#desk').press('Home')
    assert p.locator('#adjust').is_hidden() and '均越界' in p.locator('#result').inner_text()
    p.reload()
    assert p.url.endswith('#angle=90&finish=clay&desk=36')
    assert p.locator('#angle').input_value()=='90' and p.locator('#finishName').inner_text()=='赤陶红'
    assert p.locator('#desk').input_value()=='36'
    p.evaluate("Object.defineProperty(navigator,'clipboard',{value:{writeText:async s=>{window.testCopied=s}},configurable:true})")
    p.locator('#share').click()
    assert p.evaluate('window.testCopied')=='#angle=90&finish=clay&desk=36'
    p.evaluate("Object.defineProperty(navigator,'clipboard',{value:undefined,configurable:true})")
    p.locator('#share').click()
    assert p.locator('#fallback').input_value()=='#angle=90&finish=clay&desk=36'
    p.evaluate("location.hash='angle=999&finish=constructor&desk=-2'")
    p.wait_for_function("location.hash==='#angle=60&finish=graphite&desk=50'")
    p.evaluate("location.hash='angle=91&finish=clay&desk=x'")
    p.wait_for_function("location.hash==='#angle=60&finish=clay&desk=50'")
    p.locator('[data-finish="graphite"]').click()
    p.locator('nav [data-go="compare"]').click()
    assert p.url.endswith('#angle=60&finish=graphite&desk=50')
    assert len(p.locator('.card').all())==3
    for a in (0,60,90):
        card=p.locator('.card').filter(has=p.locator(f'[data-a="{a}"]'))
        assert card.locator('dd').all_inner_texts()==[f'{x:.1f} cm' for x in ref(a)[:3]]
        card.locator('button').click()
        assert p.locator('#angle').input_value()==str(a)
    p.evaluate("window.scrollTo({top:0,behavior:'instant'})")
    b=p.locator('#scene').bounding_box()
    def point(a):
        return (b['x']+b['width']*(185+320*math.cos(math.radians(a)))/740,
                b['y']+b['height']*(388-320*math.sin(math.radians(a)))/560)
    if w==390:
        c=p.context.new_cdp_session(p)
        for typ,a in [('touchStart',90),('touchMove',60),('touchMove',30),('touchEnd',None)]:
            pts=[] if a is None else [dict(zip(('x','y'),point(a)))]
            c.send('Input.dispatchTouchEvent',dict(type=typ,touchPoints=pts))
        action='touch drag'
    else:
        p.mouse.move(*point(90));p.mouse.down()
        p.mouse.move(*point(30),steps=14);p.mouse.up()
        action='mouse drag'
    p.wait_for_function("document.getElementById('angle').value==='30'",timeout=3000)
    assert p.url.endswith('#angle=30&finish=graphite&desk=50')
    print(f'{w}x{h}: {action} 90 -> 30, keys, presets, finishes, reload, mock clipboard, fallback, bad hash, cards PASS')
    vals=p.evaluate("""() => {
      const el=id=>document.getElementById(id);
      const change=(id,n)=>{el(id).value=n;el(id).dispatchEvent(new Event('input'))};
      return Array.from({length:91},(_,a)=>{
        change('angle',a);
        const t=el('head').transform.baseVal.consolidate().matrix;
        const m=el('arm').transform.baseVal.consolidate().matrix;
        return [['projection','height','width'].map(k=>+el(k).textContent),[m.e,m.f,t.e,t.f,m.a,m.b],
          [36,37,38,50,66,67,68,88].map(d=>{
            change('desk',d);
            return [el('adjust').hidden?null:+el('adjust').dataset.target,el('result').textContent]
          })]
      });
    }""")
    for a,(numbers,(x,y,u,v,c,s),targets) in enumerate(vals):
        assert all(abs(i-j)<.05001 for i,j in zip(numbers,ref(a))), (a,numbers)
        assert (x,y)==(185,388) and abs(u-x-320*c)<.001 and abs(v-y-320*s)<.001
        assert abs(u-(185+ref(a)[0]*8))<.001 and abs(v-(500-ref(a)[1]*8))<.001
        for d,(target,words) in zip((36,37,38,50,66,67,68,88),targets):
            closest=next((k for delta in range(91) for k in (a-delta,a+delta)
                          if 0<=k<=90 and edges[k]<=d),None)
            assert target==(None if closest==a else closest),(a,d,target,closest)
            assert ('均越界' in words)==(closest is None)
            assert ('超出' in words)==(edges[a]>d)
    assert not errors,errors
    print(f'{w}x{h}: 91 angles, fixed pivot, rigid linkage, 728 desk cases, no network/page errors PASS')

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome')
    print(platform.system(),platform.release(),'Python',platform.python_version(),'Playwright',pkg.version('playwright'),'Chrome',browser.version)
    for w,h in [(390,844),(1280,830)]:
        page=browser.new_page(viewport={'width':w,'height':h},has_touch=w==390,offline=True,reduced_motion='reduce')
        qa(page,w,h)
        assert page.evaluate('document.getAnimations().length')==0
        page.close()
    page=browser.new_page(offline=True)
    page.goto(URL)
    assert page.evaluate("document.getAnimations().length")>0
    page.emulate_media(reduced_motion='reduce')
    page.locator('summary').click()
    for w in [320,360,375,390,430,600,760,768,960,1024,1280,1440,1920]:
        page.set_viewport_size({'width':w,'height':840})
        checks=page.evaluate("""()=>{
          const box=s=>document.querySelector(s).getBoundingClientRect();
          const overlaps=(s,t)=>{const a=box(s),b=box(t);return a.left<b.right&&b.left<a.right&&a.top<b.bottom&&b.top<a.bottom};
          const ids=[...document.querySelectorAll('[id]')].map(el=>el.id);
          return [document.documentElement.scrollWidth<=innerWidth,ids.length===new Set(ids).size,
             !overlaps('.brand','nav'),!overlaps('h1 span','.finish'),!overlaps('.slide','.readout'),
             [...document.querySelectorAll('button,dd,dt,.stat,nav')].every(el=>el.scrollWidth<=el.clientWidth+1)]
        }""")
        assert all(checks),(w,checks)
    print('13 widths 320..1920: horizontal fit, ID uniqueness, key region separation, motion preference PASS')
    browser.close()
