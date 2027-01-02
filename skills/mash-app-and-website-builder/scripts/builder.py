#!/usr/bin/env python3
"""MASH App and Website Builder. One plan in, website and apps out.

  builder.py doctor                           what is installed, and what each part needs
  builder.py choose found stores offline      which way to build, with the reason
  builder.py new FOLDER --type shop --name "My shop"      a first plan.json
  builder.py blocks                           every block, look and icon
  builder.py plan FOLDER                      mistakes, and what is open before launch
  builder.py make review FOLDER               ONE html file with website and app inside. Show this first
  builder.py make site|webapp|expo|flutter|theme FOLDER
  builder.py look FOLDER/site                 pictures in a real browser, and measured faults
  builder.py audit FOLDER                     read the code of any website or app before launch
  builder.py pack FOLDER/site                 zip with the version in its name
  builder.py words                            the small texts, to translate them
  builder.py mcp                              MCP server for agents without a terminal
"""
import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mbuild import Stop, __version__, choose, mcp, plan, recipes, run  # noqa: E402


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(prog="builder.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="do", metavar="COMMAND", required=True)
    sub.add_parser("doctor")
    c = sub.add_parser("choose")
    c.add_argument("needs", nargs="*", help=", ".join("%s: %s" % x for x in choose.NEEDS.items()))
    c = sub.add_parser("new")
    c.add_argument("folder")
    c.add_argument("--type", required=True, help=", ".join(recipes.TYPES))
    c.add_argument("--name", required=True)
    c.add_argument("--part", choices=["both", "site", "app"], default="both")
    c.add_argument("--lang", default="en")
    c.add_argument("--brand", help="colour like #0b6e4f")
    c.add_argument("--look")
    sub.add_parser("blocks")
    sub.add_parser("words")
    sub.add_parser("mcp")
    c = sub.add_parser("plan")
    c.add_argument("folder", nargs="?", default=".")
    c = sub.add_parser("make")
    c.add_argument("what", choices=["review", "site", "webapp", "expo", "flutter", "theme"])
    c.add_argument("folder", nargs="?", default=".")
    c.add_argument("--out")
    c.add_argument("--no-install", action="store_true", help="expo: do not run npm install")
    for name in ("look", "audit", "pack"):
        c = sub.add_parser(name)
        c.add_argument("folder")
        if name == "look":
            c.add_argument("--out")
        if name == "pack":
            c.add_argument("--plan", help="folder with plan.json, when it is not one level up")
    a = p.parse_args(argv)
    bad = 0
    if a.do == "mcp":
        return mcp.serve()
    if a.do == "doctor":
        t = run.doctor()
    elif a.do == "choose":
        try:
            t = choose.text(a.needs)
        except ValueError as e:
            raise Stop(str(e))
    elif a.do == "new":
        t = run.new(a.type, a.name, ("site", "app") if a.part == "both" else (a.part,), a.lang, a.brand, a.look, a.folder)
    elif a.do == "blocks":
        t = run.blocks()
    elif a.do == "words":
        t = json.dumps(plan.WORDS["en"], ensure_ascii=False, indent=1)
    elif a.do == "plan":
        t = run.plan_report(a.folder)
        bad = "mistakes" in t.splitlines()[0]
    elif a.do == "make":
        t = run.make(a.what, a.folder, a.out, not a.no_install)
    elif a.do == "look":
        t, bad = run.look_at(a.folder, a.out)
    elif a.do == "audit":
        t, bad = run.audit_report(a.folder)
    else:
        t = run.pack(a.folder, a.plan)
    print(t)
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:  # piped into head
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
