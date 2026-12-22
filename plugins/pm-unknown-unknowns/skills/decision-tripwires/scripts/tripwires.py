"""Check tripwires on one or more plans and find decisions that share a failed belief."""
import argparse
from collections import Counter
from datetime import date
from html import escape
import json
from math import floor, isfinite
from pathlib import Path
import re

ORIGINS = ("raised", "held", "unread", "unfound")
FIXED = ("belief", "signal", "direction", "level", "breaks_at", "days_to_act")
LABELS = {"broken": "Past the break point", "fired": "Fired", "unread": "Reading overdue",
          "waiting": "No reading yet", "quiet": "Quiet"}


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


def number(value, label):
    require(type(value) in (int, float) and isfinite(value), f"{label} must be a number")


def fields(obj, keys, label, skip=()):
    require(isinstance(obj, dict) and set(obj) == set(keys.split()), f"{label} expects {keys}")
    for key, value in obj.items():
        if key not in skip:
            require(isinstance(value, str) and value.strip(), f"{label} missing text for {key}")


def identify(items, keys, label, skip=()):
    require(isinstance(items, list), f"Invalid {label}")
    seen = {}
    for item in items:
        fields(item, keys, label, skip)
        key = item["id"]
        require(re.fullmatch(r"[a-zA-Z0-9_-]+", key) and key not in seen, f"Invalid or duplicate ID in {label}")
        seen[key] = item
    return seen


def crossed(wire, value, limit):
    return value >= wire[limit] if wire["direction"] == "rise" else value <= wire[limit]


def validate(data):
    fields(data, "title as_of decision owner status beliefs tripwires", "Plan", ("beliefs", "tripwires"))
    end = day(data["as_of"], "as_of")
    require(data["status"] in ("active", "ended"), "Plan status must be active or ended")
    beliefs = identify(data["beliefs"], "id belief standing evidence", "beliefs")
    require(beliefs, "Record at least one belief")
    for key, item in beliefs.items():
        require(item["standing"] in ("untested", "holds", "failed"), f"{key} invalid standing")
    wires = identify(data["tripwires"], "id belief signal source reader direction level breaks_at days_to_act "
                     "next_read action actor readings response", "tripwires",
                     ("level", "breaks_at", "days_to_act", "readings", "response"))
    for key, item in wires.items():
        require(item["belief"] in beliefs, f"{key} unknown belief")
        require(item["direction"] in ("rise", "fall"), f"{key} direction must be rise or fall")
        for name in ("level", "breaks_at"):
            number(item[name], f"{key} {name}")
        require(item["level"] != item["breaks_at"] and not crossed(item, item["level"], "breaks_at"),
                f"{key} level must trip before the break point")
        require(type(item["days_to_act"]) is int and item["days_to_act"] >= 0,
                f"{key} days_to_act must be a whole number")
        require(isinstance(item["readings"], list), f"{key} invalid readings")
        last = None
        for reading in item["readings"]:
            fields(reading, "date value source", f"{key} reading", ("value",))
            number(reading["value"], f"{key} value")
            when = day(reading["date"], key)
            require(when <= end and (last is None or last < when), f"{key} readings out of order")
            last = when
        due = day(item["next_read"], key)
        require(last is None or last <= due, f"{key} next reading is before the latest one")
        require(isinstance(item["response"], str), f"{key} response must be text")
        require(not item["response"].strip() or any(crossed(item, r["value"], "level") for r in item["readings"]),
                f"{key} has a response but never fired")


