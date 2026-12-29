# AXINUS ADDON 8m - Accessibility rule: TRY first; if it fails -> LOOK at the screen yourself (screenshot, Flash-Lite) -> TRY again once with that hint.
# Also: if the screen did not change after an action, tell the planner not to repeat it.
import hashlib as _hl_m
_PF = globals().get("_PF") or {"sig": {}, "busy": False}
_ps_orig = globals().get("_ps_orig") or phone_step
def phone_step(goal, screen, hist):
    try:
        g = str(goal)[:120]; sg = _hl_m.md5(str(screen)[:9500].encode()).hexdigest()
        if _PF["sig"].get(g) == sg and str(hist).strip():
            hist = str(hist) + "\n[STUCK: screen did not change after the last action. Do NOT repeat it. Try a different item, tap with x,y, scroll, or back.]"
        _PF["sig"][g] = sg
        if len(_PF["sig"]) > 30: _PF["sig"].clear()
    except Exception: pass
    return _ps_orig(goal, screen, hist)
ADDON_API["phone_step"] = phone_step
try: API["phone_step"] = phone_step
except Exception: pass
_sub_orig = globals().get("_sub_orig") or _submit
def _submit(goal, recipe=None):
    r = _sub_orig(goal, recipe)
    if recipe or _PF["busy"] or not (str(r).startswith("Not completed") or str(r).startswith("Error")): return r
    if re.search(r"online nahi|rok diya|busy|sensitive", str(r), re.I): return r      # real blockers: no retry
    _PF["busy"] = True
    try:
        emit("phone", "run", "Fail hua, ab screen khud dekh raha hoon")
        seen = screen_look("Is goal ke liye abhi screen par kya hai aur kaunsa button/step aage dabana chahiye? Goal: " + str(goal)[:200])
        if str(seen).startswith("Error"): return r
        r2 = _sub_orig(str(goal) + "\n[SCREEN HINT from screenshot: " + str(seen)[:500] + "]", None)
        return r2 if str(r2).startswith("Done") else r + " | screen dekhkar dobara try kiya, phir bhi nahi hua: " + str(seen)[:150]
    except Exception as e: print("[phonefb]", str(e)[:100]); return r
    finally: _PF["busy"] = False
print("✅ ax8m phone fallback OK (try -> look screen -> retry once)")
