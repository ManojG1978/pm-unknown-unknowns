"""Score recorded forecasts and trace surprises to their earliest signal."""
import argparse
from collections import Counter
from datetime import date
from html import escape
import json
from pathlib import Path
import re
from statistics import median

ORIGINS = {
    "raised": "Someone named it and it was set aside",
    "held": "Someone knew and nobody asked",
    "unread": "A signal existed and nobody was watching it",
    "unfound": "No earlier signal found in the records searched",
}
ENOUGH = 20


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def day(value, label):
    require(isinstance(value, str), f"Missing date for {label}")
    parsed = date.fromisoformat(value)
    require(parsed.isoformat() == value, "Use YYYY-MM-DD")
    return parsed


def fields(obj, keys, label, skip=()):
    require(isinstance(obj, dict) and set(obj) == set(keys.split()), f"{label} expects {keys}")
    for key, value in obj.items():
        if key not in skip:
            require(isinstance(value, str) and value.strip(), f"{label} missing text for {key}")


def identify(items, keys, label, skip):
    require(isinstance(items, list), f"Invalid {label}")
    seen = {}
    for item in items:
        fields(item, keys, label, skip)
        key = item["id"]
        require(re.fullmatch(r"[a-zA-Z0-9_-]+", key) and key != "none" and key not in seen,
                f"Invalid or duplicate ID in {label}")
        seen[key] = item
    return seen


def validate(data):
    fields(data, "title as_of decision forecasts surprises", "Review", ("forecasts", "surprises"))
    end = day(data["as_of"], "as_of")
    forecasts = identify(data["forecasts"], "id claim by made chance due outcome settled evidence",
                         "forecasts", ("chance", "settled"))
    require(forecasts, "Record at least one forecast")
    for key, item in forecasts.items():
        made = day(item["made"], key)
        require(made <= end and made <= day(item["due"], key), f"{key} dates out of order")
        require(type(item["chance"]) is int and 1 <= item["chance"] <= 99,
                f"{key} chance must be a whole number from 1 to 99")
        require(item["outcome"] in ("open", "yes", "no", "void"), f"{key} invalid outcome")
        if item["outcome"] == "open":
            require(item["settled"] == "", f"{key} open forecast cannot have a settled date")
        else:
            require(made < day(item["settled"], key) <= end, f"{key} settled date out of order")
    for key, item in identify(data["surprises"], "id what effect forecast noticed origin first_signal "
                              "evidence next_time", "surprises", ("first_signal",)).items():
        noticed = day(item["noticed"], key)
        require(noticed <= end, f"{key} noticed after the snapshot")
        require(item["effect"] in ("harm", "benefit", "mixed"), f"{key} invalid effect")
        require(item["forecast"] == "none" or item["forecast"] in forecasts, f"{key} unknown forecast")
        require(item["origin"] in ORIGINS, f"{key} invalid origin")
        if item["origin"] == "unfound":
            require(item["first_signal"] == "", f"{key} unfound origin cannot have a first signal")
        else:
            require(day(item["first_signal"], key) <= noticed, f"{key} signal after it was noticed")


def compare(old, new):
    require(old["title"] == new["title"] and old["as_of"] <= new["as_of"],
            "Title changed or snapshot moved backwards")
    for group, always in (("forecasts", ("claim", "by", "made", "chance", "due")),
                          ("surprises", ("what", "noticed"))):
        after = {item["id"]: item for item in new[group]}
        before = {item["id"] for item in old[group]}
        for item in old[group]:
            key = item["id"]
            require(key in after, f"{key} removed")
            kept = always
            if group == "forecasts" and item["outcome"] != "open":
                kept += ("outcome", "settled", "evidence")
            require(all(item[k] == after[key][k] for k in kept), f"{key} record rewritten")
        if group == "forecasts":
            for key in after.keys() - before:
                require(after[key]["made"] >= old["as_of"], f"{key} dated before the earlier snapshot")


def lag(item):
    if not item["first_signal"]:
        return None
    return (date.fromisoformat(item["noticed"]) - date.fromisoformat(item["first_signal"])).days


def analyze(data):
    settled = [f for f in data["forecasts"] if f["outcome"] in ("yes", "no")]
    happened = sum(f["outcome"] == "yes" for f in settled)
    explained = {s["forecast"] for s in data["surprises"]}
    misses = [f for f in settled if (f["chance"] > 50) != (f["outcome"] == "yes") and f["chance"] != 50]
    lags = [n for s in data["surprises"] if (n := lag(s)) is not None]
    return {
        "settled": len(settled),
        "happened": happened,
        "expected": sum(f["chance"] for f in settled) / 100,
        "brier": sum((f["chance"] / 100 - (f["outcome"] == "yes")) ** 2 for f in settled)
        / len(settled) if settled else None,
        "misses": misses,
        "unexplained": [f for f in misses if f["id"] not in explained],
        "overdue": [f for f in data["forecasts"] if f["outcome"] == "open" and f["due"] < data["as_of"]],
        "origins": Counter(s["origin"] for s in data["surprises"]),
        "signals": len(lags),
        "lag": median(lags) if lags else None,
        "unforecast": sum(s["forecast"] == "none" for s in data["surprises"]),
    }


def headline(data, result):
    total = len(data["surprises"])
    if not total:
        return "No surprises recorded."
    return f"{result['signals']} of {total} surprises had an earlier signal."


def score(result):
    if result["brier"] is None:
        return "No settled forecasts to score."
    line = (f"Expected {result['expected']:.1f} of {result['settled']} forecasts to come true. "
            f"{result['happened']} did. Brier score {result['brier']:.2f}, where 0 is perfect and "
            "always saying 50% scores 0.25.")
    if result["settled"] < ENOUGH:
        line += f" Too few to judge calibration. Wait for {ENOUGH}."
    return line