def compare(old, new):
    require(old["as_of"] <= new["as_of"] and old["decision"] == new["decision"],
            "Decision changed or snapshot moved backwards")
    after = {item["id"]: item for item in new["beliefs"]}
    for item in old["beliefs"]:
        key = item["id"]
        require(key in after, f"{key} removed")
        require(item["belief"] == after[key]["belief"], f"{key} reworded")
        require(item["standing"] != "failed" or after[key]["standing"] == "failed", f"{key} cannot stop being failed")
    after = {item["id"]: item for item in new["tripwires"]}
    for item in old["tripwires"]:
        key = item["id"]
        require(key in after, f"{key} removed")
        for name in FIXED:
            require(item[name] == after[key][name], f"{key} {name} moved after it was agreed")
        require(item["readings"] == after[key]["readings"][:len(item["readings"])], f"{key} reading rewritten")
        require(after[key]["response"].startswith(item["response"].rstrip()), f"{key} response rewritten")


def together(plans):
    """Check that plans can be read side by side."""
    titles, wording = set(), {}
    for plan in plans:
        require(plan["title"] not in titles, f"Two plans are titled {plan['title']}")
        titles.add(plan["title"])
        for item in plan["beliefs"]:
            require(wording.setdefault(item["id"], item["belief"]) == item["belief"],
                    f"{item['id']} is worded differently in {plan['title']}")
    return wording


def warning(wire, today):
    """Days left and days of notice, if the pace of the last two readings holds."""
    if len(wire["readings"]) < 2:
        return None
    before, last = wire["readings"][-2:]
    sign = 1 if wire["direction"] == "rise" else -1
    days = (date.fromisoformat(last["date"]) - date.fromisoformat(before["date"])).days
    pace = sign * (last["value"] - before["value"]) / days
    if pace <= 0:
        return None
    since = (today - date.fromisoformat(last["date"])).days
    return {"left": floor(sign * (wire["breaks_at"] - last["value"]) / pace) - since,
            "notice": floor(sign * (wire["breaks_at"] - wire["level"]) / pace)}


def state(wire, today):
    values = [r["value"] for r in wire["readings"]]
    for name, limit in (("broken", "breaks_at"), ("fired", "level")):
        if any(crossed(wire, v, limit) for v in values):
            return name
    if date.fromisoformat(wire["next_read"]) < today:
        return "unread"
    return "quiet" if values else "waiting"


def analyze(plans, reviews=()):
    wording = together(plans)
    today = max(date.fromisoformat(p["as_of"]) for p in plans)
    wires = [{"plan": p, "wire": w, "state": state(w, today), "pace": warning(w, today)}
             for p in plans if p["status"] == "active" for w in p["tripwires"]]
    order = list(LABELS)
    wires.sort(key=lambda w: (order.index(w["state"]), bool(w["wire"]["response"].strip()), w["wire"]["next_read"]))
    shared = []
    for key, text in wording.items():
        users = [(p, next(b for b in p["beliefs"] if b["id"] == key))
                 for p in plans if any(b["id"] == key for b in p["beliefs"])]
        failed = [p["title"] for p, b in users if b["standing"] == "failed"]
        doubted = [w["plan"]["title"] for w in wires
                   if w["wire"]["belief"] == key and w["state"] in ("fired", "broken")]
        source = failed or doubted
        exposed = [p for p, b in users if p["status"] == "active" and b["standing"] != "failed"
                   and p["title"] not in source] if source else []
        shared.append({"id": key, "belief": text, "users": [p["title"] for p, _ in users],
                       "failed": failed, "doubted": sorted(set(doubted)), "exposed": exposed})
    bare = [(p, b) for p in plans if p["status"] == "active" for b in p["beliefs"]
            if b["standing"] != "failed" and all(w["belief"] != b["id"] for w in p["tripwires"])]
    return {"today": today.isoformat(), "wires": wires, "beliefs": shared, "bare": bare,
            "origins": Counter(s["origin"] for r in reviews for s in r["surprises"])}


def headline(result):
    due = [w for w in result["wires"] if w["state"] in ("fired", "broken") and not w["wire"]["response"].strip()]
    exposed = {p["title"] for b in result["beliefs"] for p in b["exposed"]}
    unread = sum(w["state"] == "unread" for w in result["wires"])
    parts = []
    if due:
        parts.append(f"{len(due)} fired with no recorded response.")
    if exposed:
        parts.append(f"{len(exposed)} other {'decision rests' if len(exposed) == 1 else 'decisions rest'} "
                     "on a belief in doubt.")
    if unread:
        parts.append(f"{unread} {'reading is' if unread == 1 else 'readings are'} overdue.")
    return " ".join(parts) or "No tripwire needs a decision and no reading is overdue."


