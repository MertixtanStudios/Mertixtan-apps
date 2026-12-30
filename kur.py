#!/usr/bin/env python3
"""Mertixtan Studios • MiMo Klasik ve 2.0 web güncellemesi
Yalnızca yerel siteyi yamar. Harici kod, paket, model veya kullanıcı verisi indirmez.
Üretim: python3 -I -S -X utf8 kur.py    Deneme: ayrıca --test /kopya
Geri dönüş için yedekteki kur.py dosyasını --geri ile çalıştır.
"""
import fcntl, hashlib, json, os, signal, stat, subprocess, sys, tempfile, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
WEB=Path('/var/www/mertixtan')
VERSION='mx30v1'
A={}
A['LICENSE.txt']=r'''ISC License

Copyright (c) for portions of Lucide are held by Cole Bemis 2013-2022 as part of Feather (MIT). All other copyright (c) for Lucide are held by Lucide Contributors 2022.

Permission to use, copy, modify, and/or distribute this software for any
purpose with or without fee is hereby granted, provided that the above
copyright notice and this permission notice appear in all copies.

THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
'''
A['ui.css']=r'''@font-face{font-family:MxMan;src:url('/mimo2/font.woff2');font-weight:200 800;font-display:swap}
@font-face{font-family:MxMan;src:url('/mimo2/ext.woff2');font-weight:200 800;font-display:swap;unicode-range:U+0100-024F,U+1E00-1EFF}
:root[data-mx]{--mxInk:#132c34;--mxMuted:#577076;--mxBase:#f5faf9;--mxPanel:#fff;--mxLine:#dce9e6;--mxMint:#d9f6ec;--mxMain:#008369;--mxBtn:#007d65;--mxGlow:#b4f3e064;--mxAlt:#e2edff66;--mxGlass:#ffffffa8;--mxShadow:0 18px 45px -28px #14594c44,0 3px 6px -5px #234b5250;color-scheme:light}
html:root[data-mx=dark]{--mxInk:#effaf8;--mxMuted:#9ab6b6;--mxBase:#09161b;--mxPanel:#12252b;--mxLine:#274049;--mxMint:#113c38;--mxMain:#6be7c4;--mxBtn:#09745d;--mxGlow:#10453b70;--mxAlt:#142b465e;--mxGlass:#142b30bd;color-scheme:dark}
@media(prefers-color-scheme:dark){html:root[data-mx=auto]{--mxInk:#effaf8;--mxMuted:#9ab6b6;--mxBase:#09161b;--mxPanel:#12252b;--mxLine:#274049;--mxMint:#113c38;--mxMain:#6be7c4;--mxBtn:#09745d;--mxGlow:#10453b70;--mxAlt:#142b465e;--mxGlass:#142b30bd;color-scheme:dark}}
:root[data-mx]{--kagit:var(--mxBase);--yuzey:var(--mxPanel);--murekkep:var(--mxInk);--ikincil:var(--mxMuted);--soluk:var(--mxMuted);--cizgi:var(--mxLine);--mimo:var(--mxMain);--mimo-acik:var(--mxMint);--yazi:MxMan,sans-serif;--baslik:MxMan,sans-serif;--bg:var(--mxBase);--panel:var(--mxBase);--card:var(--mxPanel);--ink:var(--mxInk);--weak:var(--mxMuted);--stroke:var(--mxLine);--main:var(--mxMain);--tint:var(--mxMint);--accent:var(--mxInk);--on:var(--mxBase)}
body{background:radial-gradient(ellipse at 45% 24%,var(--mxGlow),transparent 46%),radial-gradient(ellipse at 85% 42%,var(--mxAlt),transparent 55%),var(--mxBase);color:var(--mxInk);font-family:MxMan,system-ui,sans-serif}
.uyg{max-width:1170px;grid-template-rows:auto auto auto minmax(0,1fr) auto}
.uyg>.ust{grid-row:1;display:flex;gap:12px;padding:18px 6px}
.uyg>.serit{grid-row:2}.uyg>.gun-paneli{grid-row:3;max-height:31vh;overflow:auto}
.uyg>.akis{grid-row:4;min-height:0;min-width:0;padding:12px clamp(2px,4vw,40px) 25px}.uyg>.yazma{grid-row:5}
.akis,.yazma,.gun-paneli{width:100%;max-width:880px;margin-inline:auto}
.akis:has(.mxHello){display:flex;flex-direction:column}.mxHello,#intro.mxHello{margin:auto;width:100%;text-align:center;padding:6px 0 26px}
.mxHello .mxMascot{width:clamp(196px,31vh,292px);height:auto;display:block;margin:0 auto 12px;overflow:visible;stroke:none;fill:initial}
.mxMascot .float{transform-origin:50% 50%;animation:mxFloat 4s ease-in-out infinite}.mxMascot .blink{transform-origin:center;transform-box:fill-box;animation:blink 5s infinite}
@keyframes mxFloat{0%,100%{transform:rotate(-5deg) translateY(1px)}50%{transform:rotate(1deg) translateY(-5px)}}@keyframes blink{0%,94%,98%,100%{transform:scaleY(1)}96%{transform:scaleY(.08)}}
.mxHello h1,#intro.mxHello h1{font:800 clamp(30px,4vw,52px)/1.16 MxMan,system-ui;letter-spacing:-.062em;margin:0;color:var(--mxInk)}
.mxHello em{color:var(--mxMain);font-style:normal}.mxHello p,#intro.mxHello p{margin:11px auto 30px;font-size:16px;color:var(--mxMuted);font-weight:550;line-height:1.5}
.mxIdeas{display:grid;grid-template-columns:repeat(4,1fr);gap:11px;max-width:765px;margin:0 auto}.mxIdea{display:flex;flex-direction:column;align-items:flex-start;justify-content:center;background:var(--mxGlass);border:1px solid var(--mxLine);padding:15px 17px;color:var(--mxInk);gap:13px;border-radius:21px;text-align:left;transition:background .2s,transform .2s;box-shadow:0 3px 6px #16312c04}.mxIdea:hover{transform:translateY(-3px);background:var(--mxPanel);border-color:var(--mxMain)}
.mxIdea b{font-size:14px;letter-spacing:-.02em;font-weight:800}.mxIdea small{display:block;margin-top:5px;font-size:12px;line-height:1.35;font-weight:550;color:var(--mxMuted)}
.mxIdea span{display:grid;place-items:center;width:38px;height:38px;border-radius:13px;background:#cdf7eb;color:#007d66;flex-shrink:0}.mxIdea:nth-child(2) span{background:#e1edff;color:#376fd0}.mxIdea:nth-child(3) span{background:#eee5ff;color:#7950c9}.mxIdea:nth-child(4) span{background:#ffe9d8;color:#be5d1e}
.mxIdea svg,.ust svg,.yazma svg,.mxSheet svg{display:block;width:20px;height:20px;flex-shrink:0;stroke-width:2}
.ust .isaret{font:800 24px MxMan;letter-spacing:-1.4px;margin-right:auto;padding:0}.ust #cekmeceAc,.mxGear,.mxMic,.mxLiveCfg,.mxSheet button,.mxSheet a,.mxDraft button{display:inline-flex;align-items:center;justify-content:center;border:1px solid var(--mxLine);border-radius:14px;background:var(--mxPanel);font:700 14px MxMan;gap:8px;padding:10px 14px;color:var(--mxInk);text-decoration:none;cursor:pointer}
#cekmeceAc span{display:none}
.ust #cekmeceAc,.mxGear,.mxMic,.mxLiveCfg{width:42px;height:42px;padding:0}.mxGear:hover,.mxMic:hover,.mxSheet button:hover{background:var(--mxMint)}
.ust .rozet{background:var(--mxGlass);font:700 13px MxMan;padding:9px 14px;color:var(--mxMuted)}
.uyg>.yazma{position:relative;background:none;max-width:790px;padding:6px 1px calc(env(safe-area-inset-bottom) + 15px)}
.yazma .kipler{display:flex;width:fit-content;margin:0 auto 12px;border-radius:16px;gap:3px;padding:4px}.kipler button{font:700 13px MxMan;padding:8px 22px;border-radius:12px}
.anahtar,.ek-dugme,#mxTalk,#gonder{display:inline-flex;align-items:center;justify-content:center;gap:6px;font:700 13px MxMan;min-height:39px;border-radius:14px}
.secenekler{margin-bottom:9px}.secenekler svg{width:16px;height:16px}.kutu,#composer{border-radius:26px;border:1px solid var(--mxLine);background:var(--mxPanel);box-shadow:var(--mxShadow)}
.kutu{padding:13px 13px 13px 21px;gap:8px;align-items:center}.kutu textarea{min-width:0;padding:9px 0;font:550 16px/1.5 MxMan}
#mxTalk,.ses-ana:not(.sakin),#send{background:var(--mxBtn);color:white;border:0}#mxTalk{height:44px;padding:10px 17px;gap:9px;font-size:14px}.mxMic{border:0;background:var(--mxBase);width:42px;flex:none}#gonder{min-width:0;width:43px;height:43px;flex:none;padding:0;background:var(--mxInk);color:var(--mxBase)}#gonder:disabled{display:none}
.mxDraft{display:flex;justify-content:space-between;gap:8px;align-items:center;color:var(--mxMain);font-size:14px;font-weight:700;margin:6px 4px}.mxDraft button{padding:7px 10px}
.ses{background:radial-gradient(ellipse at 50% 30%,var(--mxGlow),transparent 55%),var(--mxBase);grid-template-rows:auto minmax(0,1fr) auto}.ses-orta{align-items:center;text-align:center;padding-top:clamp(16px,8vh,74px)}
.ses-durum{font:800 clamp(30px,7vw,65px)/1.2 MxMan;letter-spacing:-.055em}.ses-alt{font:550 15px/1.5 MxMan;min-height:2.8em}.ses-satirlar{width:100%;text-align:left;font-size:16px}.ses-satirlar dd{margin:0 0 8px}.ses-ana{font:750 18px MxMan}.ses-ust button{font-size:14px}
.mxSheet{box-sizing:border-box;border:1px solid var(--mxLine);border-radius:26px;padding:24px;width:min(440px,94vw);max-height:88dvh;overflow:auto;color:var(--mxInk);background:var(--mxPanel);font:600 14px/1.55 MxMan,system-ui;box-shadow:0 22px 130px #001c2850}
.mxSheet::backdrop{background:#031b2459;backdrop-filter:blur(6px)}.mxLine,.mxSwitch{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}.mxSwitch button,.mxSwitch a{padding:11px 12px;flex:1 1 auto;font-size:13px}.mxLine button{padding:8px}.mxSheet h2{margin:0;font-size:23px;letter-spacing:-1px}.mxSheet p,.mxHealth{line-height:1.5;font-size:13px;color:var(--mxMuted);margin:10px 0}
.mxSheet label{display:block;margin:15px 0 8px}.mxSheet select,#mxSearch{width:100%;font:600 15px MxMan;margin:6px 0 0;color:var(--mxInk);padding:11px 13px;border:1px solid var(--mxLine);border-radius:12px;background:var(--mxBase)}
.mxChoice button{display:flex;width:100%;flex-direction:column;align-items:flex-start;gap:4px;text-align:left;margin-top:12px;padding:15px}.mxChoice span{font-size:13px;color:var(--mxMuted);font-weight:550;line-height:1.5}.mxChoice b{font-size:16px}.mxChoice button:first-of-type{background:var(--mxMint)}
#mxSearch{margin:0 0 14px}.mxSheet [aria-pressed=true]{background:var(--mxMint)}
#intro.mxHello{padding-inline:18px}#intro .mxMascot{width:clamp(190px,29vh,260px)}
@media(max-width:980px){.mxIdeas{grid-template-columns:repeat(2,1fr);max-width:540px}.mxIdea{flex-direction:row;justify-content:flex-start;align-items:center;padding:15px;gap:12px}}
@media(max-width:600px){
 .uyg{padding:0 14px}.uyg>.ust{padding:calc(12px + env(safe-area-inset-top)) 0 8px;gap:9px}.ust .rozet{font-size:11px;padding:8px 10px}
 .uyg .akis{padding:6px 2px 12px}.mxHello,#intro.mxHello{padding:8px 0 10px}#intro.mxHello{padding-inline:15px}
 .mxHello .mxMascot,#intro .mxMascot{width:clamp(152px,23vh,220px);margin:0 auto 12px}
 .mxHello h1,#intro.mxHello h1{font-size:clamp(26px,7.5vw,37px)}
 .mxHello p,#intro.mxHello p{font-size:14px;margin:9px auto 21px}.mxIdeas{gap:9px}
 .mxIdea{padding:12px 9px;border-radius:17px;gap:8px;min-height:69px}.mxIdea span{width:33px;height:33px;border-radius:11px}.mxIdea b{font-size:13px;line-height:1.3}.mxIdea small{font-size:10.5px;margin-top:3px}
 .kutu{padding:9px 9px 9px 14px;gap:5px;border-radius:21px}.kutu textarea{font-size:16px}#mxTalk{width:45px;padding:0}.mxMic{width:37px}.yazma #mxTalk span{display:none}.ek-dugme,.anahtar{font-size:12px;gap:5px;padding:7px 10px}
 .ses-ust button{font-size:12px}.ses{padding-left:14px;padding-right:14px}.uyg>.yazma{padding-bottom:calc(10px + env(safe-area-inset-bottom))}.ipucu:empty{display:none}
 .mxSheet{padding:18px}#wrap header{gap:5px;padding-inline:11px}#wrap header button{padding:7px}header #model{max-width:110px;font-size:12px}#wrap .mxGear{width:35px;height:35px}
}
@media(max-width:380px){.secenekler .anahtar span,.mxIdea small{display:none}.mxIdea{min-height:58px}.mxIdea b{font-size:12px}.ek-dugme,.anahtar{font-size:12px}.mxSheet label{margin-top:10px}}
@media(max-height:655px){.mxHello .mxMascot,#intro .mxMascot{width:129px;margin-bottom:3px}.mxHello p,#intro.mxHello p{margin:4px 0 11px}.mxIdea{min-height:46px;padding:7px}.mxIdea small{display:none}.ses-orta{padding-top:8px}.ses-alt{min-height:1em}.ses-serit{height:42px;margin:4px 0}}
@media(max-height:480px){.mxHello .mxMascot,#intro .mxMascot,.mxHello p,.mxHello h1{display:none}.uyg>.ust{padding-block:4px}.uyg>.yazma{padding-block:5px}.yazma .kipler{margin-bottom:4px}.ses-satirlar{font-size:13px}.ses-altlik{padding:2px}.ses-ana{min-height:42px}}
@media(prefers-reduced-motion:reduce){.mxMascot *{animation:none!important}.mxIdea{transition:none}}

.mxChoice button[hidden],.mxDraft[hidden]{display:none!important}
.mxAuto{display:block;align-self:center;margin:2px auto 10px;border:1px solid var(--mxLine);border-radius:20px;padding:9px 14px;background:var(--mxGlass);color:var(--mxMuted);font:700 13px MxMan,system-ui}.mxAuto[aria-pressed=true]{color:var(--mxMain);background:var(--mxMint)}
.ses-orta>.mxMascot{display:block;stroke:none;width:clamp(125px,23vh,205px);height:auto;flex:none;margin-bottom:12px}
.ses-orta{padding-top:clamp(6px,3vh,28px)}.ses-serit{height:clamp(38px,7vh,62px);margin:4px 0 12px}
@media(max-height:690px){.ses-orta>.mxMascot{display:none}.mxAuto{margin-bottom:6px;padding:6px 12px}}
.ses-satirlar{min-height:0;overflow-y:auto}.mxGear svg,.mxLiveCfg svg{max-width:22px;max-height:22px}
#live .mxLiveWeb{margin-left:auto;margin-right:8px;padding:7px 12px;font:700 13px MxMan,system-ui;border-radius:16px;width:auto;color:var(--mxMuted)}
#live .mxLiveWeb[aria-pressed=true]{color:var(--mxMain);background:var(--mxMint)}
'''
A['ui.js']=r'''(()=>{
'use strict';
const $=id=>document.getElementById(id), pro=!!$('composer'), text=pro?$('input'):$('girdi'),key='mx.prefs3',I={"AudioLines":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M2 10v3\"></path><path d=\"M6 6v11\"></path><path d=\"M10 3v18\"></path><path d=\"M14 8v7\"></path><path d=\"M18 5v13\"></path><path d=\"M22 10v3\"></path></svg>","Globe":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><circle cx=\"12\" cy=\"12\" r=\"10\"></circle><path d=\"M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20\"></path><path d=\"M2 12h20\"></path></svg>","CodeXml":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"m18 16 4-4-4-4\"></path><path d=\"m6 8-4 4 4 4\"></path><path d=\"m14.5 4-5 16\"></path></svg>","Palette":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><circle cx=\"13.5\" cy=\"6.5\" r=\".5\" fill=\"currentColor\"></circle><circle cx=\"17.5\" cy=\"10.5\" r=\".5\" fill=\"currentColor\"></circle><circle cx=\"8.5\" cy=\"7.5\" r=\".5\" fill=\"currentColor\"></circle><circle cx=\"6.5\" cy=\"12.5\" r=\".5\" fill=\"currentColor\"></circle><path d=\"M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.926 0 1.648-.746 1.648-1.688 0-.437-.18-.835-.437-1.125-.29-.289-.438-.652-.438-1.125a1.64 1.64 0 0 1 1.668-1.668h1.996c3.051 0 5.555-2.503 5.555-5.554C21.965 6.012 17.461 2 12 2z\"></path></svg>","ImagePlus":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M16 5h6\"></path><path d=\"M19 2v6\"></path><path d=\"M21 11.5V19a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h7.5\"></path><path d=\"m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21\"></path><circle cx=\"9\" cy=\"9\" r=\"2\"></circle></svg>","X":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M18 6 6 18\"></path><path d=\"m6 6 12 12\"></path></svg>","Brain":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M12 5a3 3 0 1 0-5.997.125 4 4 0 0 0-2.526 5.77 4 4 0 0 0 .556 6.588A4 4 0 1 0 12 18Z\"></path><path d=\"M12 5a3 3 0 1 1 5.997.125 4 4 0 0 1 2.526 5.77 4 4 0 0 1-.556 6.588A4 4 0 1 1 12 18Z\"></path><path d=\"M15 13a4.5 4.5 0 0 1-3-4 4.5 4.5 0 0 1-3 4\"></path><path d=\"M17.599 6.5a3 3 0 0 0 .399-1.375\"></path><path d=\"M6.003 5.125A3 3 0 0 0 6.401 6.5\"></path><path d=\"M3.477 10.896a4 4 0 0 1 .585-.396\"></path><path d=\"M19.938 10.5a4 4 0 0 1 .585.396\"></path><path d=\"M6 18a4 4 0 0 1-1.967-.516\"></path><path d=\"M19.967 17.484A4 4 0 0 1 18 18\"></path></svg>","Download":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4\"></path><polyline points=\"7 10 12 15 17 10\"></polyline><line x1=\"12\" x2=\"12\" y1=\"15\" y2=\"3\"></line></svg>","ArrowUpRight":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M7 7h10v10\"></path><path d=\"M7 17 17 7\"></path></svg>","Mic":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z\"></path><path d=\"M19 10v2a7 7 0 0 1-14 0v-2\"></path><line x1=\"12\" x2=\"12\" y1=\"19\" y2=\"22\"></line></svg>","Square":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><rect width=\"18\" height=\"18\" x=\"3\" y=\"3\" rx=\"2\"></rect></svg>","SlidersHorizontal":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><line x1=\"21\" x2=\"14\" y1=\"4\" y2=\"4\"></line><line x1=\"10\" x2=\"3\" y1=\"4\" y2=\"4\"></line><line x1=\"21\" x2=\"12\" y1=\"12\" y2=\"12\"></line><line x1=\"8\" x2=\"3\" y1=\"12\" y2=\"12\"></line><line x1=\"21\" x2=\"16\" y1=\"20\" y2=\"20\"></line><line x1=\"12\" x2=\"3\" y1=\"20\" y2=\"20\"></line><line x1=\"14\" x2=\"14\" y1=\"2\" y2=\"6\"></line><line x1=\"8\" x2=\"8\" y1=\"10\" y2=\"14\"></line><line x1=\"16\" x2=\"16\" y1=\"18\" y2=\"22\"></line></svg>","PanelLeft":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><rect width=\"18\" height=\"18\" x=\"3\" y=\"3\" rx=\"2\"></rect><path d=\"M9 3v18\"></path></svg>","ArrowUp":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"m5 12 7-7 7 7\"></path><path d=\"M12 19V5\"></path></svg>","Paperclip":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M13.234 20.252 21 12.3\"></path><path d=\"m16 6-8.414 8.586a2 2 0 0 0 0 2.828 2 2 0 0 0 2.828 0l8.414-8.586a4 4 0 0 0 0-5.656 4 4 0 0 0-5.656 0l-8.415 8.585a6 6 0 1 0 8.486 8.486\"></path></svg>"}
;
const node=(tag,cls,html)=>{let x=document.createElement(tag);x.className=cls||'';if(html)x.innerHTML=html;return x};
const btn=(cls,h,title,fn)=>{const b=node('button',cls,h);b.type='button';b.title=title;b.setAttribute('aria-label',title);b.onclick=fn;return b};
let prefs={theme:'auto',tone:'auto',deep:false};try{Object.assign(prefs,JSON.parse(localStorage.getItem(key)||'{}'))}catch{}
const classic=()=>window.mxClassic,studio=()=>window.mxStudio,api=()=>pro?studio():classic();
const apply=()=>{document.documentElement.dataset.mx=prefs.theme;try{localStorage.setItem(key,JSON.stringify(prefs))}catch{}};
apply();
function instruction(kind){
 if(['code','kod'].includes(kind))return '\n\nÇalışır bir çözüm ver. Önemli varsayımları kısaca belirt. Test etmediğini test edilmiş gibi anlatma.';
 return ({quick:'\n\nÖnce net cevabı ver. Gerekmiyorsa üç cümleyi geçme.',tutor:'\n\nKonuyu anlaşılır adımlarla öğret, bir örnek ver. Sonunda küçük bir alıştırma öner.',creative:'\n\nSomut ve özgün öneriler geliştir. En iyi fikri kısa bir örnekle göster.'})[prefs.tone]||''
}
function fill(t,k){
 if(!text||text.readOnly)return;
 if(pro){$('mode').value=['kod','code'].includes(k)?'code':'text';$('mode').dispatchEvent(new Event('change'))}else classic().set(k==='kod'?'kod':'sohbet');
 text.setRangeText(t,text.selectionStart,text.selectionEnd,'end');text.dispatchEvent(new Event('input',{bubbles:true}));api().resize();text.focus()
}
function download(t){
 if(!t)return;
 let url=URL.createObjectURL(new Blob([t],{type:'text/markdown;charset=utf-8'})), a=node('a');a.href=url;a.download='MiMo-'+new Date().toISOString().slice(0,10)+'.md';a.click();setTimeout(()=>URL.revokeObjectURL(url),30000)
}
const mascot="<svg viewBox=\"0 0 280 163\" xmlns=\"http://www.w3.org/2000/svg\" class=\"mxMascot\" aria-hidden=\"true\">\n<defs>\n<linearGradient id=\"body\" x1=\".2\" y1=\"0\" x2=\".63\" y2=\"1\"><stop stop-color=\"#f8fffe\"/><stop offset=\".3\" stop-color=\"#c4fbf0\"/><stop offset=\".8\" stop-color=\"#60dfbb\"/><stop offset=\"1\" stop-color=\"#069d8a\"/></linearGradient>\n<linearGradient id=\"ear\" x2=\".85\" y2=\"1\"><stop stop-color=\"#57efd2\"/><stop offset=\".6\" stop-color=\"#09bc9d\"/><stop offset=\"1\" stop-color=\"#087e79\"/></linearGradient>\n<linearGradient id=\"glass\" x2=\"0\" y2=\"1\"><stop stop-color=\"#335370\"/><stop offset=\".54\" stop-color=\"#102539\"/><stop offset=\"1\" stop-color=\"#1a3850\"/></linearGradient>\n<radialGradient id=\"shade\"><stop stop-color=\"#087861\" stop-opacity=\".24\"/><stop offset=\"1\" stop-color=\"#29c199\" stop-opacity=\"0\"/></radialGradient>\n<path id=\"star\" d=\"M0-12 Q1-2 10 0Q1 1 0 12Q-1 1-10 0Q-1-2 0-12\"/>\n</defs>\n<ellipse cx=\"142\" cy=\"148\" rx=\"68\" ry=\"10\" fill=\"url(#shade)\"/>\n<use href=\"#star\" transform=\"translate(45,72) scale(1.1)\" fill=\"#84ade8\"/><use href=\"#star\" transform=\"translate(205,26) scale(1.28)\" fill=\"#ffc05d\"/><use href=\"#star\" transform=\"translate(227,45) scale(.53)\" fill=\"#ffa7b1\"/>\n<g class=\"float\" transform=\"rotate(-6,136,78)\">\n<path d=\"M132 41Q128 17 149 16\" fill=\"none\" stroke=\"#058577\" stroke-width=\"5\" stroke-linecap=\"round\"/><circle cx=\"150\" cy=\"16\" r=\"8.5\" fill=\"url(#ear)\"/><circle cx=\"148\" cy=\"13\" r=\"3\" fill=\"#dbfff5\"/>\n<rect x=\"62\" y=\"68\" width=\"24\" height=\"41\" rx=\"12\" fill=\"url(#ear)\"/><rect x=\"185\" y=\"68\" width=\"24\" height=\"41\" rx=\"12\" fill=\"url(#ear)\"/>\n<path d=\"M81 54Q93 28 138 32Q196 32 198 78Q205 131 145 133L113 132Q87 144 87 134L89 121Q60 106 81 54Z\" fill=\"url(#body)\" stroke=\"#66d7c1\" stroke-width=\"1.5\"/>\n<path d=\"M90 53Q111 28 162 39\" fill=\"none\" stroke=\"white\" opacity=\".85\" stroke-linecap=\"round\" stroke-width=\"5\"/>\n<rect x=\"84\" y=\"54\" width=\"104\" height=\"65\" rx=\"30\" fill=\"#22b694\"/><rect x=\"85\" y=\"56\" width=\"102\" height=\"60\" rx=\"29\" fill=\"url(#glass)\" stroke=\"#b2fff0\" stroke-width=\"1.5\"/>\n<path d=\"M97 72Q101 62 123 62\" fill=\"none\" stroke=\"#fff\" stroke-width=\"4\" stroke-linecap=\"round\" opacity=\".22\"/>\n<g class=\"blink\" fill=\"#7dffdf\"><rect x=\"108\" y=\"74\" width=\"11\" height=\"21\" rx=\"5.5\"/><rect x=\"151\" y=\"74\" width=\"11\" height=\"21\" rx=\"5.5\"/></g>\n<path d=\"M128 94Q135 103 142 94\" fill=\"none\" stroke=\"#a0ffec\" stroke-width=\"3.8\" stroke-linecap=\"round\"/>\n<g fill=\"#ff9cb4\"><ellipse cx=\"106\" cy=\"98\" rx=\"6\" ry=\"2.6\"/><ellipse cx=\"164\" cy=\"98\" rx=\"6\" ry=\"2.6\"/></g>\n<path d=\"M226 117Q205 120 203 101Q197 92 203 90Q206 89 211 95L211 81Q211 74 217 77L220 90L223 78Q226 73 230 78L229 92Q235 80 239 85Q242 90 235 103Q232 113 226 117\" fill=\"url(#body)\" stroke=\"#35b89f\" stroke-width=\"1.3\"/>\n<path d=\"M241 68l6-6m-1 15 8-2\" stroke=\"#0db79c\" stroke-width=\"3\" stroke-linecap=\"round\"/>\n</g></svg>\n";
function welcome(section){
 section.replaceChildren();section.classList.add('mxHello');section.insertAdjacentHTML('beforeend',mascot+'<h1>Bugün ne <em>yapalım?</em></h1><p>Konuşarak başla ya da aklındakini yaz.</p>');
 const cards=node('div','mxIdeas');let groups=[
  ['AudioLines','Sesli sohbet','Birlikte konuşalım',()=>$(pro?'talk':'mxTalk')?.click()],
  ['Globe','Araştır','Kaynaklarıyla bul',()=>{const b=$(pro?'research':'webAnahtar');if(b.getAttribute(pro?'aria-pressed':'aria-checked')!=='true')b.click();fill('Güncel kaynakları karşılaştırarak araştır: ')}],
  ['CodeXml','Kod yaz','Bir proje başlat',()=>fill('Birlikte çalışır bir proje hazırlayalım. Fikrim: ','kod')],
  pro?['Palette','Stüdyo','Afiş ve klip hazırla',()=>studio().open('studio')]:['ImagePlus','Dosya incele','Fotoğraf veya video',()=>$('ekDugme').click()]];
 for(let [i,name,sub,action] of groups)cards.append(btn('mxIdea','<span>'+I[i]+'</span><b>'+name+'<small>'+sub+'</small>',name,action));
 section.append(cards)
}
function settings(){
 if(MxVoice.busy)return;
 let d=node('dialog','mxSheet');
 d.innerHTML='<div class="mxLine"><h2>MiMo ayarları</h2><button aria-label="Kapat">'+I.X+'</button></div><label>Sesi yazıya çevir<select id="mxMode"><option value="">İlk kullanımda seç</option><option value="browser">Anlık yazı · Tarayıcı</option><option value="server">MiMo · Sunucu</option></select></label><p>Tarayıcı sesini kendi hizmetinde işleyebilir. Sunucu seçeneğinde kayıt MiMo’ya gider. Mikrofon yalnızca sen başlatınca açılır.</p><label>Sunucuda sessizlik süresi<select id="mxGap"><option value="480">Hızlı · 0,48 sn</option><option value="850">Dengeli · 0,85 sn</option><option value="1000">Rahat · 1 sn</option><option value="1600">Uzun ara · 1,6 sn</option></select></label><label>MiMo yanıt tarzı<select id="mxTone"><option value="auto">Doğal</option><option value="quick">Hızlı ve kısa</option><option value="tutor">Öğretmen</option><option value="creative">Yaratıcı</option></select></label><label>Görünüm<select id="mxTheme"><option value="auto">Cihaza göre</option><option value="light">Aydınlık</option><option value="dark">Gece</option></select></label><div class="mxHealth"></div><div class="mxSwitch"></div>';
 document.body.append(d); d.onclose=()=>d.remove();d.querySelector('button').onclick=()=>d.close();
 const bind=(id,val,fn)=>{const a=$(id);a.value=val;a.onchange=()=>{fn(a.value);apply()}};
 bind('mxMode',MxVoice.mode,v=>{if(v)MxVoice.setMode(v);$('mxGap').disabled=v==='browser'});
 $('mxMode').options[0].disabled=true;$('mxMode').options[1].disabled=!MxVoice.web;
 bind('mxGap',MxVoice.gap,v=>MxVoice.setGap(v));$('mxGap').disabled=MxVoice.mode==='browser';
 bind('mxTone',prefs.tone,v=>prefs.tone=v);bind('mxTheme',prefs.theme,v=>prefs.theme=v);
 const status=d.querySelector('.mxHealth'),box=d.querySelector('.mxSwitch');
 if(pro){
  const b=btn('',I.Brain+'<span></span>','Düşünme',()=>{prefs.deep=!prefs.deep;apply();paint()});
  const paint=()=>{b.lastChild.textContent=prefs.deep?'Düşünme açık':'Düşünme kapalı';b.setAttribute('aria-pressed',prefs.deep)};paint();
  if(['auto','gpu'].includes(studio().engine())){
   box.append(b);
   const label=node('label','','Canlı sohbetin sesi<select id="mxTts"><option value="device">Tarayıcı sesi</option><option value="server">MiMo Türkçe · Sunucu</option></select>');
   status.before(label);
   bind('mxTts',prefs.tts||'device',v=>prefs.tts=v)
  }
 }
 let info=node('div');status.append(info);if(pro&&studio().engine()==='offline')info.textContent='Yalnız cihaz · Çevrimiçi özellikler kapalı.';
 else{
  info.textContent='Model durumu alınıyor…';
  fetch('/api/mimo-ai/durum',{cache:'no-store'}).then(r=>r.json()).then(j=>{const models=Object.entries(j.dagitim||{}).filter(([k,v])=>v.saglikli).map(([k])=>k);
   info.textContent=(models.length?'MiMo sunucusu · '+models.join(' / '):j.model?'Ana model · '+j.model:'Model bilgisi alınamadı')+(j.surekli===true?' · Günlük süre sınırı yok.':'')+' Yoğunluk ve dosya sınırları geçerli.'
  }).catch(()=>info.textContent='Model durumu alınamadı.')
 }
 const stat=MxVoice.last;if(stat){let t=node('p');t.textContent='Son konuşma · '+(stat.first?'İlk yazı '+stat.first+' ms':stat.post?'Sunucu gidiş dönüşü '+(stat.post/1000).toFixed(2)+' sn':'')+' · Toplam '+(stat.total/1000).toFixed(2)+' sn';status.append(t)}
 if(api()?.thread())box.append(btn('',I.Download+'Sohbeti indir','Sohbeti indir',()=>download(api().thread())));
 const link=node('a','',I.ArrowUpRight+(pro?'Klasik MiMo':'MiMo 2.0'));link.href=pro?'/mimo/':'/mimo2/';box.append(link);
 d.showModal()
}
function draftUI(){
 let running=null;
 const f=$('form'),v=document.querySelector('.ses-ac');if(!v)return;
 v.id='mxTalk';v.innerHTML=I.AudioLines+'<span>Konuş</span>';v.setAttribute('aria-label','Sesli sohbet');
 let mic=btn('mxMic',I.Mic,'Sesle yaz',take);f.insertBefore(mic,v);
 let banner=node('div','mxDraft','<span role="status"></span><button type="button">Vazgeç</button>');banner.hidden=true;f.before(banner);
 banner.lastChild.onclick=()=>running?.abort();
 async function take(){
  if(running){running.stop();return}
  if(MxVoice.busy)return;
  let orig=text.value,left=orig.slice(0,text.selectionStart),right=orig.slice(text.selectionEnd);
  let insert=t=>{let a=left+(left&&!/\s$/.test(left)?' ':'')+t;text.value=a+(right&&!/^\s/.test(right)?' ':'')+right;text.setSelectionRange(a.length,a.length);classic().resize()};
  v.disabled=text.readOnly=true;banner.hidden=false;banner.firstChild.textContent='Mikrofon açılıyor…';mic.innerHTML=I.Square;mic.setAttribute('aria-label','Dinlemeyi bitir');classic().resize();
  let error='';
  try{
   running=MxVoice.start({draft:true,partial:insert,stage:s=>banner.firstChild.textContent=s==='listening'?'Dinliyorum · Bitirmek için kareye dokun':s==='writing'?'Yazıya çevriliyor…':'Mikrofon açılıyor…'});
   insert(await running.promise)
  }catch(e){text.value=orig;if(e.name!=='AbortError')error=e.message}
  finally{running=null;v.disabled=text.readOnly=false;banner.hidden=true;mic.innerHTML=I.Mic;mic.setAttribute('aria-label','Sesle yaz');classic().resize()}
  if(error){banner.hidden=false;banner.firstChild.textContent=error;setTimeout(()=>{if(!running)banner.hidden=true},5600)}
 }
 document.addEventListener('click',e=>{if(running&&!e.target.closest('.mxMic,.mxDraft,.mxChoice,#girdi'))running.abort()},true)
}
function mount(){
 const gear=btn('mxGear',I.SlidersHorizontal,'Ses ve yanıt ayarları',settings);gear.id='mxSettings';
 if(pro){
  $('model').before(gear);welcome($('intro'));
  const web=btn('mxLiveWeb','','Sesli sohbette web araması',()=>{prefs.vWeb=!prefs.vWeb;apply();paintWeb()});
  const paintWeb=()=>{web.setAttribute('aria-pressed',String(!!prefs.vWeb));web.textContent=prefs.vWeb?'Web açık':'Web kapalı';web.hidden=!['auto','gpu'].includes(studio().engine())};
  $('liveClose').before(web);paintWeb();new MutationObserver(paintWeb).observe($('live'),{attributes:true,attributeFilter:['hidden']});
  const voice=$('listen');voice.before(btn('mxLiveCfg',I.SlidersHorizontal,'Ses ayarları',()=>{if(!$('pauseLive').hidden)$('pauseLive').click();settings()}))
 }else{
  document.querySelector('.ses-orta')?.insertAdjacentHTML('afterbegin',mascot.replace(/id="/g,'id="v-').replace(/url\(#/g,'url(#v-'));
  $('rozet').after(gear);$('cekmeceAc').innerHTML=I.PanelLeft+'<span>Geçmiş</span>';$('cekmeceAc').setAttribute('aria-label','Sohbet geçmişi');
  $('yeniSohbetUst').innerHTML='<b>MiMo</b>'; $('yeniSohbetUst').setAttribute('aria-label','Yeni sohbet');
  $('gonder').innerHTML=I.ArrowUp;$('gonder').setAttribute('aria-label','Gönder');
  for(let [id,k] of [['ekDugme','Paperclip'],['webAnahtar','Globe'],['dusAnahtar','Brain']])$(id).insertAdjacentHTML('afterbegin',I[k]);
  $('ekDugme').title='Görsel veya video ekle';draftUI()
 }
}
window.MxUI={settings,fill,welcome,download,instruction,deep:()=>prefs.deep,tts:()=>prefs.tts==="server",voiceWeb:()=>!!prefs.vWeb};
if(document.readyState!=="complete")document.addEventListener("DOMContentLoaded",mount);else mount()
})();
'''
A['ses.js']=r'''/* Mertixtan Studios · İki web istemcisinin ortak Türkçe ses girişi */
(() => {
'use strict';
const Web = window.SpeechRecognition || window.webkitSpeechRecognition;
const get=(k,def)=>{try{return localStorage.getItem('mx.voice.'+k)||def}catch{return def}};
const set=(k,v)=>{try{localStorage.setItem('mx.voice.'+k,v)}catch{}};
let mode=get('source',''),gap=get('pause','850'),busy=null,last=null;
if(!Web&&mode==='browser')mode='';
function choice(){
 if(mode)return Promise.resolve(mode);
 return new Promise(resolve=>{
  const d=document.createElement('dialog');d.className='mxSheet mxChoice';
  d.innerHTML='<h2>Seni nasıl dinleyeyim?</h2><p>İstediğin zaman ses ayarlarından değiştirebilirsin.</p><button value="browser"><b>Anlık yazı</b><span>Konuşurken metni gör. Ses, tarayıcının konuşma hizmetine gidebilir.</span></button><button value="server"><b>MiMo sunucusu</b><span>Konuşman bitince kayıt Mertixtan sunucusuna gönderilir.</span></button><button value="">Vazgeç</button>';
  d.firstElementChild.nextElementSibling.nextElementSibling.hidden=!Web;
  for(const b of d.querySelectorAll('button'))b.onclick=()=>d.close(b.value);
  d.onclose=()=>{let m=d.returnValue;d.remove();if(m){mode=m;set('source',m)}resolve(m)};
  document.body.append(d);d.showModal();
  if(busy)busy.dismiss=()=>{if(d.open)d.close('')};
 });
}
function start({partial=()=>{},stage=()=>{},level=()=>{},draft=false}={}){
 if(busy)throw Error('Önce açık mikrofonu kapat.');
 let accept,decline;
 const promise=new Promise((res,rej)=>{accept=res;decline=rej});
 let rec,media,audio,stream,source,an,interval,end,timeout,finishTimer,done=false,stopping=false,startAt=0,speechAt=0,firstAt=0,heard=false,lastText='',sentAt=0;
 const net=new AbortController();
 const stopMic=()=>{
  clearInterval(interval);clearTimeout(end);
  if(rec){rec.onend=rec.onresult=rec.onerror=rec.onspeechend=rec.onstart=null;try{rec.abort()}catch{}}
  if(media){media.onstop=media.ondataavailable=media.onerror=null;try{if(media.state!=='inactive')media.stop()}catch{}}
  if(stream)stream.getTracks().forEach(t=>t.stop());
  if(source)source.disconnect();
  if(audio)audio.close().catch(()=>{});
  stream=audio=media=rec=null;source=null;
 };
 function settle(text,error){
  if(done)return;
  done=true;session.dismiss?.();stopMic();net.abort();clearTimeout(timeout);clearTimeout(finishTimer);
  if(busy===session)busy=null;
  if(error||!text?.trim())return decline(error||Error('Ses algılanmadı. Tekrar deneyebilirsin.'));
  const now=performance.now();
  last={mode,total:Math.round(now-startAt),first:firstAt?Math.round(firstAt-startAt):null,post:sentAt?Math.round(now-sentAt):null};
  accept(text.trim());
 }
 function fail(msg){settle('',Error(msg))}
 function finish(){
  if(done||stopping||!startAt)return;
  stopping=true;clearInterval(interval);clearTimeout(end);stage('writing');
  if(rec){
   try{rec.stop()}catch{}
   finishTimer=setTimeout(()=>{if(draft&&lastText)settle(lastText);else fail('Tarayıcı son metni vermedi. Ayarlardan MiMo sunucusunu seçebilirsin.')},2500)
  }else if(media?.state==='recording'){media.stop();stream.getTracks().forEach(t=>t.stop())}
 }
 const session={promise,stop:finish,abort:()=>settle('',new DOMException('Dinleme iptal edildi.','AbortError'))};
 busy=session;
 function browser(){
  rec=new Web();rec.lang='tr-TR';rec.interimResults=true;rec.continuous=false;rec.maxAlternatives=1;
  rec.onstart=()=>{if(done)return;startAt=performance.now();stage('listening');end=setTimeout(finish,60000)};
  rec.onresult=e=>{
   if(done||document.hidden)return;
   let text='',final=e.results.length>0;
   for(let j=0;j<e.results.length;j++){
    text+=e.results[j][0].transcript;
    final=final&&e.results[j].isFinal
   }
   if(!text.trim())return;
   if(!firstAt)firstAt=performance.now();lastText=text.trim();partial(lastText);
   if(final)settle(lastText);
  };
  rec.onspeechend=()=>{if(!done)finish()};
  rec.onend=()=>{if(!done){if(draft&&lastText)settle(lastText);else fail('Net bir cümle alamadım. MiMo sunucusunu da deneyebilirsin.')}};
  rec.onerror=e=>{if(done)return;fail(e.error==='not-allowed'?'Mikrofon izni gerekli.':'Anlık tanıma durdu. Ses ayarlarından MiMo sunucusuna geçebilirsin.')};
  rec.start()
 }
 async function server(){
  if(!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder)throw Error('Mikrofon için siteyi HTTPS üzerinden Chrome’da aç.');
  audio=new (window.AudioContext||window.webkitAudioContext)();
  await audio.resume();
  if(done)return;
  const a=await navigator.mediaDevices.getUserMedia({audio:{channelCount:1,echoCancellation:true,noiseSuppression:true,autoGainControl:true}});
  if(done||document.hidden){a.getTracks().forEach(t=>t.stop());return session.abort()}
  stream=a;
  let mimeType=['audio/webm;codecs=opus','audio/mp4','audio/ogg;codecs=opus'].find(x=>MediaRecorder.isTypeSupported?.(x));
  media=new MediaRecorder(a,{audioBitsPerSecond:40000,...(mimeType?{mimeType}:{})});
  let parts=[];let type=media.mimeType||mimeType||'audio/webm';
  media.ondataavailable=e=>{if(e.data.size)parts.push(e.data)};
  media.onerror=()=>fail('Mikrofon kaydı kesildi.');
  media.onstop=async()=>{
   if(done)return;
   stopMic();
   if(!heard&&!stopping)return fail('Seni duyamadım.');
   if(!parts.length||document.hidden)return fail('Kayıt alınamadı.');
   stage('writing');sentAt=performance.now();
   timeout=setTimeout(()=>net.abort(),92000);
   try{
    const resp=await fetch('/api/mimo-ses/duy',{method:'POST',credentials:'same-origin',signal:net.signal,cache:'no-store',headers:{'X-Mimo-Ses':'1','Content-Type':type.split(';')[0]},body:new Blob(parts,{type})});
    parts=[];let data=await resp.json();
    if(!resp.ok)return fail(data.hata||'Ses servisi meşgul.');
    if(!done)settle(data.metin)
   }catch{if(!done)fail('Ses sunucusu yanıt vermedi. Anlık yazıyı deneyebilirsin.')}
  };
  source=audio.createMediaStreamSource(a);an=audio.createAnalyser();an.fftSize=2048;source.connect(an);
  const samples=new Float32Array(an.fftSize);let frames=0,floor=.003;
  media.start();startAt=performance.now();stage('listening');
  end=setTimeout(finish,60000);
  interval=setInterval(()=>{
   if(done||stopping)return;
   an.getFloatTimeDomainData(samples);let sum=0;
   for(let x of samples)sum+=x*x;
   const rms=Math.sqrt(sum/samples.length),t=performance.now();
   level(rms);
   if(rms<floor*1.9)floor=.94*floor+.06*rms;
   if(rms>Math.max(.005,Math.min(.045,floor*2.9))){frames++;if(frames>=2)heard=true;if(heard)speechAt=t}else frames=0;
   if(!heard&&t-startAt>9000)return fail('Ses algılanmadı. Tekrar deneyebilirsin.');
   if(heard&&t-speechAt>=Number(gap))finish()
  },40)
 }
 (async()=>{
  let m=await choice();if(done)return;
  if(!m||document.hidden)return session.abort();
  stage('permission'); if(m==='browser')browser();else await server()
 })().catch(e=>{if(!done)fail(e.name==='NotAllowedError'?'Mikrofon izni kapalı.':e.message||'Mikrofon açılamadı.')});
 return session
}
document.addEventListener('visibilitychange',()=>{if(document.hidden)busy?.abort()});
window.addEventListener('pagehide',()=>busy?.abort());
window.MxVoice={start,get mode(){return mode},get gap(){return gap},get last(){return last},get busy(){return !!busy},web:!!Web,
 setMode(v){if(busy||!['server','browser'].includes(v)||(v==='browser'&&!Web))return;mode=v;set('source',v)},
 setGap(v){if(['480','850','1000','1600'].includes(v)){gap=v;set('pause',v)}}
}
})();
'''
A['second.js']=r'''function xr(e,t,r=()=>{}){
 let a=t||(text=>{if(e===et&&ie())i("heard").textContent=text});
 if(y)return Te("listen",[g.engine==="offline"],(n,o)=>o==="progress"?r(n):a(n));
 if(g.engine==="offline")return Promise.reject(Error("Yalnız cihaz modunda ses kaydı sunucuya gitmez. Tarayıcıda metinle devam et."));
 let c=MxVoice.start({draft:!!t,partial:a,stage:s=>{const msg=s==="listening"?"Dinliyorum…":s==="writing"?"Yazıya çevriliyor…":"Mikrofon açılıyor…";r(msg);if(!t&&e===et&&ie())i("liveTitle").textContent=msg}});
 G=c;return c.promise.finally(()=>{if(G===c)G=null})
}

let mxReading;
function mxMute(){if(mxReading){mxReading.abort();mxReading=null}}
async function mxSay(text){
 mxMute();
 const ctrl=new AbortController(), signal=ctrl.signal;
 mxReading=ctrl;
 let alarm;
 try{
  let rest=String(text).replace(/[*_#]/g,'').trim();
  while(rest&&!signal.aborted){
   let cut=rest.length<381?rest.length:Math.max(rest.lastIndexOf('. ',375)+1,rest.lastIndexOf(' ',378));
   if(cut<100&&rest.length>380)cut=380;
   const metin=rest.slice(0,cut);rest=rest.slice(cut).trimStart();
   alarm=setTimeout(()=>ctrl.abort(),40000);
   let res=await fetch('/api/mimo-ses/oku',{method:'POST',signal,headers:{'X-Mimo-Ses':'1','Content-Type':'application/json'},body:JSON.stringify({metin})});
   if(!res.ok)throw Error('Ses sunucusu meşgul. Ayarlardan tarayıcı sesini seçebilirsin.');
   const blob=await res.blob();clearTimeout(alarm);
   if(signal.aborted)break;
   const url=URL.createObjectURL(blob), audio=new Audio(url);
   audio.playbackRate=Math.min(1.5,Math.max(.65,Number(i("rate").value)||1));
   try{await new Promise((ok,fail)=>{
    audio.onended=ok;
    audio.onerror=()=>fail(Error('MiMo sesi çalınamadı.'));
    signal.addEventListener('abort',()=>{audio.pause();ok()},{once:true});
    audio.play().catch(()=>fail(Error('Tarayıcı sesi başlatmadı. Ayarlardan tarayıcı sesini seçebilirsin.')))
   })}finally{audio.pause();audio.removeAttribute('src');URL.revokeObjectURL(url)}
  }
 }finally{clearTimeout(alarm);if(mxReading===ctrl)mxReading=null}
}
'''
A['classic.js']=r'''// Ortak ses hattı, klasik sohbet köprüsü
let mxSession=null,mxLevel=0;
function mikrofonKapat(){mxSession?.abort();mxSession=null;mxLevel=0;olcer=null}
async function dinle(){
 sus();
 const bu=++tur;
 sen.textContent=cevap.textContent='';satirCiz();eskiCiz();
 gec('izin');
 try{
  baglam();
  const a=MxVoice.start({
   partial:t=>{if(bu===tur){sen.textContent=t;satirCiz();satirlar.scrollTop=satirlar.scrollHeight}},
   level:v=>{mxLevel=v},
   stage:s=>{if(bu===tur)gec(s==='listening'?'dinliyor':s==='writing'?'yaziyor':'izin')}
  });
  mxSession=a;
  const text=await a.promise;
  if(bu!==tur||ekran.hidden||document.hidden)return;
  mxSession=null;sen.textContent=text;satirCiz();satirlar.scrollTop=satirlar.scrollHeight;
  const id=kopru.gonder(text,EK,webAcik);
  if(!id)return hata('Önceki yanıt henüz gönderiliyor.');
  gec('dusunuyor');izle(id,bu)
 }catch(e){
  if(bu!==tur)return;
  if(e.name==='AbortError')return gec('hazir','Sıra sende','Mikrofon kapalı.');
  hata(e.message)
 }
}
function bitir(){mxSession?.stop()}
let mxAuto=false,mxTimer=0;
const mxAutoButton=dugme('mxAuto','',()=>{setAuto(!mxAuto);if(mxAuto&&durum==='hazir')dinle()});
function setAuto(v){
 clearTimeout(mxTimer);mxAuto=v;
 mxAutoButton.setAttribute('aria-pressed',String(v));
 mxAutoButton.textContent=v?'Yanıttan sonra dinle · Açık':'Yanıttan sonra dinle · Kapalı';
}
altlik.prepend(mxAutoButton);setAuto(false);
function mxNext(bu){
 if(!mxAuto||ekran.hidden||document.hidden||bu!==tur)return;
 mxTimer=setTimeout(()=>{if(mxAuto&&bu===tur&&!ekran.hidden&&!document.hidden&&durum==='hazir')dinle()},350)
}
document.addEventListener('visibilitychange',()=>{if(document.hidden)setAuto(false)});
window.addEventListener('pagehide',()=>setAuto(false));
'''
CHECK={'index.html': None, 'mimo/index.html': None, 'mimo2/index.html': None, 'mimo/mimo-app.js': '47bdb2d5de8aaf85cfdcf4f3213d7cbd8c57f1dd47e6a8f6eb77bf0216dc4b6c', 'mimo/mimo-ses.js': '1f598b774d96d1580df70c47a689e476864903dfaba6439da2396cb2fb73f2fa', 'mimo2/app.js': '2f0ea738c6c51f14d84c8f62a025a0fdb06356451ce123cd4f764c7f423eda2c', 'mimo/sw.js': 'c5c327553f2270bd5c281cfce5d2c5e8b49f25cc2c23fb45546410f1e6666a63', 'mimo2/sw.js': 'b1fe9e941981e038d28106c8ff7237efd074d3878e35b629f95fee706df933a5'}
EXPECTED={'mimo/mx-mimo-app.js': '7b469380e5b85660b275c4c5593e5370302db3726c35f274af4340b6d246d250', 'mimo/mx-mimo-ses.js': 'b0b3360b5952055d5b4b1938c075c23c31accb577ceef223783662a2462e6860', 'mimo/mx-voice.js': '56eaaca721e5717a56668b51e6372557f33c345efaf7aa7693aff195381f98db', 'mimo/mx-ui.js': '41a7184f8c74e7c1bec8f499aa551920a67dbfd54ae992992d38f76de4da470f', 'mimo/mx-ui.css': '66a6c23a1f5f84bcd2acd65bd43d609e1a49351e016a0e68c5cc2299439b8b62', 'mimo/sw.js': '0578c27fa26a4e56f909c866538e359f5d63e568bb2ecfb9f43c5f8deebc9744', 'mimo2/mx-app.js': 'c69222e3393c64823669050cd7ae6be74f4515067f265b7f88fc5c4fa9fed445', 'mimo2/mx-voice.js': '56eaaca721e5717a56668b51e6372557f33c345efaf7aa7693aff195381f98db', 'mimo2/mx-ui.js': '41a7184f8c74e7c1bec8f499aa551920a67dbfd54ae992992d38f76de4da470f', 'mimo2/mx-ui.css': '66a6c23a1f5f84bcd2acd65bd43d609e1a49351e016a0e68c5cc2299439b8b62', 'mimo2/sw.js': '1560052bca01e21d87752743e84fdf67d4dd86087c4fcc8f476b754dcb82c4bf'}
def once(s,a,b):
    if s.count(a)!=1:raise ValueError('MiMo sürümü değişmiş. '+a[:44])
    return s.replace(a,b,1)
