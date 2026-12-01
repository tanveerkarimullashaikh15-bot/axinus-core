# Lets the same AXINUS code run outside Colab (Oracle VM, any Linux server). On Colab this file does nothing.
import sys, os, types
try:
    import google.colab  # noqa: F401  (real Colab)
except Exception:
    def _mod(n):
        m = types.ModuleType(n); sys.modules[n] = m; return m
    try:
        import google
    except Exception:
        google = _mod("google"); google.__path__ = []
    _c = _mod("google.colab"); _c.__path__ = []
    _u = _mod("google.colab.userdata")
    class SecretNotFoundError(Exception): pass
    def _get(name):
        v = os.environ.get(name)
        if not v: raise SecretNotFoundError(name)
        return v
    _u.get = _get; _u.SecretNotFoundError = SecretNotFoundError
    _d = _mod("google.colab.drive"); _d.mount = lambda *a, **k: None
    _o = _mod("google.colab.output"); _o.register_callback = lambda *a, **k: None; _o.eval_js = lambda *a, **k: None
    _c.userdata, _c.drive, _c.output = _u, _d, _o; google.colab = _c
    print("[shim] running outside Colab: secrets from environment, data in", os.environ.get("AX_DATA", "/content/drive/MyDrive"))
