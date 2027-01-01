# AXINUS ADDON 8u - "Gesture" chip (toggles the app's hand-gesture mode: front camera, on-device only) + voice words "gesture on/off".
GEST_JS = """<script>(function(){if(!window.AXAND||!AXAND.gestureToggle)return;
var b=document.createElement('button');b.className='chip';b.id='gsb';var u=function(){var on=AXAND.gestureOn(),er='';try{er=AXAND.gestureErr?String(AXAND.gestureErr()):'';}catch(e){}b.textContent='\\u270B Gesture: '+(on?'ON':'OFF'+(er?' ('+er.slice(0,45)+')':''));};u();
b.onclick=function(){AXAND.gestureToggle();setTimeout(u,2500);setTimeout(u,6000);};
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
