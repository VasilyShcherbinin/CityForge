"""Join the 43 aerial cases and 50 failed roof screens to the next UE review."""

import csv
import json
from collections import Counter

import quality
from centre_views import OUT, STUDY, read

PRIOR = "SurveyCentre06"


def research(refs):
    collected = {}
    for part in ("west", "highstreet", "top"):
        sheet = read(STUDY / (part + "-research.json"))
        if collected.keys() & sheet.keys():
            raise ValueError("Duplicate research")
        collected.update(sheet)
    if set(collected) != {k for k, f in refs.items() if f["scope"] == "aerial"}:
        raise ValueError("Unexpected aerial selection")
    for k, record in collected.items():
        refs[k].update(
            url=record["url"],
            credit=record["credit"],
            scope=record["evidence"],
            observed=record["observed"],
            unknown=record["limitations"],
        )
    return collected


def measure(old, roof):
    prior = "passed" if old["passed"] else "flagged"
    current = "passed" if roof["pass"] else "flagged"
    absolute = roof["absolute"]
    return (
        f"Roof check {prior} to {current}. Median error {old['median']:.2f} to {roof['median_abs_m']:.2f} m. "
        f"{roof['over_3m']} of {roof['hits']} hits over 3 m. Coverage {100 * roof['coverage']:.1f}%. "
        f"Against absolute surface elevation the median error is {absolute['median_abs_m']:.2f} m. "
        f"Terrain range {roof['terrain_span_m']:.2f} m."
    )


def publish_followup(level, items, template, roofs):
    old = read(STUDY / "screen06.json")
    path = OUT / PRIOR / "verified.json"
    if not path.exists():
        print("Previous UE archive absent. Publishing only the full parent comparison.")
        return
    manifest = read(path)
    if manifest["level"] != PRIOR or not any(
        name.endswith("poses.json") and value == quality.digest(OUT / "poses.json")
        for name, value in manifest["inputs"].items()
    ):
        raise ValueError("Old cameras not aligned")
    previous = {r["name"]: r for r in manifest["views"]}
    early = OUT / PRIOR / "index.html"
    if early.exists():
        (OUT / "archive06.html").write_bytes(early.read_bytes())
    focus = []
    for item in items:
        k = item["id"]
        if k not in old:
            continue
        record = previous[item["camera"]]
        if record["name"] != old[k]["camera"] or record["after_hash"] != quality.digest(
            OUT / record["after"]
        ):
            raise ValueError("Previous render changed")
        focus.append(
            dict(item, before=record["after"], before_hash=record["after_hash"])
        )
    if len(focus) != 90:
        raise ValueError("Focus list changed")
    payload = json.dumps({"level": level, "rows": focus}, allow_nan=False)
    content = (
        template.replace("__DATA__", payload.replace("<", r"\u003c"))
        .replace("<h1>City Centre</h1>", "<h1>City Centre follow-up</h1>")
        .replace(
            "<span>Before</span><span>After</span>",
            f"<span>{PRIOR}</span><span>{level}</span>",
        )
    )
    (OUT / "followup.html").write_text(content, encoding="utf8")
    with (OUT / "followup.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "camera",
                "id",
                "building",
                "scope",
                "source",
                "previous_pass",
                "pass",
                "previous_median_m",
                "median_m",
                "absolute_median_m",
                "terrain_span_m",
                "over_3m",
                "hits",
                "coverage",
                "decision",
                "limitations",
                "before",
                "after",
            ]
        )
        for item in focus:
            k = item["id"]
            n = roofs[k]
            writer.writerow(
                [
                    item["camera"],
                    k,
                    item["title"],
                    item["evidence"]["scope"],
                    item["evidence"]["url"],
                    old[k]["passed"],
                    n["pass"],
                    old[k]["median"],
                    n["median_abs_m"],
                    n["absolute"]["median_abs_m"],
                    n["terrain_span_m"],
                    n["over_3m"],
                    n["hits"],
                    n["coverage"],
                    item["reason"],
                    item["evidence"]["unknown"],
                    item["before"],
                    item["after"],
                ]
            )
    print(
        "Roof transitions",
        Counter((v["passed"], roofs[k]["pass"]) for k, v in old.items()),
    )
