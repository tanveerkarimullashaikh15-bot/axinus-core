# Entry point for a 24/7 Linux server: loads ~/.axinus.env (KEY=VALUE per line) then runs the normal boot.
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
for p in (os.path.expanduser("~/.axinus.env"), "/etc/axinus.env"):
    if os.path.exists(p):
        for ln in open(p):
            ln = ln.strip()
            if ln and not ln.startswith("#") and "=" in ln:
                k, v = ln.split("=", 1); os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
os.environ.setdefault("AX_DATA", os.path.expanduser("~/axinus_data"))
os.environ.setdefault("AX_CF", os.path.expanduser("~/cloudflared"))
os.makedirs(os.environ["AX_DATA"], exist_ok=True)
AXC_ROOT = root
exec(compile(open(root + "/boot.py").read(), root + "/boot.py", "exec"), {"AXC_ROOT": root, "__name__": "__main__"})