def timing(data, result):
    parts = []
    if result["lag"] is not None:
        parts.append(f"The median gap between signal and notice was {result['lag']:g} days.")
    if data["surprises"]:
        parts.append(f"{result['unforecast']} had no related forecast.")
    return " ".join(parts)


def attention(data, result, checked):
    notes = [f"{f['id']} missed at {f['chance']}% and has no surprise recorded. {f['claim']}"
             for f in result["unexplained"]]
    notes += [f"{f['id']} was due {f['due']} and is still open. {f['claim']}" for f in result["overdue"]]
    if not checked:
        notes.append("No earlier snapshot supplied. Forecast dates are as reported.")
    return notes


def summary(data, result, checked):
    lines = [data["title"], headline(data, result), timing(data, result), score(result), "", "Origins"]
    lines += [f"- {key}: {result['origins'][key]} ({why})" for key, why in ORIGINS.items()]
    lines += ["", "Needs attention"]
    lines += [f"- {note}" for note in attention(data, result, checked)] or ["- None"]
    return "\n".join(lines)


def render(data, result, checked):
    e = escape
    bars = "".join(
        f'<div><strong>{result["origins"][key]}</strong>{key}<small>{why}</small></div>'
        for key, why in ORIGINS.items())
    cards = ""
    for item in sorted(data["surprises"], key=lambda s: -(lag(s) or 0)):
        days = lag(item)
        when = f"signal {item['first_signal']}, {days} days earlier" if days is not None else "no signal found"
        cards += (f'<li><strong>{e(item["what"])}</strong><span>{e(item["id"])} · {item["effect"]} · '
                  f'<b>{item["origin"]}</b> · forecast {e(item["forecast"])}</span>'
                  f'<span>Noticed {item["noticed"]}, {when}</span><p>{e(item["evidence"])}</p>'
                  f'<p><em>Next time</em> · {e(item["next_time"])}</p></li>')
    words = {"yes": "Came true", "no": "Did not", "open": "Open", "void": "Void"}
    missed = {f["id"] for f in result["misses"]}
    rows = "".join(
        f'<tr{" class=alert" if f["id"] in missed else ""}><th scope="row">{e(f["id"])}</th>'
        f'<td>{e(f["claim"])}<small>{e(f["by"])}, {f["made"]}, due {f["due"]}</small></td>'
        f'<td>{f["chance"]}%</td><td>{words[f["outcome"]]}</td><td>{e(f["evidence"])}</td></tr>'
        for f in data["forecasts"])
    notes = "".join(f"<li>{e(note)}</li>" for note in attention(data, result, checked)) or "<li>None</li>"
    return f'''<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{e(data["title"])} | Surprise Review</title>
<style>
*{{box-sizing:border-box}}body{{margin:auto;padding:4vw;max-width:1040px;background:#f5f5ee;color:#183936;font:16px/1.55 system-ui;overflow-wrap:anywhere}}
header{{display:flex;justify-content:space-between;gap:1rem;font-weight:650}}h1{{font:clamp(1.8rem,4.5vw,3rem)/1.15 Georgia;margin:.6em 0 .3em}}
article{{background:#114d47;color:white;padding:1.2rem 1.4rem;border-radius:12px;margin:1.4rem 0}}article>strong{{display:block;font-size:1.4rem;line-height:1.3}}
.origins{{display:grid;grid-template-columns:repeat(4,1fr);gap:.8rem}}.origins div{{background:white;border:1px solid #ccd6d3;border-radius:10px;padding:.9rem}}.origins strong{{display:block;font-size:1.7rem;line-height:1.2}}
.scroll{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;background:white}}th,td{{border:1px solid #ccd6d3;padding:.55rem .7rem;text-align:left;vertical-align:top;overflow-wrap:normal}}
small,.cards span{{display:block;font-size:.82rem;font-weight:400;color:#4b6662}}.alert td:nth-child(3),.alert td:nth-child(4),b{{color:#a13d16;font-weight:650}}
.cards{{list-style:none;padding:0}}.cards li{{background:white;border:1px solid #ccd6d3;border-radius:10px;padding:1rem 1.2rem;margin:.8rem 0}}.cards p{{margin:.5rem 0 0}}
@media(max-width:640px){{.origins{{grid-template-columns:repeat(2,1fr)}}}}
</style>
<main><header>Surprise Review <time>{data["as_of"]}</time></header>
<h1>{e(data["title"])}</h1><p>Decision · {e(data["decision"])}</p>
<article><strong>{e(headline(data, result))}</strong><p>{e(timing(data, result))}</p><p>{e(score(result))}</p></article>
<h2>Where surprises came from</h2><div class="origins">{bars}</div>
<h2>Surprises</h2><ul class="cards">{cards or "<li>None recorded</li>"}</ul>
<h2>Forecasts</h2><div class="scroll"><table><thead><tr><th scope="col">ID</th><th scope="col">Claim</th><th scope="col">Chance</th><th scope="col">Outcome</th><th scope="col">Evidence</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>Needs attention</h2><ul>{notes}</ul></main></html>
'''


def read(path):
    require(path.is_file() and path.suffix.lower() == ".json", "Expected a JSON file")
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    validate(data)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("output", type=Path, nargs="?")
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    try:
        data = read(args.snapshot)
        if args.previous:
            compare(read(args.previous), data)
        result = analyze(data)
        checked = args.previous is not None
        if args.output:
            require(args.output.suffix.lower() == ".html", "Choose a new .html file")
            page = render(data, result, checked).encode("utf-8")
            with args.output.open("xb") as output:
                output.write(page)
        print(summary(data, result, checked))
    except (ValueError, TypeError, OSError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