def note(entry):
    """One line on whether there is still time to act."""
    wire, pace = entry["wire"], entry["pace"]
    if entry["state"] == "broken" or pace is None:
        return ""
    if entry["state"] != "fired":
        if pace["notice"] < wire["days_to_act"]:
            return (f"Level set too late. At the last pace it gives {pace['notice']} days of notice "
                    f"and acting takes {wire['days_to_act']}.")
        return ""
    if pace["left"] <= 0:
        return "At the last pace the break point has already passed."
    line = f"At the last pace the break point is about {pace['left']} days away. Acting takes {wire['days_to_act']}."
    return line + (" Too late to act in time." if pace["left"] < wire["days_to_act"] else "")


def reading(wire):
    if not wire["readings"]:
        return "no reading"
    last = wire["readings"][-1]
    return f"{last['value']:g} on {last['date']}"


def limits(wire):
    word = "at or above" if wire["direction"] == "rise" else "at or below"
    return f"fires {word} {wire['level']:g}, breaks at {wire['breaks_at']:g}"


def next_step(entry):
    wire = entry["wire"]
    if entry["state"] in ("fired", "broken"):
        return wire["response"].strip() or f"{wire['action']}. {wire['actor']} decides."
    return f"{wire['reader']} reads it by {wire['next_read']}."


def because(belief):
    where = belief["failed"] or belief["doubted"]
    return ("Failed in " if belief["failed"] else "Tripwire fired in ") + ", ".join(where)


def origins(result):
    total = sum(result["origins"].values())
    if not total:
        return ""
    return f"{total} past surprises: " + ", ".join(f"{result['origins'][k]} {k}" for k in ORIGINS) + "."


def summary(plans, result):
    lines = [f"Tripwires as of {result['today']}", headline(result), "", "Tripwires"]
    for entry in result["wires"]:
        wire = entry["wire"]
        lines.append(f"- [{LABELS[entry['state']]}] {entry['plan']['title']} {wire['id']}: {wire['signal']}. "
                     f"{reading(wire)}, {limits(wire)}. {next_step(entry)} {note(entry)}".rstrip())
    if not result["wires"]:
        lines.append("- None")
    lines += ["", "Decisions to reopen"]
    reopen = [f"- {p['title']} ({p['owner']}): {b['belief']}. {because(b)}."
              for b in result["beliefs"] for p in b["exposed"]]
    lines += reopen or ["- None found among the plans supplied"]
    lines += ["", "Beliefs with no tripwire"]
    lines += [f"- {p['title']}: {b['belief']}" for p, b in result["bare"]] or ["- None"]
    if result["origins"]:
        lines += ["", origins(result)]
    return "\n".join(lines)


