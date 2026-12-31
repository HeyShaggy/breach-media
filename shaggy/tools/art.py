# original vector art -> transparent PNG sprites (Chrome)
import asyncio,sys
from playwright.async_api import async_playwright
INK='#1a0a20'
def mummy(mood,op):
    ang=mood=='angry'
    brow=('<path d="M196 262 Q232 246 272 272" /><path d="M404 262 Q368 246 328 272"/>' if ang else '<path d="M198 258 Q232 238 268 250"/><path d="M402 258 Q368 238 332 250"/>')
    lid=('<path d="M200 292 Q236 270 274 300 L274 286 Q236 256 200 280Z" fill="#a9673d"/><path d="M400 292 Q364 270 326 300 L326 286 Q364 256 400 280Z" fill="#a9673d"/>' if ang else '')
    if op: mouth='<path d="M246 404 Q300 380 354 404 Q352 470 300 474 Q248 470 246 404Z" fill="#5b0f1d" stroke="%s" stroke-width="9"/><path d="M256 406 Q300 388 344 406 L340 420 Q300 408 260 420Z" fill="#fff"/><path d="M268 452 Q300 432 332 452 Q318 470 300 470 Q282 470 268 452Z" fill="#e0566b"/><path d="M246 404 Q270 386 300 394 Q330 386 354 404" fill="none" stroke="#b22747" stroke-width="13" stroke-linecap="round"/>'%INK if ang else '<path d="M250 404 Q300 412 350 404 Q342 456 300 458 Q258 456 250 404Z" fill="#5b0f1d" stroke="%s" stroke-width="9"/><path d="M260 408 Q300 416 340 408 L336 422 Q300 428 264 422Z" fill="#fff"/><path d="M250 404 Q300 412 350 404" fill="none" stroke="#b22747" stroke-width="12" stroke-linecap="round"/>'%INK
    else: mouth='<path d="M252 430 Q300 400 348 430" fill="none" stroke="#8e1b38" stroke-width="17" stroke-linecap="round"/><path d="M262 428 Q300 408 338 428" fill="none" stroke="#c93a5c" stroke-width="7" stroke-linecap="round"/>' if ang else '<path d="M248 412 Q300 448 352 412" fill="none" stroke="#8e1b38" stroke-width="16" stroke-linecap="round"/><path d="M258 414 Q300 440 342 414" fill="none" stroke="#c93a5c" stroke-width="6" stroke-linecap="round"/>'
    eye=lambda x:f'<ellipse cx="{x}" cy="300" rx="36" ry="{23 if ang else 25}" fill="#fff" stroke="{INK}" stroke-width="8"/><circle cx="{x+(6 if x<300 else -6)}" cy="301" r="16" fill="#3b1d10"/><circle cx="{x+(6 if x<300 else -6)}" cy="301" r="8" fill="#0c0406"/><circle cx="{x+(12 if x<300 else 0)}" cy="293" r="5.5" fill="#fff"/><path d="M{x-40} 300 Q{x} {262 if ang else 264} {x+40} 300" fill="none" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>'
    wr=''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600" width="600" height="600"><defs>
