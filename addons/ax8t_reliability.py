# AXINUS ADDON 8t - reliability from the 2027-01-01 test:
# (1) the "Accessibility OFF" message was shown for ANY poll gap (app in background / slow tunnel): wait up to 10 s for the phone to come back, and say the truth otherwise,
# (2) "screen par ... kitne/kya" questions go straight to screen_look (no brain guessing), (3) subscriber/follower/"who is" questions always get a web search first,
# (4) brain must never claim accessibility is on/off.
_sub_t = globals().get("_sub_t") or _submit
def _submit(goal, recipe=None):
    if time.time() - PHONE["seen"] > 25:
        t0 = time.time()
        while time.time() - t0 < 10 and time.time() - PHONE["seen"] > 25: time.sleep(0.5)
    r = _sub_t(goal, recipe)
    if str(r).startswith("Error: phone agent online nahi"):
        return "Error: phone (AXINUS app) se abhi connection nahi mil raha: app background me hai ya net/tunnel slow hai. Accessibility ka status ye nahi batata. App kholke 5 second ruko aur dobara bolo."
    return r
try: _NEEDS_SEARCH = re.compile(_NEEDS_SEARCH.pattern + r"|\bsubscribers?\b|\bfollowers?\b|net worth|kitne log|who is|kaun hai|how many|kitni age|kitne saal")
except Exception as e: print("[ax8t] needs_search", e)
_SCRQ = re.compile(r"(?i)(\bscreen\b|\bdikh\w*|on screen).*(\bkya\b|\bkitn\w*|batao|bata\b|read|padh\w*|likha|naam|name|number|subscribers?|followers?|views?|likes?)|^\W*(what'?s|what is|what)\b.*\b(on|in)\b.*\bscreen\b|\bread (the |my )?screen\b")
_SCRNO = re.compile(r"(?i)\b(open|kholo|click|tap|scroll|play|chala\w*|search|type|like karo|subscribe karo|back|home|bhej\w*|send)\b")
_ask_t = globals().get("_ask_t") or ask
def ask(task):
    try:
        t = str(task)
        if len(t) < 220 and _SCRQ.search(t) and not _SCRNO.search(t):
            print("[fast8t] screen_look"); _preempt()
            res = screen_look(t)
            try: remember_turn(task, res)
            except Exception: pass
            return res
    except Exception as e: print("[ax8t] screen fast path", str(e)[:100])
    return _ask_t(task)
def _honest_rule(task):
    return "\nPHONE STATUS RULE: never say accessibility is off/on or that a permission is missing unless a tool result says so in those words. A tool error about the phone not answering means connection (app in background / slow net): say that. Questions about what is ON SCREEN -> call screen_look once and answer from its result. Questions about real-world facts (subscribers, followers, who is X) -> answer from web search results, never from memory."
try:
    if not any(getattr(h, "__name__", "") == "_honest_rule" for h in SYS_HOOKS): SYS_HOOKS.append(_honest_rule)
except Exception as e: print("[ax8t] hook", e)
print("✅ ax8t reliability OK (phone-away wait+honest error, screen questions -> screen_look, search for subscribers/who is)")
