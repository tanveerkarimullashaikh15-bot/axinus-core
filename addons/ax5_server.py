# AXINUS ADDON 5 - server: UI, API merge, signed file route, tunnel
import os, re, time, threading, random, subprocess, hmac, base64, mimetypes
os.system("pip install -q fastapi uvicorn")
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse, Response
from starlette.concurrency import run_in_threadpool

def voice_preview(voice="Kore"):
    if voice not in ("Puck", "Charon", "Kore", "Fenrir", "Aoede", "Leda", "Orus", "Zephyr"): voice = "Kore"
    last = "no response"
    for mdl in ("gemini-2.5-flash-preview-tts", "gemini-2.5-flash-tts"):
        try:
            body = {"contents": [{"parts": [{"text": "Namaste Sir, main Axinus hoon. Aapki kya madad karun?"}]}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
            r = requests.post("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % mdl, headers={"x-goog-api-key": API_KEY}, json=body, timeout=40)
            if r.status_code != 200: last = "HTTP %s" % r.status_code; continue
            part = r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
            return JSON({"pcm": part["data"], "rate": 24000})
        except Exception as e: last = str(e)[:80]
    return JSON({"error": "Preview abhi available nahi (" + last + "). Voice phir bhi CONNECT par apply hogi."})
ADDON_API["voice_preview"] = voice_preview

if "PIN" not in globals() or not PIN: PIN = sec("AXINUS_PIN") or str(random.randint(100000, 999999))
PIN = str(PIN)
WARN = []
old_js, WARN = build_old_js(PAGE)
if WARN: print("⚠️ old-script patches skipped:", WARN)
UI_HTML = '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>AXINUS</title></head><body>' + UI_BODY.replace("__OLD__", old_js) + '</body></html>'

API = {"get_token": get_token, "start_job": start_job, "poll_job": poll_job, "answer_approval": answer_approval, "save_chunk": save_chunk}
API.update(ADDON_API)
def _handle(name, pin, args):
    if not hmac.compare_digest(str(pin), PIN): return 401, {"error": "bad pin"}
    if name not in API: return 404, {"error": "unknown"}
    try:
        r = API[name](*args)
        return 200, (r.data if hasattr(r, "data") else r)
    except Exception as e:
        return 200, {"error": "%s: %s" % (type(e).__name__, str(e)[:150])}
app = FastAPI()
@app.get("/", response_class=HTMLResponse)
def home(): return UI_HTML
@app.post("/api/{name}")
async def api(name: str, request: Request):
    try: b = await request.json()
    except Exception: b = {}
    s, o = await run_in_threadpool(_handle, name, request.headers.get("x-pin", ""), b.get("args", []))
    return JSONResponse(o, status_code=s)
@app.get("/f")
def fileroute(p: str = "", s: str = ""):
    try:
        if not p or not hmac.compare_digest(s, sign(p)): return Response("forbidden", status_code=403)
        fp = os.path.realpath(os.path.join(ROOT_DIR, p)); root = os.path.realpath(ROOT_DIR)
        if not fp.startswith(root + os.sep) or not os.path.isfile(fp): return Response("not found", status_code=404)
        return FileResponse(fp, media_type=mimetypes.guess_type(fp)[0] or "application/octet-stream")
    except Exception: return Response("error", status_code=500)

if "SERVER" in globals(): SERVER.should_exit = True; time.sleep(1.5)
os.system("pkill cloudflared")
SERVER = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=8000, log_level="warning"))
threading.Thread(target=SERVER.run, daemon=True).start()
CFB = os.environ.get("AX_CF", "/content/cloudflared")
for _try in range(3):
    if not (os.path.exists(CFB) and os.path.getsize(CFB) > 5_000_000):
        os.system("rm -f %s; wget -q https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -O %s" % (CFB, CFB))
    os.system("chmod +x " + CFB)
    if os.path.exists(CFB) and os.path.getsize(CFB) > 5_000_000 and os.access(CFB, os.X_OK): break
    time.sleep(2)
DOH_ERR = []
def _doh_ok(host):
    """ask public DNS-over-HTTPS (Cloudflare, then Google) if the new hostname exists; the local resolver is not used"""
    import urllib.request, json as _j
    for u in ("https://cloudflare-dns.com/dns-query?name=%s&type=A" % host, "https://dns.google/resolve?name=%s&type=A" % host):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={"accept": "application/dns-json"}), timeout=8)
            d = _j.loads(r.read().decode())
            if d.get("Answer"): return True
            DOH_ERR[:] = ["no answer (status %s) from %s" % (d.get("Status"), u.split("/")[2])]
        except Exception as e: DOH_ERR[:] = ["%s: %s" % (u.split("/")[2], str(e)[:80])]
    return False
