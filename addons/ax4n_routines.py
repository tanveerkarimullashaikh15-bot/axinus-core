# Routines (scheduled multi-step phone actions) + saved profile for repeat forms. Safe steps only; send/pay/call still need Sir's Haan.
_RTF = ROOT_DIR + "/routines.json"; _PRF = ROOT_DIR + "/profile.json"
def _jl(p, d):
    try: return json.load(open(p))
    except Exception: return d
def _js(p, v):
    os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(v, open(p, "w"), ensure_ascii=False)
def _rt_step(st):
    k, _, v = str(st).partition(":"); k = k.strip().lower(); v = v.strip()
    M = {"open": lambda: _submit("open " + v, {"k": "open_app", "q": _app(v)}),
         "url": lambda: _submit("open link", {"k": "open_url", "q": v}),
         "search": lambda: _submit("search " + v, {"k": "web_search", "q": v}),
         "youtube": lambda: _submit("youtube " + v, {"k": "youtube_search", "q": v}),
         "volume": lambda: _submit("volume", {"k": "volume", "q": v.lower()}),
         "torch": lambda: _submit("torch", {"k": "torch", "q": v.lower()}),
         "toggle": lambda: _submit("toggle", {"k": "toggle", "q": v}),
         "brightness": lambda: _submit("brightness", {"k": "brightness", "q": v}),
         "system": lambda: _submit("system", {"k": "sys", "q": v.lower().replace(" ", "_")})}
    if k not in M: return "Not completed: step '%s' allowed nahi (allowed: %s)" % (k, ", ".join(M))
    return M[k]()
def _rt_run(r):
    out = []
    if time.time() - PHONE["seen"] > 25: out.append("phone agent offline tha, routine nahi chala")
    else:
        for st in r["steps"]:
            res = _rt_step(st); out.append(str(st) + " -> " + str(res)[:80]); time.sleep(4)
    inbox_add("AXINUS", "Routine '%s': %s" % (r["name"], "; ".join(out)), "routine", "Routine")
    return "\n".join(out)
def add_routine(name: str, time_hhmm: str, steps: list, days: str = "daily"):
    """Create a routine that runs automatically. time_hhmm like 07:00 (24h IST). days: daily | weekdays | weekend | mon,tue... steps: list of strings 'open:Maps', 'url:https://www.google.com/maps/dir/?api=1&destination=Office', 'search:text', 'youtube:text', 'volume:40', 'torch:on', 'toggle:Wi-Fi', 'brightness:50', 'system:quick_settings'. No sending/paying steps."""
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", str(time_hhmm).strip())
    if not m or int(m[1]) > 23 or int(m[2]) > 59: return "Error: time HH:MM (24h) me do."
    if not isinstance(steps, list) or not steps: return "Error: steps list do."
    R = _jl(_RTF, []); R = [x for x in R if x["name"].lower() != str(name).lower()]
    R.append({"name": str(name)[:40], "t": "%02d:%02d" % (int(m[1]), int(m[2])), "days": str(days).lower(), "steps": [str(x)[:300] for x in steps][:12], "last": ""})
    _js(_RTF, R); return "Saved: routine '%s' %s (%s), %d steps. Phone agent online aur Colab chalu hona chahiye."  % (name, R[-1]["t"], days, len(R[-1]["steps"]))
def list_routines():
    """List saved routines."""
    R = _jl(_RTF, []); return "\n".join("- %s @ %s (%s): %s" % (r["name"], r["t"], r["days"], " | ".join(r["steps"])) for r in R) or "Koi routine nahi hai."
def delete_routine(name: str):
    """Delete a routine by name."""
    R = _jl(_RTF, []); n = [r for r in R if str(name).lower() in r["name"].lower()]
    _js(_RTF, [r for r in R if r not in n]); return "Deleted %d routine." % len(n)
def run_routine(name: str):
    """Run a saved routine right now (test)."""
    R = [r for r in _jl(_RTF, []) if str(name).lower() in r["name"].lower()]
    return _rt_run(R[0]) if R else "Error: routine nahi mila."
def _rt_loop():
    while True:
        try:
            n = now_ist(); hm = n.strftime("%H:%M"); day = n.strftime("%a").lower()[:3]; R = _jl(_RTF, []); ch = False
            for r in R:
                d = r["days"]; ok = d == "daily" or (d == "weekdays" and day not in ("sat", "sun")) or (d == "weekend" and day in ("sat", "sun")) or day in d
                if ok and r["t"] <= hm and r.get("last") != n.strftime("%Y-%m-%d") and (n.hour * 60 + n.minute) - (int(r["t"][:2]) * 60 + int(r["t"][3:])) < 20:
                    r["last"] = n.strftime("%Y-%m-%d"); _js(_RTF, R); ch = True
                    try: _rt_run(r)
                    except Exception as e: print("[routine]", e)
        except Exception as e: print("[routine loop]", e)
        time.sleep(30)
def profile_set(field: str, value: str):
    """Save a repeat-form detail (name, email, phone, address, city, pincode, company...). Never OTP/password/card/CVV/PIN/Aadhaar/PAN."""
    if re.search(r"(?i)otp|pass|pin\b|cvv|card|aadhaar|aadhar|\bpan\b|upi|bank|account", str(field)): return "Error: ye sensitive detail main save nahi karunga."
    P = _jl(_PRF, {}); P[str(field).lower()[:30]] = str(value)[:200]; _js(_PRF, P); return "Saved profile: " + str(field)
def profile_get(field: str = ""):
    """Get saved profile detail(s) to fill a form (then use phone_do type). Empty field = list all keys."""
    P = _jl(_PRF, {}); f = str(field).lower().strip()
    if not f: return ", ".join(P) or "Profile khali hai."
    return next((v for k, v in P.items() if f in k), "Not found: pehle profile_set se save karo.")
def phone_brightness(level: str):
    """Screen brightness percent 1-100 (needs 'Modify system settings' allowed once)."""
    return _submit("brightness", {"k": "brightness", "q": str(level)})
if not globals().get("_RT_STARTED"):
    _RT_STARTED = True; threading.Thread(target=_rt_loop, daemon=True).start()
for _fn_ in (add_routine, list_routines, delete_routine, run_routine, profile_set, profile_get, phone_brightness):
    try: reg_tool(_fn_, (_fn_.__doc__ or "").strip().split("\n")[0][:300], "phone")
    except Exception as e: print("[routine] reg", e)
try:
    _GRP.append((r"routine|roz subah|every (day|morning)|har din|daily|schedule.*phone|subah \d", ["add_routine", "list_routines", "delete_routine", "run_routine"]))
    _GRP.append((r"form|profile|apna (naam|email|address)|fill|bhar", ["profile_get", "profile_set", "phone_do"]))
    _GRP.append((r"brightness|roshni|chamak", ["phone_brightness"]))
except NameError: pass
print("✅ ax4n routines OK")