def section(s,start,end,new):
    if s.count(start)!=1:raise ValueError('Bölüm değişmiş. '+start[:35])
    i=s.index(start);j=s.index(end,i+len(start))
    return s[:i]+new+s[j:]
def edit(s,pairs):
    for a,b in pairs:s=once(s,a,b)
    return s
def classic_voice(s):
    s=section(s,'// ---------- dinleme','// ---------- sunucu',A['classic.js'])
    s=section(s,'async function yaziyaCevir(', '// ---------- cevabı izleme','')
    return edit(s,[
     ('function kapat() {','function kapat() { setAuto(false);'),
     ('const vazgec = () => { sus();','const vazgec = () => { setAuto(false);sus();'),
     ("konusuyor: ['Sustur', () => { sustur();","konusuyor: ['Sustur', () => { setAuto(false);sustur();"),
     ('izlenen = null; gec(\'hazir\', \'Sıra sende\', "Devam etmek için Konuş\'a bas.");',"""izlenen=null;gec('hazir','Sıra sende',mxAuto?'Birazdan yeniden dinleyeceğim.':'Devam etmek için Konuş’a bas.');mxNext(bu);"""),
     ('if (!olcer) return 0;', "if (!olcer) return durum==='dinliyor' ? mxLevel : 0;"),
     ('}, 200);','}, 95);'),
     ("Susunca kendim anlarım. İstersen Bitti'ye bas.","Cümlen bitince kısa bir ara ver."),
     ('Ses kaydın saklanmaz, yazıya çevrilince silinir.',"Yanıt için metin MiMo’ya gönderilir."),
     ("if(bu===tur)gec(s===", """if(bu===tur)not.textContent=MxVoice.mode==='browser'?'Anlık yazı · Tarayıcının ses hizmeti':'MiMo · Ses sunucusu';
     if(bu===tur)gec(s==="""),
     ('ust.append(kapatDugme, webDugme);',"""const mxPref=dugme('ust-dugme','Ses ayarı',()=>{setAuto(false);sus();gec('hazir','Sıra sende','Tekrar başlatmak için Konuş’a dokun.');MxUI.settings()});
ust.append(kapatDugme,mxPref,webDugme);"""),
     ("const KAYIT_EN_UZUN = 60000, SUSMA = 2000, SES_YOK = 8000;",''),
     ('if (bu !== tur) return clearInterval(izleZaman);','if (bu !== tur) return;')])
