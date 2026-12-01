# App blueprints + foreground-app awareness: AXINUS learns how each app is laid out, decides in-app search vs web research, and plans steps like a human.
_ABF = ROOT_DIR + "/app_blueprints.json"
APPBP = {
 "com.google.android.youtube": ("YouTube", "Bottom bar (left to right): Home (recommended feed), Shorts, + (create: upload video / go live / post), Subscriptions (feed of subscribed channels; top row shows channels), You (profile, history, downloads, playlists). Top right: search icon (magnifier), cast, notifications. SEARCH: tap magnifier, type in the search box, submit; results list videos, tap a video card to play. PLAYER: tapping a video opens the player; TAP ONCE ON THE VIDEO to reveal controls, then click the Pause/Play button (content description 'Pause video'/'Play video'); skip with next/previous icons; fullscreen icon bottom right; Like/Dislike/Share/Save buttons under the title; the comments row is under them. In Shorts: tap the video to pause/play, swipe up (scroll down) for next. Trending: Explore is not a tab; use search 'trending' or Home feed."),
 "com.whatsapp": ("WhatsApp", "Tabs: Chats, Updates, Communities, Calls. Search = magnifier top right. Open a chat by tapping its row; message box at bottom, Send arrow right of it; attach (paperclip/+) left. NEVER press Send without Sir's approval."),
 "com.instagram.android": ("Instagram", "Bottom bar: Home, Search/Explore, Create (+), Reels, Profile. Search: tap Search tab then the search box on top. Reels: tap to pause/play, swipe up for next. Like = heart under the post, comments bubble next to it."),
 "com.spotify.music": ("Spotify", "Bottom bar: Home, Search, Your Library. Search tab -> search box -> type -> tap result. Mini player at bottom: play/pause button; tap it to open full player."),
 "com.android.chrome": ("Chrome", "Address bar on top (type URL or search there), tabs button top right (number), menu (three dots) top right. Tap a result to open."),
 "com.google.android.apps.maps": ("Google Maps", "Search box on top ('Search here'). After choosing a place: Directions button, then Start. Mode tabs: driving, transit, walking."),
 "com.android.vending": ("Play Store", "Bottom tabs: Games, Apps, Search, Books. Search tab -> box -> type -> result -> Install button (installing needs Sir's approval)."),
 "com.google.android.gm": ("Gmail", "Hamburger menu top left (labels), search top, Compose button bottom right. Never send without approval."),
 "org.telegram.messenger": ("Telegram", "Hamburger/menu top left, search magnifier top right, chats list; message box at bottom."),
 "com.amazon.mShop.android.shopping": ("Amazon", "Search box on top, cart icon, menu tab. Buying/Place order needs Sir's explicit approval."),
 "com.flipkart.android": ("Flipkart", "Search box on top, cart top right. Buying needs Sir's explicit approval."),
 "com.android.settings": ("Settings", "Search box on top; list of sections (Wi-Fi, Bluetooth, Battery, Apps...). Tap a row to open; use back to return."),
 "com.google.android.dialer": ("Phone", "Tabs: Favourites, Recents, Contacts, Keypad. Never press the green call button without approval."),
 "com.google.android.apps.photos": ("Photos", "Bottom tabs: Photos, Collections/Search. Tap a photo to open; share and delete icons at bottom (delete needs approval)."),
}
def _ab_user(): 
    try: return json.load(open(_ABF))
    except Exception: return {}
def app_bp_for(pkg):
    pkg = str(pkg); u = _ab_user(); out = []
    for k, (nm, tx) in APPBP.items():
        if pkg == k or pkg.startswith(k): out.append(nm + " blueprint: " + tx)
    for k, tx in u.items():
        if k.lower() in pkg.lower() or pkg.lower() in k.lower() or any(k.lower() == v[0].lower() for kk, v in APPBP.items() if pkg.startswith(kk)): out.append("Sir's notes about " + k + ": " + tx)
    return "\n".join(out)[:2500]
def app_name_for(pkg):
    for k, (nm, tx) in APPBP.items():
        if str(pkg).startswith(k): return nm
    return str(pkg).split(".")[-1]
_ph_llm_orig = _ph_llm
def _ph_llm(user):
    m = re.search(r'"pkg"\s*:\s*"([^"]+)"', user); bp = app_bp_for(m.group(1)) if m else ""
    return _ph_llm_orig(("APP KNOWLEDGE (use it to pick the right control; never guess):\n" + bp + "\n\n" if bp else "") + user)
if "APP KNOWLEDGE" not in PH_SYS:
    PH_SYS += "\nIf APP KNOWLEDGE is given, follow it. Typical player flow: if the video controls are not visible, tap the video area once (tap x,y of the video or click it), then click Pause/Play. After each action check SCREEN changed before repeating."
FG = {"t": 0, "pkg": ""}
def _fg_pkg():
    if time.time() - FG["t"] < 8: return FG["pkg"]
    if time.time() - PHONE.get("seen", 0) > 25: return ""
    try:
        r = _submit("read screen", {"k": "read_screen"}); d = PHONE.get("lastdata", "")
        m = re.search(r'"pkg"\s*:\s*"([^"]+)"', d or ""); FG["pkg"] = m.group(1) if m else ""; FG["t"] = time.time()
    except Exception: pass
    return FG["pkg"]