def render(plans, result):
    e = escape
    cards = ""
    for entry in result["wires"]:
        wire, extra = entry["wire"], note(entry)
        loud = entry["state"] in ("broken", "fired", "unread") and not wire["response"].strip()
        cards += (f'<li{" class=alert" if loud else ""}><b>{LABELS[entry["state"]]}</b><strong>{e(wire["signal"])}</strong>'
                  f'<span>{e(entry["plan"]["title"])} · {e(wire["id"])} · {e(wire["source"])}</span>'
                  f'<p>{e(reading(wire).capitalize())}, {limits(wire)}.</p><p>{e(next_step(entry))}</p>'
                  f'{f"<p>{extra}</p>" if extra else ""}</li>')
    rows = ""
    for item in sorted(result["beliefs"], key=lambda b: (not b["exposed"], -len(b["users"]))):
        exposed = ", ".join(f"{p['title']} ({p['owner']})" for p in item["exposed"])
        why = because(item) if item["failed"] or item["doubted"] else "No failure recorded"
        rows += (f'<tr{" class=alert" if exposed else ""}><th scope="row">{e(item["belief"])}</th><td>{e(exposed) or "None"}</td>'
                 f'<td>{e(why)}</td><td>{e(", ".join(item["users"]))}</td></tr>')
    bare = "".join(f"<li>{e(p['title'])} · {e(b['belief'])}</li>" for p, b in result["bare"]) or "<li>None</li>"
    past = f"<h2>Where past surprises came from</h2><p>{origins(result)}</p>" if result["origins"] else ""
    names = "".join(f"<li>{e(p['title'])} · {e(p['decision'])} · {p['status']}, as of {p['as_of']}</li>" for p in plans)
    return f'''<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Decision Tripwires {result["today"]}</title>
<style>
*{{box-sizing:border-box}}body{{margin:auto;padding:4vw;max-width:1040px;background:#f5f5ee;color:#183936;font:16px/1.55 system-ui;overflow-wrap:anywhere}}
header{{display:flex;justify-content:space-between;gap:1rem;font-weight:650}}h1{{font:clamp(1.8rem,4.5vw,3rem)/1.15 Georgia;margin:.6em 0}}
.cards{{list-style:none;padding:0}}.cards li{{background:white;border:1px solid #ccd6d3;border-radius:10px;padding:1rem 1.2rem;margin:.8rem 0}}.cards p{{margin:.4rem 0 0}}
.cards strong,.cards span{{display:block}}.cards span{{font-size:.85rem;color:#4b6662}}.cards .alert{{border-color:#a13d16}}.alert b,.alert td:nth-child(2){{color:#a13d16;font-weight:650}}
.scroll{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;background:white}}th,td{{border:1px solid #ccd6d3;padding:.55rem .7rem;text-align:left;vertical-align:top;overflow-wrap:normal}}
</style>
<main><header>Decision Tripwires <time>{result["today"]}</time></header>
<h1>{e(headline(result))}</h1>
<ul class="cards">{cards or "<li>No tripwires on an active plan</li>"}</ul>
<h2>Beliefs and the plans that rest on them</h2><div class="scroll"><table><thead><tr><th scope="col">Belief</th><th scope="col">Reopen</th><th scope="col">Why</th><th scope="col">Used by</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>Beliefs with no tripwire</h2><ul>{bare}</ul>{past}
<h2>Plans read</h2><ul>{names}</ul>
<p>Only the files named were read. Days left assume the pace of the last two readings holds. A fired tripwire calls for a human decision.</p></main></html>
'''


def read(path):
    require(path.is_file() and path.suffix.lower() == ".json", f"Expected a JSON file at {path}")
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def read_plan(path):
    data = read(path)
    validate(data)
    return data


def read_review(path):
    data = read(path)
    require(isinstance(data, dict) and isinstance(data.get("surprises"), list), "Expected a surprise review")
    require(all(isinstance(s, dict) and s.get("origin") in ORIGINS for s in data["surprises"]),
            "Surprise review has an invalid origin")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", type=Path, nargs="+")
    parser.add_argument("--previous", type=Path, nargs="+", default=[])
    parser.add_argument("--reviews", type=Path, nargs="+", default=[])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        plans = [read_plan(path) for path in args.plans]
        current = {p["title"]: p for p in plans}
        for old in map(read_plan, args.previous):
            require(old["title"] in current, f"No current plan is titled {old['title']}")
            compare(old, current[old["title"]])
        result = analyze(plans, [read_review(path) for path in args.reviews])
        if args.output:
            require(args.output.suffix.lower() == ".html", "Choose a new .html file")
            page = render(plans, result).encode("utf-8")
            with args.output.open("xb") as output:
                output.write(page)
        print(summary(plans, result))
    except (ValueError, TypeError, OSError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