<radialGradient id="bg" cx=".5" cy=".35" r=".8"><stop offset="0" stop-color="{'#ffb84d' if ang else '#ffd27a'}"/><stop offset=".55" stop-color="{'#ff5a5f' if ang else '#ff8fb0'}"/><stop offset="1" stop-color="{'#a0124f' if ang else '#b13a86'}"/></radialGradient>
<linearGradient id="sk" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e0a271"/><stop offset=".6" stop-color="#cf8d5c"/><stop offset="1" stop-color="#b57447"/></linearGradient>
<linearGradient id="hr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4a2f2a"/><stop offset=".5" stop-color="#231313"/><stop offset="1" stop-color="#120809"/></linearGradient>
<linearGradient id="sr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1aa583"/><stop offset="1" stop-color="#0a5f55"/></linearGradient>
<linearGradient id="gd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff0a8"/><stop offset=".5" stop-color="#f3b73a"/><stop offset="1" stop-color="#b97512"/></linearGradient>
<clipPath id="c"><circle cx="300" cy="300" r="276"/></clipPath></defs>
<circle cx="300" cy="300" r="276" fill="url(#bg)"/>
<g clip-path="url(#c)">
{''.join(f'<path d="M300 300 L{300+700*__import__("math").cos(k*.5236):.0f} {300+700*__import__("math").sin(k*.5236):.0f} L{300+700*__import__("math").cos(k*.5236+.22):.0f} {300+700*__import__("math").sin(k*.5236+.22):.0f}Z" fill="#fff" opacity=".13"/>' for k in range(12)) if ang else ''}
<ellipse cx="300" cy="104" rx="92" ry="62" fill="url(#hr)" stroke="{INK}" stroke-width="11"/><path d="M232 96 Q300 66 368 96" fill="none" stroke="#6b4a43" stroke-width="7" opacity=".7"/>
<g fill="#fff" stroke="{INK}" stroke-width="4">{''.join(f'<circle cx="{x}" cy="{y}" r="13"/>' for x,y in((222,132),(244,146),(268,154),(332,154),(356,146),(378,132)))}</g>
<path d="M60 640 Q70 512 200 486 L400 486 Q530 512 540 640Z" fill="url(#sr)" stroke="{INK}" stroke-width="12"/>
<path d="M244 440 L356 440 L364 510 Q300 566 236 510Z" fill="#b57447" stroke="{INK}" stroke-width="11"/><path d="M246 462 Q300 512 354 462 L356 440 L244 440Z" fill="#94572f" opacity=".75"/>
<path d="M238 506 Q300 572 362 506" fill="none" stroke="#17090c" stroke-width="10" stroke-dasharray="3 11" stroke-linecap="round"/><path d="M286 540 L314 540 L300 568Z" fill="url(#gd)" stroke="{INK}" stroke-width="6"/>
<path d="M352 484 Q470 500 520 640 L300 640 Q330 560 340 512Z" fill="#d81b60" stroke="{INK}" stroke-width="12"/><path d="M352 488 Q330 560 306 640" fill="none" stroke="url(#gd)" stroke-width="17"/><g fill="#ffd24d">{''.join(f'<circle cx="{x}" cy="{y}" r="7"/>' for x,y in((392,532),(430,560),(392,580),(462,602),(424,612),(370,618)))}</g>
<path d="M150 300 Q140 150 300 146 Q460 150 450 300 Q456 372 424 410 L176 410 Q144 372 150 300Z" fill="url(#hr)" stroke="{INK}" stroke-width="12"/>
<path d="M170 318 Q150 290 160 330 Q164 366 184 366" fill="#cf8d5c" stroke="{INK}" stroke-width="10"/><path d="M430 318 Q450 290 440 330 Q436 366 416 366" fill="#b57447" stroke="{INK}" stroke-width="10"/>
{''.join(f'<g transform="translate({x},368)"><circle r="11" fill="url(#gd)" stroke="{INK}" stroke-width="6"/><path d="M-20 36 Q-20 12 0 10 Q20 12 20 36Z" fill="url(#gd)" stroke="{INK}" stroke-width="6"/><circle cx="-12" cy="44" r="5" fill="#ffd95a"/><circle cx="0" cy="46" r="5" fill="#ffd95a"/><circle cx="12" cy="44" r="5" fill="#ffd95a"/></g>' for x in(168,432))}
<path d="M178 300 Q176 192 300 184 Q424 192 422 300 Q422 400 374 452 Q300 512 226 452 Q178 400 178 300Z" fill="url(#sk)" stroke="{INK}" stroke-width="12"/>
<path d="M372 452 Q420 400 420 300 Q418 230 372 204 Q404 330 350 470Z" fill="#8d4f2a" opacity=".22"/>
<ellipse cx="226" cy="374" rx="27" ry="18" fill="#e8655e" opacity="{.5 if ang else .32}"/><ellipse cx="374" cy="374" rx="27" ry="18" fill="#e8655e" opacity="{.45 if ang else .28}"/>
<path d="M300 166 Q190 170 164 330 Q196 236 300 196 Q404 236 436 330 Q410 170 300 166Z" fill="url(#hr)" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>
<path d="M300 170 L300 198" stroke="#e0202f" stroke-width="13" stroke-linecap="round"/><path d="M262 180 Q206 206 182 290 M338 180 Q394 206 418 290" fill="none" stroke="#8a7f80" stroke-width="5" opacity=".75"/>
{eye(238)}{eye(362)}{lid}
<g fill="none" stroke="#1d0d0d" stroke-width="{19 if ang else 15}" stroke-linecap="round">{brow}</g>{wr}
<circle cx="300" cy="238" r="15" fill="#e3162b" stroke="#7d0615" stroke-width="4"/><circle cx="296" cy="233" r="4.5" fill="#ff9aa2"/>
<path d="M300 300 Q284 350 278 362 Q286 378 300 374 Q314 378 322 362" fill="none" stroke="#8d4f2a" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/><circle cx="323" cy="358" r="6.5" fill="#ffe27a" stroke="#8a5a08" stroke-width="3"/>
{mouth}
</g><circle cx="300" cy="300" r="282" fill="none" stroke="{INK}" stroke-width="30"/><circle cx="300" cy="300" r="280" fill="none" stroke="{'#ffd23f' if ang else '#fff'}" stroke-width="14"/></svg>'''
CYL=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 640" width="420" height="640"><defs><linearGradient id="r" x1="0" x2="1"><stop offset="0" stop-color="#7d0a12"/><stop offset=".16" stop-color="#d3202c"/><stop offset=".34" stop-color="#ff6b62"/><stop offset=".5" stop-color="#e02a33"/><stop offset="1" stop-color="#6b060d"/></linearGradient><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#5b0b10"/><stop offset=".4" stop-color="#e2444a"/><stop offset="1" stop-color="#4e070b"/></linearGradient><linearGradient id="b" x1="0" x2="1"><stop offset="0" stop-color="#8b5a10"/><stop offset=".4" stop-color="#ffe08a"/><stop offset="1" stop-color="#8b5a10"/></linearGradient></defs>
<g stroke="{INK}" stroke-width="14" stroke-linejoin="round">
<path d="M112 588 L112 622 Q210 646 308 622 L308 588Z" fill="url(#g)"/>
<path d="M120 60 Q210 34 300 60 L312 168 Q210 200 108 168Z" fill="url(#g)"/><path d="M152 92 Q210 78 268 92 L272 138 Q210 154 148 138Z" fill="{INK}"/>
<rect x="190" y="66" width="40" height="92" rx="8" fill="url(#b)"/><rect x="166" y="44" width="88" height="34" rx="14" fill="#1f2430"/>
<path d="M40 268 Q44 172 210 166 Q376 172 380 268 L380 498 Q376 598 210 604 Q44 598 40 498Z" fill="url(#r)"/></g>
<path d="M42 372 Q210 402 378 372" fill="none" stroke="#7d0a12" stroke-width="9" opacity=".8"/><path d="M94 258 Q92 218 138 204" fill="none" stroke="#ffd9d4" stroke-width="15" stroke-linecap="round" opacity=".85"/><path d="M92 300 L92 470" stroke="#ffb3ab" stroke-width="13" stroke-linecap="round" opacity=".6"/>
<g transform="translate(212,486)"><path d="M0 -62 Q34 -26 24 2 Q44 -8 38 -28 Q66 20 34 48 Q0 70 -34 48 Q-62 18 -28 -22 Q-26 -2 -14 2 Q-20 -34 0 -62Z" fill="#fff"/><path d="M2 -4 Q22 18 12 36 Q0 48 -14 36 Q-24 20 2 -4Z" fill="#e02a33"/></g>
<text x="212" y="336" font-family="Anton" font-size="92" fill="#fff" text-anchor="middle" letter-spacing="5">GAS</text></svg>'''
CH=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" width="640" height="360"><defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#cfd9ea"/></linearGradient><linearGradient id="k" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3fa2ff"/><stop offset="1" stop-color="#0b4fb8"/></linearGradient></defs>
<g stroke="{INK}" stroke-width="15" stroke-linejoin="round">
<path d="M70 208 Q58 98 190 92 Q290 92 372 74 Q520 48 582 138 Q616 220 548 272 Q474 314 360 284 Q270 262 190 292 Q84 312 70 208Z" fill="#1762c9" transform="translate(0,24)"/>
<path d="M70 208 Q58 98 190 92 Q290 92 372 74 Q520 48 582 138 Q616 220 548 272 Q474 314 360 284 Q270 262 190 292 Q84 312 70 208Z" fill="url(#s)"/></g>
<g fill="#b8c6de">{''.join(f'<circle cx="{118+i*32}" cy="{162+j*34+(i%2)*14}" r="5"/>' for i in range(14) for j in range(3))}</g>
<g fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M508 182 Q420 92 300 92 M508 182 Q420 262 304 276" stroke="{INK}" stroke-width="54"/><path d="M508 182 Q420 92 300 92 M508 182 Q420 262 304 276" stroke="url(#k)" stroke-width="32"/><path d="M490 166 Q410 98 306 96" stroke="#a9d6ff" stroke-width="7" opacity=".9"/></g><circle cx="512" cy="182" r="24" fill="#0b4fb8" stroke="{INK}" stroke-width="11"/></svg>'''
S={'mum_angry_0':mummy('angry',0),'mum_angry_1':mummy('angry',1),'mum_sweet_0':mummy('sweet',0),'mum_sweet_1':mummy('sweet',1),'cyl':CYL,'chappal':CH}

import math,random
def leaf(x,y,r,a,c):
    p=''.join(f'<ellipse cx="{x+math.cos(math.radians(a+k))*r*.62:.0f}" cy="{y+math.sin(math.radians(a+k))*r*.62:.0f}" rx="{r*.52:.0f}" ry="{r*.40:.0f}" transform="rotate({a+k} {x+math.cos(math.radians(a+k))*r*.62:.0f} {y+math.sin(math.radians(a+k))*r*.62:.0f})"/>' for k in(-68,-22,22,68))
    return f'<g fill="{c}" stroke="{INK}" stroke-width="7">{p}</g><g fill="{c}">{p}</g>'
random.seed(4);LV=[(210,70,62,-90),(130,110,58,-120),(292,108,58,-60),(76,178,54,-150),(346,176,54,-30),(168,176,60,-100),(254,172,60,-80),(210,232,58,-90),(120,240,50,-140),(300,238,50,-40)]
DH=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 560" width="420" height="560"><g fill="none" stroke-linecap="round">{''.join(f'<path d="M{210+(i-4.5)*9:.0f} 540 Q{210+(i-4.5)*5:.0f} 380 {x} {y}" stroke="{INK}" stroke-width="20"/>' for i,(x,y,_,_) in enumerate(sorted(LV)))}{''.join(f'<path d="M{210+(i-4.5)*9:.0f} 540 Q{210+(i-4.5)*5:.0f} 380 {x} {y}" stroke="{["#5fbf4a","#7ed957"][i%2]}" stroke-width="10"/>' for i,(x,y,_,_) in enumerate(sorted(LV)))}</g>{''.join(leaf(x,y,r,a,["#2fa84f","#43c463","#249a45"][i%3]) for i,(x,y,r,a) in enumerate(LV))}<path d="M160 404 Q210 424 260 404 L258 436 Q210 456 162 436Z" fill="#ff5a5f" stroke="{INK}" stroke-width="10"/></svg>'''
def phone(st):
    hs='<path d="M-34 -10 Q0 -34 34 -10 L34 12 L14 10 L12 -4 Q0 -10 -12 -4 L-14 10 L-34 12Z" fill="#fff"/>'
    b=(f'<g transform="translate(112,640)"><circle r="54" fill="#ff3b4e"/><g transform="translate(0,2) scale(1.15)">{hs}</g></g><g transform="translate(308,640)"><circle r="54" fill="#23c45e"/><g transform="rotate(-135) scale(1.15)">{hs}</g></g>' if st=='ring' else f'<g transform="translate(210,652)"><circle r="50" fill="#ff3b4e"/><g transform="translate(0,2) scale(1.1)">{hs}</g></g>')
    t='Incoming call...' if st=='ring' else ''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 760" width="420" height="760"><defs><linearGradient id="p" x1="0" y1="0" x2=".5" y2="1"><stop offset="0" stop-color="#ff5b8a"/><stop offset=".45" stop-color="#7a2bbf"/><stop offset="1" stop-color="#1b0b3a"/></linearGradient></defs><rect x="8" y="8" width="404" height="744" rx="62" fill="#0b0710" stroke="{INK}" stroke-width="12"/><rect x="14" y="14" width="392" height="732" rx="56" fill="none" stroke="#8d86a3" stroke-width="4"/><rect x="26" y="26" width="368" height="708" rx="44" fill="url(#p)"/><rect x="150" y="40" width="120" height="26" rx="13" fill="#0b0710"/>
<text x="210" y="112" font-family="Poppins" font-weight="500" font-size="31" fill="#fff" opacity=".85" text-anchor="middle">{t}</text><text x="210" y="172" font-family="Poppins" font-weight="700" font-size="60" fill="#fff" text-anchor="middle">Mummy</text>{b}</svg>'''
S.update({'dhaniya':DH,'ph_ring':phone('ring'),'ph_talk':phone('talk')})
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(device_scale_factor=1)
        for n,s in S.items():
            w,h=[int(x) for x in(s.split('width="')[1].split('"')[0],s.split('height="')[1].split('"')[0])]
            await pg.set_viewport_size({'width':w,'height':h});await pg.set_content(f'<style>*{{margin:0}}body{{background:transparent}}</style>{s}');await pg.wait_for_timeout(120);await pg.screenshot(path=f'{n}.png',omit_background=True)
        await b.close()
asyncio.run(main())