def classic(s):
    s=section(s,"    ekle('Sıra yok:",'    if (Number.isInteger(s.calisan)',"""    ekle('Metin, kod, görsel ve video analizi desteklenir. Hız sunucu yüküne bağlıdır. Ses, istek ve dosya sınırları uygulanır.');
    if(s.model) ekle('Ana model · '+kacir(s.model));
""")
    s=section(s,"  k.append(el('h1', '', 'MIMO'));","  return k;\n}\nfunction akisCiz","  MxUI.welcome(k);\n")
    return edit(s,[
     ("en_cok: tur === 'code' ? 3000 : 1500", "en_cok: tur === 'code' ? 3000 : g.sesli ? 320 : 1500"),
     ('JSON.stringify({ tip, mesaj: metin +','JSON.stringify({ tip, sesli: !!gonder.sesEki, mesaj: metin +'),
     ("const ortak = { sira: v.sira,", "const ortak = { mxModel: typeof v.model==='string'?v.model.slice(0,60):null, sira: v.sira,"),
     ("const onceki = m.durum;","const onceki = m.durum; if(v.mxModel)m.mxModel=v.mxModel;"),
     ("el('div', 'mimo-ad', 'MIMO')", "el('div', 'mimo-ad', m.mxModel?'MiMo · '+m.mxModel:'MiMo')"),
     ('setTimeout(yokla, 1200)' ,'setTimeout(yokla, 280)'),
     ('hizli ? 1200 : 4000','hizli ? (suan()-m.basladi<12000 ? 550 : 1150) : 3500'),
     ("localStorage.getItem('mimoGunPaneli') !== 'kapali'","localStorage.getItem('mimoGunPaneli') === 'acik'"),
     ("metin = 'Açık';","metin = 'Süre sınırı yok';"),
     ("b.disabled = D.gonderiliyor ||","b.disabled = g.readOnly || D.gonderiliyor ||"),
     ("metin + (gonder.sesEki || '')", "metin + (gonder.sesEki || MxUI.instruction(tip))"),
     ("gonder(metin, 'sohbet');","gonder(metin, 'sohbet', []);"),
     ("if (!gidenEkler.length && !oncekiYok)","if (!gidenEkler.length && !oncekiYok && !gonder.sesEki)"),
     ("if (D.gonderiliyor) return null;","if (D.gonderiliyor || $('girdi').readOnly) return null;"),
     ("const EN_COK_SOHBET = 60;",''),
     ("  if (D.sohbetler.length > EN_COK_SOHBET) D.sohbetler.length = EN_COK_SOHBET;",""),
     ('/* depo dolu: sessizce geç */',"""if(k===DEPO_SOHBET&&!window.mxFull){window.mxFull=true;setTimeout(()=>alert('Depolama dolu. Değişiklikler kaydedilemedi. Sohbetini indirip yer aç.'),1)}"""),
     ("const liste = D.sohbetler.filter((s) => s.mesajlar.length);","""const query=($('mxSearch')?.value||'').trim().toLocaleLowerCase('tr');
  const liste=D.sohbetler.filter(s=>s.mesajlar.length&&(!query||s.mesajlar.some(m=>(m.metin||'').toLocaleLowerCase('tr').includes(query))));"""),
     ("el('li', 'liste-bos', 'Henüz sohbet yok.')","el('li','liste-bos',query?'Eşleşme bulunamadı.':'Henüz sohbet yok.')"),
     ("  $('cekmeceAc').onclick = cekmeceAc;", "  $('mxSearch').oninput=cekmeceCiz;\n  $('cekmeceAc').onclick = cekmeceAc;"),
     ('ey.append(k);',"""ey.append(k);
    const save=el('button','metin-dugme','İndir');save.onclick=()=>MxUI.download(m.metin);ey.append(save);
    const more=el('button','metin-dugme','Devam et');more.onclick=()=>MxUI.fill('Son yanıtı kaldığın yerden, tekrar etmeden sürdür.',m.tip);ey.append(more);"""),
     ("// >>> sesli sohbet", """window.mxClassic={set:kipSec, thread:()=>seciliSohbet()?.mesajlar.map(m=>(m.rol==='mimo'?'MiMo':'Sen')+'\\n'+m.metin).join('\\n\\n'),id:()=>D.seciliId||'new',resize:()=>{boyutla();gonderDurumu()}};
// >>> sesli sohbet""")])
def second(s):
    s=section(s,'function xr(e,t,r=()=>{})','var F=null,R=i("input"),',A['second.js'])
    return edit(s,[
     ('e.research.refs[0].text)', '(e.research.refs[0].text||e.research.refs[0].title))'),
     ('#dictate,#discardSpeech,#dictationBar,#input,#send','#dictate,#discardSpeech,#dictationBar,#input,#send,.mxChoice'),
     ('function B(e,t,r){t!==void','function B(e,t,r){if(ee&&e.voice&&ie()&&r){i("spoken").textContent=r;i("captions").scrollTop=i("captions").scrollHeight}t!==void'),
     ('function se(){Le++' ,'function se(){mxMute();Le++'),
     ('await Mr(a.a,!0)','await (!y&&MxUI.tts()&&["auto","gpu"].includes(g.engine)?mxSay(a.a):Mr(a.a,!0))'),
     ('E("b","","MiMo");n.prepend','E("b","",r.mxModel?"MiMo · "+r.mxModel:"MiMo");n.prepend'),
     ('R.maxLength-a.length' ,'(R.maxLength<0?Infinity:R.maxLength)-a.length'),
     ('R.value.length>=R.maxLength','R.maxLength>=0&&R.value.length>=R.maxLength'),
     ('},5500);try{y?', '},y?5500:MxVoice.mode==="browser"?3400:94000);try{y?'),
     ('await Xe(o<25?2200:5e3)','await Xe(document.hidden?5000:o<12?550:o<30?1100:2200)'),
     ('await Xe(500)}}catch(r)','await Xe(240)}}catch(r)'),
     ('W.length>60&&(W.length=60),',''),
     ('let n={q:e,id:Et(),kind:t,a:"",file:', 'let n={q:e,id:Et(),kind:t,voice:!!ee,a:"",file:'),
     ('g.net&&g.engine!=="offline"&&!r&&','g.net&&g.engine!=="offline"&&!r&&!["gpu","auto"].includes(g.engine)&&'),
     ('+d)}],en_cok:e.kind==="code"?8000:8000','''+d+(e.voice?"\\n\\nSesli sohbet için doğal, kısa ve doğrudan cevap ver.":MxUI.instruction(e.kind)))}],web:(e.voice?MxUI.voiceWeb():!!g.net)&&!r,dusunme:!e.voice&&MxUI.deep(),en_cok:e.voice?320:8000'''),
     ('if(_e(t),n.durum==="bitti")','if(typeof n.model==="string")e.mxModel=n.model.slice(0,60);if(Array.isArray(n.kaynaklar)&&n.kaynaklar.length)e.research={label:"Web kaynakları",refs:n.kaynaklar.filter(k=>k&&typeof k.url==="string"&&k.url.startsWith("https://")).slice(0,8).map(k=>({title:String(k.baslik||k.title||k.url||"Kaynak"),url:Ga(k.url||k.adres||"")})).filter(k=>k.url?.startsWith("https://"))};if(_e(t),n.durum==="bitti")'),
     ('navigator.serviceWorker.register("./sw.js").catch(()=>{});})();','''navigator.serviceWorker.register("./sw.js").catch(()=>{});
window.mxStudio={thread:()=>nt()?.rows.map(m=>"Sen\\n"+m.q+"\\n\\nMiMo\\n"+m.a).join("\\n\\n"),engine:()=>g.engine,open:C,resize:P,id:()=>re||"new"};
})();''')])
def rootpage(s):
    one='<!-- MXKART-MIMO-UYG BASLA -->';two='<!-- MERTIXTAN MIMO 2.0 START -->'
    a=s.index(one);b=s.index(two)
    close='<!-- MXKART-MIMO-UYG BITIR -->'
    last=s.index(close,a)+len(close)
    if b>=a:raise ValueError('Kart sırası farklı')
    c=s[a:last]
    c=edit(c,[('>MIMO</h3>','>MiMo</h3>'),('fa-mobile-screen','fa-microphone-lines'),('UYGULAMA','KLASİK'),("MIMO'nun kendi uygulaması. Sohbet et, soru sor ve kod yazdır. Telefonuna ana ekran uygulaması olarak ekleyebilirsin.","Sesli sohbet et, konuşurken yazıya dök, kaynakları araştır. Görsellerini ve videolarını birlikte inceleyelim."),('7/24 açık · Sırasız','Sesli sohbet')])
    two_end='<!-- MERTIXTAN MIMO 2.0 END -->'
    if s.count(one)!=1 or s.count(two)!=1 or s.count(close)!=1 or s.count(two_end)!=1 or s[s.index(two_end)+len(two_end):a].strip():raise ValueError('Kart yapısı değişti')
    rest=s[b:a].replace('YENİ</span>','STÜDYO</span>').replace('Sohbet et, araştır, kod yaz ve dosya oluştur. Görsel, video ve ses araçlarını stüdyoda keşfet.','Sesle yaz, modelini seç, kod üret. Stüdyoda afiş tasarla ve klip oluştur.')
    s=s[:b]+c+'\n                '+rest+s[last:]
    s=once(s,"location.hash==='#mimo')location.replace('/mimo2/')","location.hash==='#mimo')location.replace('/mimo/')")
    import re
    prefix,rest=s.split(one,1)
    prefix,count=re.subn(r'<a href="/mimo2/"[^>]*>\s*<i[^>]*></i>\s*MiMo 2\.0\s*</a>',lambda m:m[0].replace('/mimo2/','/mimo/').replace('MiMo 2.0','MiMo'),prefix)
    if count!=2:raise ValueError('MiMo bağlantıları değişmiş')
    return prefix+one+rest
