"""Gemini REST client. Koi bhi Gemini key + koi bhi model chalega (Auto fallback)."""
import json
import logging
import re
import time

import requests

log = logging.getLogger("scriptreel.gemini")
API = "https://generativelanguage.googleapis.com/v1beta"
FALLBACK = ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash",
            "gemini-2.0-flash-lite", "gemini-1.5-flash", "gemini-2.5-pro"]
_good = {}  # key -> model that worked last time


class GeminiError(Exception):
    pass


def _clean(m):
    return (m or "").replace("models/", "").strip()


def _list_models(key):
    """Is key par jo models available hain, flash pehle."""
    try:
        r = requests.get(f"{API}/models", params={"pageSize": 200}, timeout=20,
                         headers={"x-goog-api-key": key})
        if r.status_code != 200:
            return []
        names = [_clean(m["name"]) for m in r.json().get("models", [])
                 if "generateContent" in m.get("supportedGenerationMethods", [])
                 and "gemini" in m.get("name", "")
                 and not any(x in m["name"] for x in ("embedding", "tts", "image", "audio", "live"))]
        return sorted(names, key=lambda n: (0 if "flash" in n else 1, "lite" in n, "preview" in n, n))
    except Exception:
        return []


def _candidates(cfg, key):
    user = _clean(cfg.get("gemini_model"))
    order = []
    if user and user.lower() != "auto":
        order.append(user)
    if key in _good:
        order.append(_good[key])
    order += FALLBACK + _list_models(key)
    seen, out = set(), []
    for m in order:
        if m and m not in seen:
            seen.add(m)
            out.append(m)
    return out


def _call(model, key, body, timeout):
    """Returns (text, error, try_next_model)."""
    url = f"{API}/models/{model}:generateContent"
    last = None
    for attempt in range(2):
        try:
            r = requests.post(url, json=body, timeout=timeout,
                              headers={"x-goog-api-key": key, "Content-Type": "application/json"})
        except requests.RequestException as e:
            last = f"Gemini tak connection nahi hua (internet?): {e}"
            time.sleep(2 + attempt * 3)
            continue
        if r.status_code == 200:
            data = r.json()
            try:
                parts = data["candidates"][0]["content"]["parts"]
                text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
            except (KeyError, IndexError, TypeError):
                reason = (data.get("promptFeedback") or {}).get("blockReason") or \
                         ((data.get("candidates") or [{}])[0].get("finishReason"))
                return None, f"Gemini ne khaali jawab diya (reason: {reason})", False
            if not text.strip():
                return None, "Gemini ne khaali jawab diya", False
            return text, None, False
        try:
            msg = r.json().get("error", {}).get("message", r.text[:300])
        except ValueError:
            msg = r.text[:300]
        last = f"{model}: error {r.status_code}: {msg}"
        if r.status_code in (500, 502, 503, 504):
            time.sleep(2 + attempt * 3)
            continue
        bad_key = r.status_code in (400, 401, 403) and "api key" in msg.lower()
        if bad_key:
            return None, f"Gemini key ghalat hai: {msg}", False
        # 404 model nahi mila, 429 quota khatam, 403 permission -> agla model try karo
        return None, last, r.status_code in (400, 403, 404, 429)
    return None, last, True


def generate(cfg: dict, prompt: str, json_mode=False, temperature=0.8, timeout=180) -> str:
    key = (cfg.get("gemini_key") or "").strip()
    if not key:
        raise GeminiError("Gemini key nahi hai. Settings mein Gemini key daalein.")
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": temperature}}
    if json_mode:
        body["generationConfig"]["responseMimeType"] = "application/json"
    errors = []
    for model in _candidates(cfg, key)[:8]:
        text, err, next_model = _call(model, key, body, timeout)
        if text is not None:
            _good[key] = model
            cfg["_used_model"] = model
            return text
        errors.append(err)
        log.warning("gemini %s fail: %s", model, err)
        if not next_model:
            break
    raise GeminiError("Gemini kaam nahi kar raha. " + " | ".join(errors[-3:]))


def parse_json(text: str):
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*", "", t)
    t = re.sub(r"\s*```$", "", t)
    try:
        return json.loads(t)
    except ValueError:
        m = re.search(r"(\{.*\}|\[.*\])", t, re.S)
        if m:
            return json.loads(m.group(1))
        raise GeminiError("Gemini ka jawab JSON nahi tha")


def test_key(cfg: dict) -> str:
    txt = generate(cfg, "Reply with exactly: OK", temperature=0, timeout=40)
    return f"{txt.strip()[:20]} (model: {cfg.get('_used_model')})"
