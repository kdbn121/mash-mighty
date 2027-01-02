"""MCP server over stdin and stdout, for agents without a terminal. No packages needed."""
import json
import sys
import tempfile
from pathlib import Path

from . import __version__, choose, plan as plans, recipes

S = {"type": "string"}


def tools():
    return {
        "choose_way": ("Which way to build: website, web app, Expo, Flutter, native or visual builder. needs: words from " + ", ".join("%s (%s)" % x for x in choose.NEEDS.items()),
                       {"needs": {"type": "array", "items": {"type": "string", "enum": list(choose.NEEDS)}}}, ["needs"]),
        "new_plan": ("A first plan.json for a kind of app or website. Replace every [text] with the truth. kinds: " + ", ".join("%s (%s)" % (k, v["say"]) for k, v in recipes.TYPES.items()),
                     {"kind": {"type": "string", "enum": list(recipes.TYPES)}, "name": S, "parts": {"type": "string", "enum": ["both", "site", "app"]}, "lang": S, "brand": {**S, "description": "like #0b6e4f"}, "look": S, "folder": {**S, "description": "save plan.json here"}}, ["kind", "name"]),
        "list_blocks": ("Every block a page or screen can have, with its fields, and the looks and icons.", {}, []),
        "check_plan": ("Mistakes in a plan, and what is still to do before launch.", {"folder": S, "plan": {"type": "object"}}, []),
        "make": ("Build from the plan in folder: review (one html file to look at first), site, webapp, expo, flutter or theme.", {"folder": S, "what": {"type": "string", "enum": ["review", "site", "webapp", "expo", "flutter", "theme"]}}, ["folder", "what"]),
        "audit_code": ("Read the code of any website or app folder and list what must be fixed before launch.", {"folder": S}, ["folder"]),
        "look_at": ("Open a built website or web app folder in a browser, save pictures, and list measured faults.", {"folder": S}, ["folder"]),
    }


def call(name, a):
    from . import run
    if name == "choose_way":
        return choose.text(a["needs"])
    if name == "new_plan":
        return run.new(a["kind"], a["name"], {"both": ("site", "app")}.get(a.get("parts", "both"), (a.get("parts"),)), a.get("lang", "en"), a.get("brand"), a.get("look"), a.get("folder"))
    if name == "list_blocks":
        return run.blocks()
    if name == "check_plan":
        if a.get("plan"):
            with tempfile.TemporaryDirectory() as d:
                (Path(d) / "plan.json").write_text(json.dumps(a["plan"]), encoding="utf-8")
                return run.plan_report(d)
        return run.plan_report(a.get("folder") or ".")
    if name == "make":
        return run.make(a["what"], a["folder"])
    if name == "audit_code":
        return run.audit_report(a["folder"])[0]
    if name == "look_at":
        return run.look_at(a["folder"])[0]
    raise ValueError("no tool " + str(name))


def serve():
    out, sys.stdout = sys.stdout.buffer, sys.stderr  # nothing else may write into the answer stream
    for raw in sys.stdin.buffer:
        try:
            m = json.loads(raw)
        except ValueError:
            continue
        if not isinstance(m, dict) or "id" not in m:
            continue
        method, p = m.get("method"), m.get("params") or {}
        reply = {"jsonrpc": "2.0", "id": m["id"]}
        if method == "initialize":
            reply["result"] = {"protocolVersion": p.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "mash-app-and-website-builder", "version": __version__}}
        elif method == "ping":
            reply["result"] = {}
        elif method == "tools/list":
            reply["result"] = {"tools": [{"name": n, "description": d, "inputSchema": {"type": "object", "properties": s, "required": r}} for n, (d, s, r) in tools().items()]}
        elif method == "tools/call":
            try:
                text, bad = call(p.get("name"), p.get("arguments") or {}), False
            except (Exception, SystemExit) as x:
                text, bad = str(x) or type(x).__name__, True
            reply["result"] = {"content": [{"type": "text", "text": text}], "isError": bad}
        else:
            reply["error"] = {"code": -32601, "message": "unknown method"}
        out.write((json.dumps(reply, ensure_ascii=False) + "\n").encode())
        out.flush()