_ACTRX = re.compile(r"(?i)\b(search|dhundo|dhoondo|find|play|chalao|laga|pause|resume|roko|rok|next|skip|like|subscribe|scroll|open|kholo|click|tap|dabao|band karo|download|comment|share|full ?screen|volume)\b")
_WEBRX = re.compile(r"(?i)(google|web|internet|tavily|research|latest|news|jaankari|information|batao|kya hai|kaun|who|what|why|kyun|kab|price|review)")
def _ab_hook(task):
    t = str(task)
    if len(t) > 140 or not _ACTRX.search(t): return ""
    pkg = _fg_pkg()
    if not pkg or pkg.startswith("com.axinus"): return "\nPHONE CONTEXT: foreground app unknown/AXINUS itself. If the user asks to 'search X' without saying where: for factual questions answer with web research (tavily); for videos/music/products ask once 'YouTube me dhundhu ya web par?'. Never open Google search unless the user said google/web."
    return ("\nPHONE CONTEXT: the app currently on Sir's screen is " + app_name_for(pkg) + " (" + pkg + "). " +
            "SEARCH RULE: if Sir says search/dhundo/play/pause/next etc. WITHOUT words like google/web/internet/tavily/research/latest/news, he means INSIDE this app: call phone_control with a goal that names the app and the exact steps (e.g. 'In YouTube app: tap search, type X, submit' or 'pause the playing video'). If he asks a factual/news question or says google/web/tavily/research, answer with web research instead. NEVER use web_search/google for an in-app request." +
            ("\nAPP KNOWLEDGE: " + app_bp_for(pkg) if app_bp_for(pkg) else ""))
try: SYS_HOOKS.append(_ab_hook)
except NameError: pass
def app_blueprint_add(app: str, notes: str):
    """Teach AXINUS how an app is laid out / how to do things in it (Sir's own description). app = app name or package, notes = plain text."""
    u = _ab_user(); u[str(app)[:40]] = (u.get(str(app)[:40], "") + " " + str(notes))[-2000:]
    os.makedirs(os.path.dirname(_ABF), exist_ok=True); json.dump(u, open(_ABF, "w"), ensure_ascii=False); return "Saved: %s ka blueprint yaad kar liya." % app
def app_blueprint_show(app: str = ""):
    """Show what AXINUS knows about an app (built-in + Sir's notes). Empty = list apps."""
    if not app: return "Built-in: " + ", ".join(v[0] for v in APPBP.values()) + ". Sir's notes: " + (", ".join(_ab_user()) or "none")
    a = str(app).lower(); out = [v[0] + ": " + v[1] for k, v in APPBP.items() if a in v[0].lower() or a in k]
    out += ["Sir's notes (%s): %s" % (k, v) for k, v in _ab_user().items() if a in k.lower()]
    return "\n".join(out) or "Is app ka blueprint nahi hai. app_blueprint_add se sikha do."
def current_app():
    """Which app is on the phone screen right now."""
    FG["t"] = 0; p = _fg_pkg(); return (app_name_for(p) + " (" + p + ")") if p else "Pata nahi (phone agent offline ya screen secure)."
for _fn_ in (app_blueprint_add, app_blueprint_show, current_app):
    try: reg_tool(_fn_, (_fn_.__doc__ or "").strip().split("\n")[0][:300], "phone")
    except Exception as e: print("[apps] reg", e)
try: _GRP.append((r"blueprint|sikha|yaad rakh.*app|app.*(kaise|layout)|kaun si app", ["app_blueprint_add", "app_blueprint_show", "current_app"]))
except NameError: pass
# in-app requests must reach phone_control even if the words look like web search
try: _GRP.append((r"search|dhundo|play|pause|next|skip|scroll|like|subscribe|chalao|laga", ["phone_control", "phone_do", "tavily_live_search"]))
except NameError: pass
print("✅ ax4o app blueprints OK")

# Deterministic in-app shortcuts (no LLM guessing): search / pause / next inside the app that is on screen.
_INAPP = ("youtube", "instagram", "spotify", "maps", "vending", "amazon", "flipkart", "chrome")
_ax_orig_brain_ap = brain_loop
def brain_loop(task):
    low = str(task).strip().lower()
    if len(low) < 90 and _ACTRX.search(low) and not _WEBRX.search(low):
        pkg = _fg_pkg()
        if pkg and any(x in pkg for x in _INAPP):
            nm = app_name_for(pkg)
            m = re.fullmatch(r"(?:please )?(?:search karo|search kar|search|dhundo|dhoondo|find)\s+(.+?)(?: karo| kar do)?|(.+?)\s+(?:search karo|search kar do|search kar|dhundo|dhoondo)", low)
            q = (m.group(1) or m.group(2)).strip() if m else ""
            goal = ""
            if q: goal = "In the %s app (already open on screen): tap the search icon/box, type '%s', submit the search. Do not leave the app." % (nm, q); ok = "Sir, %s me '%s' search kar diya." % (nm, q)
            elif re.fullmatch(r"(?:video |song |reel |short )?(?:pause|roko|rok do|rok|band karo|resume|play karo|chalu karo|play|pause karo)(?: karo| kar do)?", low) and "youtube" in pkg + "spotify": goal = "In the %s app: if player controls are hidden tap the video/player area once, then click the Pause/Play button. Do not leave the app." % nm; ok = "Sir, ho gaya."
            elif re.fullmatch(r"(?:next|skip|agla)(?: video| song| reel| short)?(?: karo)?", low): goal = "In the %s app: go to the next item (Next button, or for Shorts/Reels scroll down)." % nm; ok = "Sir, agla chala diya."
            if goal:
                try:
                    r = phone_control(goal)
                    return ok if str(r).startswith("Done") else "Sir, nahi ho paya: " + str(r)[:160]
                except Exception as e: print("[inapp]", e)
    return _ax_orig_brain_ap(task)