def make(old):
    files={}
    for d,fn,f in [('mimo',classic,'mimo-app.js'),('mimo2',second,'app.js')]:
        def read(k):return old[d+'/'+k]
        def put(k,v):files[d+'/'+k]=v
        pro=d=='mimo2'
        v='mx30v1'
        put('mx-'+f,fn(read(f)))
        if not pro:put('mx-mimo-ses.js',classic_voice(read('mimo-ses.js')))
        tools='<script defer src="mx-voice.js?v='+v+'"></script><script defer src="mx-ui.js?v='+v+'"></script>'
        h=read('index.html')
        if pro:h=once(h,'<script defer src="app.js',tools+'<script defer src="app.js')
        else:
            h=once(h,'<script src="mimo-app.js',tools+'<script src="mimo-app.js')
            h=once(h,'<ol class="sohbet-listesi"','<input type="search" id="mxSearch" aria-label="Geçmişte ara" placeholder="Mesajlarda ara"><ol class="sohbet-listesi"')
        h=once(h,'</head>','<link rel="stylesheet" href="mx-ui.css?v='+v+'"></head>')
        sw=read('sw.js')
        for name,vers in ([('app.js','20006')] if pro else [('mimo-app.js','11-sinirsiz-sesb89c'),('mimo-ses.js','a803bab7')]):
            h=once(h,name+'?v='+vers,'mx-'+name+'?v='+v)
            sw=once(sw,name+'?v='+vers,'mx-'+name+'?v='+v)
        sw=once(sw,'mimo2-assets-20006' if pro else 'mimo-k-11-sinirsiz-sesb89c',('mimo2-assets-' if pro else 'mimo-k-')+v)
        sw=once(sw,"['./',","['./','./mx-voice.js?v="+v+"','./mx-ui.js?v="+v+"','./mx-ui.css?v="+v+"',")
        if pro:sw=once(sw,'self.clients.claim(),',"self.clients.claim(),caches.delete('mimo2-assets-20006'),")
        put('mx-voice.js',A['ses.js']);put('mx-ui.js','/* '+A['LICENSE.txt']+' */\n'+A['ui.js']);put('mx-ui.css',A['ui.css'])
        put('index.html',h);put('sw.js',sw)
    files['index.html']=rootpage(old['index.html'])
    return files


