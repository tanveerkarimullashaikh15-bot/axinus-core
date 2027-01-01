# AXINUS ADDON 8u - "Gesture" chip (toggles the app's hand-gesture mode: front camera, on-device only) + voice words "gesture on/off".
GEST_JS = """<script>(function(){if(!window.AXAND||!AXAND.gestureToggle)return;
var b=document.createElement('button');b.className='chip';b.id='gsb';var u=function(){var on=AXAND.gestureOn(),er='';try{er=AXAND.gestureErr?String(AXAND.gestureErr()):'';}catch(e){}b.textContent='\\u270B Gesture: '+(on?'ON':'OFF'+(er?' ('+er.slice(0,45)+')':''));};u();
var tt=function(m){var d=document.createElement('div');d.textContent=m;d.style.cssText='position:fixed;left:50%;bottom:110px;transform:translateX(-50%);background:#222;color:#fff;padding:10px 16px;border-radius:14px;z-index:99999;font:14px sans-serif;max-width:80%;text-align:center';document.body.appendChild(d);setTimeout(function(){d.remove();},3500);};
var fb=document.createElement('button');fb.id='gsf';fb.textContent='\\u270B';fb.style.cssText='position:fixed;right:12px;top:70px;width:38px;height:38px;border-radius:50%;border:1px solid #555;background:#1a1a1a;color:#fff;font-size:18px;z-index:9999;opacity:.85';
var uf=function(){fb.style.borderColor=AXAND.gestureOn()?'#2ecc71':'#555';fb.style.background=AXAND.gestureOn()?'#14351f':'#1a1a1a';};uf();document.body.appendChild(fb);
var tg=function(){AXAND.gestureToggle();setTimeout(function(){u();uf();},2500);setTimeout(function(){u();uf();},7000);};
fb.onclick=tg;b.onclick=tg;
var hdl=function(ev){var x=document.getElementById('tx');if(!x)return;var s=x.value.toLowerCase().trim();if(!/\\bgestures?\\b|haath se control|hand control/.test(s)||s.length>60)return;
 var on=/\\b(on|chalu|start|shuru|enable|activate)\\b/.test(s),off=/\\b(off|band|stop|disable)\\b/.test(s),st=/status|check|chal raha/.test(s);
 ev.preventDefault();ev.stopImmediatePropagation();x.value='';
 if(st||(!on&&!off)){tt('Gesture: '+(AXAND.gestureOn()?'ON':'OFF')+(AXAND.gestureErr&&AXAND.gestureErr()?' ('+AXAND.gestureErr()+')':''));}
 else if(on&&!AXAND.gestureOn()){tt('Gesture ON kar raha hu...');tg();}
 else if(off&&AXAND.gestureOn()){tt('Gesture OFF');tg();}
 else tt('Gesture pehle se '+(AXAND.gestureOn()?'ON':'OFF')+' hai');};
var sb=document.getElementById('bsend');if(sb)sb.addEventListener('click',hdl,true);
var xx=document.getElementById('tx');if(xx)xx.addEventListener('keydown',function(e){if(e.key==='Enter'&&!e.shiftKey)hdl(e);},true);
var add=function(){var c=document.querySelector('.chips');if(c&&!document.getElementById('gsb')){c.appendChild(b);return true;}return !!document.getElementById('gsb');};
if(!add()){var t=setInterval(function(){if(add())clearInterval(t);},1500);setTimeout(function(){clearInterval(t);},30000);}
var o=window.AXCMD;window.AXCMD=function(t){try{var s=String(t).toLowerCase();if(/\\bgesture\\b|haath se control|hand control/.test(s)){var on=/\\b(on|chalu|start|shuru|enable)\\b/.test(s),off=/\\b(off|band|stop|disable)\\b/.test(s);if((on&&!off&&!AXAND.gestureOn())||(off&&!on&&AXAND.gestureOn())){window.__axin='';AXAND.gestureToggle();setTimeout(u,2500);return;}}}catch(e){}if(o)return o(t);};
})();</script>"""
try:
    if "gestureToggle" not in UI_HTML:
        _h, _s, _t = UI_HTML.rpartition("</body>")          # LAST </body> only: the shell JS has "</body>" inside a string
        if _s: UI_HTML = _h + GEST_JS + _s + _t
    print("✅ ax8u gesture chip OK")
except Exception as e: print("[ax8u]", e)
