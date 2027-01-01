# AXINUS ADDON 8s - faster voice connect: the Live token is created in advance (cache <=75 s old, single use) so tapping the mic does not wait for Google + the tunnel.
import threading
_TK = globals().get("_TK") or {"tok": None, "t": 0.0, "last": 0.0, "warm": False}
_gt_orig = globals().get("_gt_orig") or get_token
def _tk_refill():
    try:
        x = _gt_orig(); d = getattr(x, "data", None) or json.loads(x)
        if isinstance(d, dict) and d.get("token"): _TK["tok"], _TK["t"] = d["token"], time.time()
    except Exception as e: print("[voicefix] refill", str(e)[:80])
def _tk_warm():
    while True:
        time.sleep(25)
        try:
            if time.time() - _TK["last"] < 1200 and (not _TK["tok"] or time.time() - _TK["t"] > 65): _tk_refill()
        except Exception: pass
def get_token():
    now = time.time(); _TK["last"] = now
    if not _TK["warm"]: _TK["warm"] = True; threading.Thread(target=_tk_warm, daemon=True).start()
    tok = _TK["tok"]
    if tok and now - _TK["t"] < 75:
        _TK["tok"] = None; threading.Thread(target=_tk_refill, daemon=True).start(); print("[voicefix] cached token"); return J({"token": tok})
    r = _gt_orig(); threading.Thread(target=_tk_refill, daemon=True).start(); return r
ADDON_API["get_token"] = get_token
try: API["get_token"] = get_token
except Exception: pass
print("✅ ax8s voicefix OK (token pre-fetch)")