def require(test,msg):
    if not test: raise ValueError(msg)
def checksum(data):
    return hashlib.sha256(data).hexdigest()
def regular(p):
    require(p.resolve()==p,'Bağlantı yolu reddedildi '+p.name)
    if not p.exists():return None
    i=p.lstat()
    require(stat.S_ISREG(i.st_mode) and i.st_size<3000000 and i.st_nlink==1 and not i.st_mode&0o7000, 'Beklenmeyen dosya '+p.name)
    return p.read_bytes()
def obj(data):
    return checksum(data) if data is not None else None
def atomic(p,current,data):
    require(regular(p)==current,'Dosya eşzamanlı değişti '+p.name)
    if data is None:
        if current is not None:p.unlink()
    else:
        info=p.stat() if current is not None else (p.parent/'index.html').stat()
        fd,t=tempfile.mkstemp(prefix='.mx-yaz-',dir=p.parent)
        try:
            with os.fdopen(fd,'wb') as f:
                f.write(data)
                f.flush()
                if os.geteuid()==0:os.fchown(f.fileno(),info.st_uid,info.st_gid)
                os.fchmod(f.fileno(),stat.S_IMODE(info.st_mode) if current is not None else 0o644)
                os.fsync(f.fileno())
            require(regular(p)==current,'Dosya değişti '+p.name)
            os.replace(t,p)
        finally:
            if os.path.exists(t):os.unlink(t)
    d=os.open(p.parent,os.O_DIRECTORY|os.O_RDONLY)
    try:os.fsync(d)
    finally:os.close(d)

