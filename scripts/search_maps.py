#!/usr/bin/env python3
"""Search ranked/loved osu! standard maps (most favourited first) and list difficulties in a star range.
Prints the result, also as a run annotation. Saves nothing.
Reads OSU_CLIENT_ID / OSU_CLIENT_SECRET, QUERIES (comma-separated), STARS ("4.3-5.8"). ~1 request per query."""
import os, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from me_plays import Api  # noqa: E402

OUT = []
def say(line=""):
    print(line); OUT.append(line)


def main():
    lo, hi = (float(x) for x in (os.environ.get("STARS") or "4.3-5.8").split("-"))
    api = Api(os.environ["OSU_CLIENT_ID"], os.environ["OSU_CLIENT_SECRET"])
    seen = set()
    for q in [x.strip() for x in os.environ["QUERIES"].split(",") if x.strip()]:
        for status in ("ranked", "loved"):
            r = api.call(f"/beatmapsets/search?q={urllib.parse.quote(q)}&m=0&s={status}&sort=favourites_desc") or {}
            for s in r.get("beatmapsets") or []:
                if s["id"] in seen: continue
                seen.add(s["id"])
                ds = [b for b in s.get("beatmaps") or [] if b.get("mode") == "osu" and lo <= b["difficulty_rating"] <= hi]
                for b in ds:
                    say(f"{q}|{status}|{s['artist']} - {s['title']}|{b['version']}|{b['difficulty_rating']:.2f}|{b.get('hit_length')}|{s.get('bpm')}|"
                        f"{s.get('favourite_count')}|{s['creator']}|{s['id']}|{b['id']}")


if __name__ == "__main__":
    main()
    if os.environ.get("GITHUB_ACTIONS"):
        print("::notice title=Map search::" + "%0A".join(l.replace("%", "%25") for l in OUT[:400]))
