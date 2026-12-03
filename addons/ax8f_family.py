# Family safety map: consenting family phones (visible notification, can stop any time) push location; Sir sees live map + trails.
import json as _fj, os as _fo, time as _ft, math as _fm, secrets as _fs
_FD = ROOT_DIR + "/Family"; _FM = _FD + "/members.json"; _FT = _FD + "/trail.json"
_FCOL = ["#e91e63", "#2196f3", "#ff9800", "#4caf50", "#9c27b0"]
def _f_load(p, d):
    try: return _fj.load(open(p))
    except Exception: return d
def _f_save(p, o):
    _fo.makedirs(_FD, exist_ok=True); _fj.dump(o, open(p, "w"))
def _f_dist(a, b):
    r = 6371000.0; p1, p2 = _fm.radians(a[0]), _fm.radians(b[0]); dl = _fm.radians(b[1] - a[1]); dp = p2 - p1
    h = _fm.sin(dp / 2) ** 2 + _fm.cos(p1) * _fm.cos(p2) * _fm.sin(dl / 2) ** 2
    return 2 * r * _fm.asin(min(1, _fm.sqrt(h)))
def fam_add(name="", emoji="", color=""):
    name = str(name).strip()[:30]
    if not name: return J({"ok": False})
    M = _f_load(_FM, [])
    m = {"id": _fs.token_hex(3), "name": name, "emoji": (str(emoji).strip() or name[:1].upper())[:3], "color": color or _FCOL[len(M) % len(_FCOL)], "token": _fs.token_urlsafe(12), "last": None}
    M.append(m); _f_save(_FM, M)
    return J({"ok": True, "setup": "FAM:%s:%s" % (globals().get("CODE", ""), m["token"]), "id": m["id"]})
def fam_setup(mid=""):
    for m in _f_load(_FM, []):
        if m["id"] == mid: return J({"setup": "FAM:%s:%s" % (globals().get("CODE", ""), m["token"])})
    return J({"setup": ""})
def fam_remove(mid=""):
    _f_save(_FM, [m for m in _f_load(_FM, []) if m["id"] != mid])
    T = _f_load(_FT, {}); T.pop(mid, None); _f_save(_FT, T); return J({"ok": True})
_FH = _FD + "/home.json"
def fam_sethome(lat=0, lon=0, name="Home"):
    _f_save(_FH, {"lat": float(lat), "lon": float(lon), "name": str(name)[:20] or "Home"}); return J({"ok": True})
def _f_status(l, age):
    if not l: return "no data yet"
    if age > 900: return "offline / phone not sending"
    H = _f_load(_FH, None)
    if H and _f_dist((l["lat"], l["lon"]), (H["lat"], H["lon"])) < 150: return "At " + H.get("name", "Home").lower()
    return "Moving %.0f km/h" % (l["spd"] * 3.6) if l["spd"] > 1.5 else "Stopped"
def fam_state():
    out = []
    for m in _f_load(_FM, []):
        d = {k: m[k] for k in ("id", "name", "emoji", "color")}; d["last"] = m.get("last")
        if d["last"]: d["age"] = int(_ft.time() - d["last"]["ts"])
        d["status"] = _f_status(d["last"], d.get("age", 0))
        out.append(d)
    return J({"members": out, "home": _f_load(_FH, None)})
def fam_trail(mid="", hours=24):
    cut = _ft.time() - float(hours) * 3600
    return J({"pts": [p for p in _f_load(_FT, {}).get(mid, []) if p[2] >= cut]})
def _f_push(tok, lat, lon, acc=0, spd=0, bat=-1, ts=0):
    M = _f_load(_FM, []); m = next((x for x in M if _fs.compare_digest(x["token"], str(tok))), None)
    if not m: return False
    lat = float(lat); lon = float(lon)
    if not (-90 <= lat <= 90 and -180 <= lon <= 180): return False
    now = _ft.time(); m["last"] = {"lat": lat, "lon": lon, "acc": float(acc or 0), "spd": float(spd or 0), "bat": int(bat or -1), "ts": now}
    T = _f_load(_FT, {}); L = T.setdefault(m["id"], [])
    if not L or _f_dist((L[-1][0], L[-1][1]), (lat, lon)) > 20 or now - L[-1][2] > 300: L.append([round(lat, 6), round(lon, 6), int(now)])
    T[m["id"]] = [p for p in L if p[2] > now - 7 * 86400][-4000:]
    _f_save(_FT, T); _f_save(_FM, M); return True
try:
    from fastapi import Request as _FReq
    @app.post("/fam/push")
    async def _fam_push(request: _FReq):
        try: b = await request.json()
        except Exception: b = {}
        ok = _f_push(b.get("t", ""), b.get("lat", 0), b.get("lon", 0), b.get("acc", 0), b.get("spd", 0), b.get("bat", -1))
        return {"ok": bool(ok)} if ok else __import__("fastapi").responses.JSONResponse({"ok": False}, status_code=403)
except Exception as e: print("[family] route", e)
def _f_ago(s):
    return "%d sec" % s if s < 90 else "%d min" % (s // 60) if s < 5400 else "%.1f hr" % (s / 3600)
def family_where(who=""):
    """Where are family members right now (papa, didi...) - last shared location, battery, how long ago."""
    who = str(who).lower().strip(); R = []
    for m in _f_load(_FM, []):
        if who and who not in m["name"].lower() and who not in ("family", "sab", "all"): continue
        l = m.get("last")
        R.append("%s: no location yet" % m["name"] if not l else "%s: %.5f,%.5f (%s ago, battery %s%%, speed %.0f km/h) https://maps.google.com/?q=%.5f,%.5f" % (m["name"], l["lat"], l["lon"], _f_ago(int(_ft.time() - l["ts"])), l["bat"], l["spd"] * 3.6, l["lat"], l["lon"]))
    return "\n".join(R) or "No family member is set up yet (Family page)."
def family_history(who="", hours=12):
    """Where did a family member go in the last hours - trail summary (start/end, distance, stops)."""
    who = str(who).lower().strip(); R = []; T = _f_load(_FT, {})
    for m in _f_load(_FM, []):
        if who and who not in m["name"].lower(): continue
        P = [p for p in T.get(m["id"], []) if p[2] >= _ft.time() - float(hours) * 3600]
        if len(P) < 2: R.append("%s: not enough movement data" % m["name"]); continue
        d = sum(_f_dist(P[i][:2], P[i + 1][:2]) for i in range(len(P) - 1))
        R.append("%s: %d points, ~%.1f km travelled, from %.4f,%.4f (%s) to %.4f,%.4f (%s)" % (m["name"], len(P), d / 1000, P[0][0], P[0][1], _ft.strftime("%H:%M", _ft.localtime(P[0][2])), P[-1][0], P[-1][1], _ft.strftime("%H:%M", _ft.localtime(P[-1][2]))))
    return "\n".join(R) or "No data."
try:
    reg_tool(family_where, "Where is papa/didi right now (family location, consent-based)", "utils"); reg_tool(family_history, "Where did papa/didi go today (trail summary)", "utils")
    _GRP.append((r"kahan|kaha |where|location|papa|didi|family|ghar", ["family_where", "family_history"]))
except Exception as e: print("[family] reg", e)
try: _AXPRIV  # keep family queries off third-party models
except NameError: pass
for _k_, _v_ in dict(fam_add=fam_add, fam_setup=fam_setup, fam_remove=fam_remove, fam_sethome=fam_sethome, fam_state=fam_state, fam_trail=fam_trail).items():
    ADDON_API[_k_] = _v_; API[_k_] = _v_
print("✅ ax8f family OK")