def _wait_up(u, tries=30):
    """wait until the fresh quick-tunnel hostname exists in public DNS (checked over DoH, no local-resolver probing)"""
    host = u.split("//")[-1].split("/")[0]
    for _ in range(tries):
        if _doh_ok(host): return True
        time.sleep(3)
    return False
def _start_tunnel(proto="auto"):
    """start cloudflared; return (proc, log, url) only counting a URL as usable once the edge connection is REGISTERED"""
    pr = subprocess.Popen([CFB, "tunnel", "--url", "http://127.0.0.1:8000", "--no-autoupdate"] + ([] if proto == "auto" else ["--protocol", proto]), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    lg = []
    threading.Thread(target=lambda: [lg.append(l) for l in pr.stdout], daemon=True).start()
    u = None
    for _ in range(60):
        txt = "".join(lg)
        f = [x for x in re.findall(r"https://[a-z0-9-]+\.trycloudflare\.com", txt) if not x.startswith("https://api.")]
        if f: u = f[-1]
        if u and "egistered tunnel connection" in txt: return pr, lg, u, True
        time.sleep(1)
    return pr, lg, u, False
NG_URL = None
_ngt = sec("NGROK_TOKEN") if "sec" in globals() else os.environ.get("NGROK_TOKEN")
if _ngt:
    try:
        os.system("pip -q install pyngrok >/dev/null 2>&1")
        from pyngrok import installer as _ngi, conf as _ngc
        _ngp = _ngc.get_default().ngrok_path
        if not os.path.exists(_ngp): _ngi.install_ngrok(_ngp)
        _dom = ((sec("NGROK_DOMAIN") if "sec" in globals() else os.environ.get("NGROK_DOMAIN")) or "").strip().replace("https://", "").replace("http://", "").strip("/")
        os.system("pkill -f 'ngrok http'"); time.sleep(1)
        subprocess.run([_ngp, "config", "add-authtoken", _ngt.strip()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
        _cmd = [_ngp, "http", "8000", "--log", "stdout"] + (["--url", "https://" + _dom] if _dom else [])
        _ngproc = subprocess.Popen(_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        _nglog = []
        threading.Thread(target=lambda: [_nglog.append(l) for l in _ngproc.stdout], daemon=True).start()
        import urllib.request as _ur, json as _jj
        for _ in range(30):
            time.sleep(1)
            try:
                _t = _jj.loads(_ur.urlopen("http://127.0.0.1:4040/api/tunnels", timeout=3).read().decode()).get("tunnels", [])
                _pu = [x["public_url"] for x in _t if str(x.get("public_url", "")).startswith("https")]
                if _pu: NG_URL = _pu[0].rstrip("/"); break
            except Exception: pass
            if _ngproc.poll() is not None: break
        if NG_URL: print("ngrok tunnel:", NG_URL)
        else: print("[ngrok] tunnel nahi bana:", "".join(_nglog)[-300:].replace(_ngt, "***"))
    except Exception as _e: print("[ngrok] fail, falling back to cloudflared:", str(_e)[:200].replace(_ngt, "***"))
os.system("pkill -f cloudflared"); time.sleep(1)
URL = None; CF_LOG = []; p = None
if NG_URL: URL = NG_URL
for _att, _proto in enumerate(() if NG_URL else ("auto",)):   # ONE tunnel per run: repeated quick-tunnel creation from the same Colab IP gets rate-limited by Cloudflare
    if p is not None:
        try: p.kill()
        except Exception: pass
    p, CF_LOG, URL, _reg = _start_tunnel(_proto)
    if URL and _reg and _wait_up(URL, 20): break
    print("DoH:", DOH_ERR); print("tunnel attempt %d (%s) not reachable (registered=%s) - retrying" % (_att + 1, _proto, _reg)); print("".join(CF_LOG)[-400:])
def _ssh_tunnel():
    """fallback when Cloudflare quick tunnels get no DNS name: localhost.run over ssh (no account, no key). Returns (proc, url) or (None, None)"""
    try:
        os.system("which ssh >/dev/null 2>&1 || (apt-get -qq install -y openssh-client >/dev/null 2>&1)")
        pr = subprocess.Popen(["ssh", "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null", "-o", "ServerAliveInterval=30", "-o", "ExitOnForwardFailure=yes", "-R", "80:127.0.0.1:8000", "nokey@localhost.run"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        lg = []
        threading.Thread(target=lambda: [lg.append(l) for l in pr.stdout], daemon=True).start()
        for _ in range(40):
            f = re.findall(r"https://[a-z0-9.-]+\.lhr\.life", "".join(lg))
            if f: return pr, f[-1]
            time.sleep(1)
        print("[ssh tunnel] no url:", "".join(lg)[-300:])
    except Exception as e: print("[ssh tunnel]", str(e)[:100])
    return None, None
if URL and not NG_URL and not _doh_ok(URL.split("//")[-1].split("/")[0]):
    print("Cloudflare naam DNS me nahi bana -> localhost.run fallback")
    _sp, _su = _ssh_tunnel()
    if _su and _wait_up(_su, 10): URL = _su; SSHP = _sp; print("fallback tunnel:", URL)
print("✅ SERVER URL:", URL)
try:
    import hashlib, urllib.request
    _cf = (MEM_DIR if "MEM_DIR" in globals() else os.environ.get("AX_DATA", "/content")) + "/axcode.txt"
    CODE = sec("AXINUS_CODE") if "sec" in globals() else None
    if not CODE:
        try: CODE = open(_cf).read().strip()
        except Exception: CODE = ""
    if not CODE:
        CODE = "axn" + hashlib.sha256(os.urandom(16)).hexdigest()[:16]
        try: open(_cf, "w").write(CODE)
        except Exception: pass
    if URL:
        print("tunnel DNS ready:", _wait_up(URL)); time.sleep(3)
        urllib.request.urlopen(urllib.request.Request("https://ntfy.sh/" + CODE, data=URL.encode(), headers={"Title": "axinus url"}), timeout=10).read()
    print("📲 APP CODE (ek baar app me daalo, phir URL auto):", CODE)
except Exception as _e: print("auto-url publish skipped:", str(_e)[:100])
print("🔑 PIN:", PIN, "(from your AXINUS_PIN secret)" if sec("AXINUS_PIN") else "(RANDOM this run - AXINUS_PIN secret not found; add it in Colab Secrets to keep it fixed)")

def _tun_watch():
    global URL, p, CF_LOG
    import urllib.request, urllib.error
    bad = 0
    while True:
        time.sleep(40)
        try:
            ok = p.poll() is None
            bad = 0 if ok else bad + 1
            if bad >= 2:
                bad = 0; os.system("pkill cloudflared")
                p, CF_LOG, _u2, _r2 = _start_tunnel("auto"); URL = _u2 or URL
                print("tunnel restarted:", URL)
                try:
                    if URL and "CODE" in globals() and CODE: _wait_up(URL); time.sleep(3); urllib.request.urlopen(urllib.request.Request("https://ntfy.sh/" + CODE, data=URL.encode(), headers={"Title": "axinus url"}), timeout=10).read()
                except Exception: pass
        except Exception: pass
threading.Thread(target=_tun_watch, daemon=True).start()