def validate(root,data,lab):
    for name,b in data.items():
        require(regular(root/name)==b,'Disk doğrulaması başarısız '+name)
    if lab:return
    def fetch(name):
        url='https://mertixtanstudios.com/'+name.replace('index.html','')+'?mxcheck='+str(time.time_ns())
        for local in (True,False):
            args=['/usr/bin/curl','-q','--noproxy','*','-fsS','--max-time','7','--max-filesize','3000000','-H','Cache-Control: no-cache']
            if local:args+=['--resolve','mertixtanstudios.com:443:127.0.0.1']
            try:
                res=subprocess.run(args+[url],capture_output=True,timeout=9)
                b=res.stdout
                if res.returncode:continue
                if name.startswith('api/'):
                    js=json.loads(b)
                    if isinstance(js,dict) and ('durum' in js if 'mimo-ai' in name else js.get('acik') is True):return
                elif name.endswith('index.html'):
                    if name=='index.html':
                        if b"location.hash==='#mimo')location.replace('/mimo/')" in b and b'id="mx-mimo2"' in b and b'href="/mimo/"' in b:return
                    elif b'mx-ui.js?v=mx30v1' in b and (b'mx-app.js?v=mx30v1' if name.startswith('mimo2/') else b'mx-mimo-ses.js?v=mx30v1') in b:return
                elif b==data[name]:return
            except (ValueError,subprocess.TimeoutExpired):pass
        raise ValueError('HTTPS doğrulaması başarısız /'+name)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(fetch,[*data,'api/mimo-ai/durum','api/mimo-ses/durum']))

