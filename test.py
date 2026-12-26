#!/usr/bin/env python3
"""Test de bout en bout (naivigator démarré) : MCP -> navigateur -> vidéo -> note.

La parole vient de l'exemple jfk.wav de whisper.cpp : JFK_WAV=/chemin/jfk.wav
"""
import json, os, re, subprocess, sys
from pathlib import Path

APP = Path(__file__).resolve().parent
JFK = os.environ.get("JFK_WAV", str(Path.home() / "bench-whisper/whisper.cpp/samples/jfk.wav"))
# rythme : des clics à 120 par minute doivent donner 120
nv = __import__("runpy").run_path(str(APP / "naivigator"), run_name="nv")
clics = (b"\x00\x40" * 800 + b"\x00\x00" * 7200) * 12
assert nv["measure"](clics)[1] == 120, nv["measure"](clics)
test = APP / "test"
test.mkdir(exist_ok=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                "testsrc2=size=640x360:rate=15", "-stream_loop", "4", "-i", JFK, "-t", "45",
                "-c:v", "libvpx", "-b:v", "500k", "-c:a", "libopus", "-shortest",
                str(test / "test.webm")], check=True)
web = subprocess.Popen([sys.executable, "-m", "http.server", "8899", "--bind", "127.0.0.1",
                        "-d", str(test)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
cfg = json.loads((APP / "mcp.json").read_text())["mcpServers"]["naivigator"]
mcp = subprocess.Popen([cfg["command"], *cfg["args"]], stdin=subprocess.PIPE,
                       stdout=subprocess.PIPE, text=True)
n = 0


def send(method, params=None, reply=True, may_fail=False):
    global n
    msg = {"jsonrpc": "2.0", "method": method, "params": params or {}}
    if reply:
        n += 1
        msg["id"] = n
    mcp.stdin.write(json.dumps(msg) + "\n")
    mcp.stdin.flush()
    while reply:
        r = json.loads(mcp.stdout.readline())
        if r.get("id") == n:
            assert "error" not in r and (may_fail or not r["result"].get("isError")), r
            return r["result"]


def tool(name, **args):
    return send("tools/call", {"name": name, "arguments": args})


try:
    send("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                        "clientInfo": {"name": "test", "version": "1"}})
    send("notifications/initialized", reply=False)
    print("outils :", len(send("tools/list")["tools"]))
    tool("browser_navigate", url="http://127.0.0.1:8899/test.webm")
    tool("browser_evaluate", function="() => { const v = document.querySelector('video');"
                                      " v.currentTime = 0; return v.play() }")
    out = subprocess.run([sys.executable, str(APP / "naivigator"), "video", "test-jfk", "-t", "20"],
                         capture_output=True, text=True, check=True).stdout
    print(out)
    assert "country" in out.lower(), "parole non transcrite"
    assert float(re.search(r"volume moyen : (-?[\d.]+)", out)[1]) > -50, "silence"
    log = __import__("urllib.request").request.urlopen("http://127.0.0.1:8765/log").read().decode()
    assert "browser_navigate" in log and "naivigator video test-jfk" in log, "commandes non journalisées"
    # prise en main : l'agent est refusé, la personne clique et tape, puis rend la main
    (test / "form.html").write_text("<meta charset=utf-8><input style='position:fixed;left:0;top:0;width:400px;height:100px'>",
                                    encoding="utf-8")
    tool("browser_navigate", url="http://127.0.0.1:8899/form.html")
    Request, urlopen = __import__("urllib.request").request.Request, __import__("urllib.request").request.urlopen

    def post(action, origin="http://127.0.0.1:8765"):
        try:
            return urlopen(Request("http://127.0.0.1:8765/input", json.dumps(action).encode(), {"Origin": origin})).status
        except OSError as e:
            return e.code

    assert post({"type": "take", "on": True}, "http://exemple.invalid") == 403, "origine étrangère acceptée"
    assert post({"type": "click", "x": 50, "y": 50}) == 409, "action sans avoir la main"
    post({"type": "take", "on": True})
    refused = send("tools/call", {"name": "browser_snapshot", "arguments": {}}, may_fail=True)
    assert refused.get("isError") and "pris la main" in refused["content"][0]["text"], refused
    post({"type": "click", "x": 50, "y": 50})
    post({"type": "text", "text": "Été 2026x"})
    post({"type": "key", "key": "Backspace"})
    __import__("time").sleep(8)
    post({"type": "take", "on": False})
    value = tool("browser_evaluate", function="() => document.querySelector('input').value")
    assert "Été 2026\\\"" in json.dumps(value["content"][0]["text"], ensure_ascii=False), value
    print("OK")
finally:
    mcp.terminate()
    web.terminate()