def transform(old):
    for name,digest in CHECK.items():
        v=old[name]
        require(v is not None,'Bulunamadı '+name)
        if digest:
            require(checksum(v.replace(b'\r\n',b'\n').strip())==digest,'Sürüm değişmiş '+name)
    return {k:v.encode() for k,v in make({n:b.decode() for n,b in old.items()}).items()}

def main():
    os.umask(0o077)
    args=sys.argv[1:]
    src=Path(__file__).resolve()
    lab=len(args)==2 and args[0]=='--test'
    back=args==['--geri']
    require(not args or lab or back,'Seçenekler --test DİZİN veya --geri')
    folder=src.parent if back else None
    meta=None
    if back:
        require(folder.name.startswith('mimo-yedek-') and folder.stat().st_uid==os.geteuid() and not folder.stat().st_mode&0o077,'Yedekteki kur.py ile çalıştır.')
        meta=json.loads(regular(folder/'kayit.json'))
        lab=meta['lab']
    root=Path(meta['root'] if back else args[1]).absolute() if lab else WEB
    require(not lab or (root!=WEB and WEB not in root.parents),'Canlı site test dizini olamaz.')
    require(lab or (os.geteuid()==0 and Path('/usr/bin/curl').is_file()),'Site sunucusunda root ve curl gerekli.')
    for d in (root,root/'mimo',root/'mimo2'):
        require(d.is_dir() and d.resolve()==d, 'Site dizini bulunamadı veya bağlantı '+str(d))
    lock=os.open(root,os.O_DIRECTORY|os.O_NOFOLLOW|os.O_RDONLY)
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    if back:
        require(str(root)==meta['root'],'Yedek siteyle eşleşmiyor.')
        old={n:regular(folder/n) for n in CHECK}
    else:
        old={n:regular(root/n) for n in CHECK}
        if all(b'mx-ui.js?v=mx30v1' in (old[n] or b'') for n in ('mimo/index.html','mimo2/index.html')):
            require(all(obj(regular(root/n))==v for n,v in EXPECTED.items()) and b"location.hash==='#mimo')location.replace('/mimo/')" in (old['index.html'] or b''),'Kısmi veya farklı bir sürüm kurulu. Üzerine yazılmadı.')
            print('Bu MiMo güncellemesi zaten kurulu.');return
    delta=transform(old)
    files=sorted(delta,key=lambda n: (3 if n=='index.html' else 2 if n.endswith('/sw.js') else 1 if n.endswith('index.html') else 0,n))
    if back:
        files.reverse()
        require({n:checksum(v) for n,v in delta.items()}==meta['new'],'Yedek doğrulanamadı.')
    for n in CHECK:
        require(obj(old[n])==(meta['old'][n] if back else obj(regular(root/n))),'Kaynak değişti '+n)
    before={n:old.get(n) for n in files}
    if not back:
        for n in files:require(regular(root/n)==before[n],'Başka bir dosyanın üzerine yazılmadı '+n)
        base=root.parent if lab else Path('/root')
        require(base.resolve()==base and base!=root and root not in base.parents,'Yedek konumu uygun değil.')
        folder=Path(tempfile.mkdtemp(prefix='mimo-yedek-',dir=base))
        record={'root':str(root),'lab':lab,'old':{k:checksum(v) for k,v in old.items()},'new':{k:checksum(v) for k,v in delta.items()}}
        for n,data in {**old,'kur.py':src.read_bytes(),'kayit.json':json.dumps(record).encode()}.items():
            dst=folder/n
            dst.parent.mkdir(exist_ok=True)
            with dst.open('xb') as f:
                f.write(data);f.flush();os.fsync(f.fileno())
            require(regular(dst)==data,'Yedek doğrulanamadı.')
        print('Özel yedek hazır. Geri almak için', 'python3 -I -S -X utf8 '+str(folder/'kur.py')+' --geri', flush=True)
    else:
        before,delta=delta,before
        for n in files:require(regular(root/n) in (before[n],delta[n]),'Sonradan değişmiş '+n)
    changed=[]
    def stop(*_):raise KeyboardInterrupt()
    for sig in (signal.SIGHUP,signal.SIGTERM):signal.signal(sig,stop)
    try:
        for n in files:
            if back and regular(root/n)==delta[n]:continue
            changed.append(n)
            atomic(root/n,before[n],delta[n])
        print('Dosyalar ve bağlantılar kontrol ediliyor…',flush=True)
        validate(root,delta,lab or back)
    except BaseException:
        for sig in (signal.SIGHUP,signal.SIGTERM,signal.SIGINT):signal.signal(sig,signal.SIG_IGN)
        issues=[]
        for n in reversed(changed):
            try:
                got=regular(root/n)
                if got==delta[n]:atomic(root/n,got,before[n])
                if regular(root/n)!=before[n]:issues.append(n)
            except Exception:issues.append(n)
        if issues:print('Elle kontrol gerekli',issues,folder)
        else:print('Değişiklikler geri alındı.')
        raise
    print('Geri alındı.' if back else 'Yerel deneme tamamlandı.' if lab else 'MİMO GÜNCELLENDİ · Klasik /mimo/ · Stüdyo /mimo2/ · Ses ve model servisleri yanıt verdi.')
if __name__=='__main__':
    try:main()
    except KeyboardInterrupt:print('İşlem durduruldu.');sys.exit(130)
    except Exception as e:print('DURDU |',str(e)[:220]);sys.exit(1)
