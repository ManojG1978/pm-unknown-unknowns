"""Validate discovery snapshots and render a self-contained, read-only dashboard."""
import argparse
from collections import Counter
from datetime import date
from html import escape
import json
from pathlib import Path
import re


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def fields(obj, names, nested=None):
    require(isinstance(obj, dict) and set(obj) == set(names.split()), f"Expected {names}")
    for key, value in obj.items():
        if key == nested:
            require(isinstance(value, list) and value, f"Empty or invalid {key}")
        else:
            require(isinstance(value, str) and value.strip(), f"Missing text for {key}")


def day(value):
    require(date.fromisoformat(value).isoformat() == value, "Use YYYY-MM-DD")
    return value


def validate(data):
    fields(data, "title as_of findings", "findings")
    end = day(data["as_of"])
    ids = set()
    active = Counter()
    for item in data["findings"]:
        fields(item, "id area kind question baseline signal hypothesis rival test "
               "if_supported if_rival if_unclear history", "history")
        key = item["id"]
        require(re.fullmatch(r"[a-zA-Z0-9_-]+", key) and key not in ids, "Invalid or duplicate ID")
        ids.add(key)
        require(item["kind"] in ("risk", "opportunity"), f"{key} invalid kind")
        start = ""
        for event in item["history"]:
            keys = "date status owner review evidence decision note"
            if isinstance(event, dict) and "follow_up" in event:
                keys += " follow_up"
            fields(event, keys)
            start_date = day(event["date"])
            require(start <= start_date <= end, f"{key} event outside timeline")
            start = start_date
            review = day(event["review"])
            if "follow_up" in event:
                require(event["status"] == "closed" and day(event["follow_up"]) > start,
                        f"{key} follow-up requires a closed decision and a later date")
            if event["status"] == "closed":
                require(review == start and event["decision"] in ("changed", "retained"),
                        f"{key} closure needs a decision and matching review date")
            else:
                require(event["status"] in ("queued", "active") and review >= start and
                        event["decision"] == "pending", f"{key} invalid open state")
        if event["status"] == "active":
            area = " ".join(item["area"].casefold().split())
            active[area] += 1
            require(active[area] <= 5, f"{area} exceeds five active tests")


def compare(old, new):
    require(old["title"] == new["title"] and old["as_of"] <= new["as_of"],
            "Title changed or snapshot moved backwards")
    by_id = {r["id"]: r for r in new["findings"]}
    for before in old["findings"]:
        key = before["id"]
        require(key in by_id, f"{key} removed")
        after = by_id[key].copy()
        after["history"] = after["history"][:len(before["history"])]
        require(before == after, f"{key} prediction or history rewritten")


def row(label, value):
    return f'<div><dt>{escape(label)}</dt><dd>{escape(value)}</dd></div>'


def review_date(event):
    return event.get("follow_up") if event["status"] == "closed" else event["review"]


def agenda(data, previous):
    prior = {item["id"]: len(item["history"]) for item in previous["findings"]} if previous else {}
    entries = []
    for item in data["findings"]:
        current = item["history"][-1]
        due = review_date(current)
        flags = []
        if due and due <= data["as_of"]:
            flags.append("overdue" if due < data["as_of"] else "today")
        if "follow_up" in current:
            flags.append("follow-up")
        if previous:
            if item["id"] not in prior:
                flags.append("new")
            elif len(item["history"]) > prior[item["id"]]:
                flags.append("updated")
        entries.append((due, item, flags))
    return sorted(entries, key=lambda entry: (entry[0] is None, entry[0] or "", entry[1]["id"]))


def render(data, previous=None):
    cards = []
    counts = Counter()
    entries = agenda(data, previous)
    for due, item, tags in entries:
        current = item["history"][-1]
        status = current["status"]
        kind = item["kind"]
        counts[status] += 1
        counts["changed"] += current["decision"] == "changed"
        counts.update(tags)
        flags = " · ".join(tag for tag in tags if tag != "follow-up")
        when = "Follow-up" if "follow_up" in current else "Review"
        timing = f"{when} {due}" if due else f"Closed {current['date']}"
        body = "".join(row(label, item[field]) for label, field in (
            ("Baseline", "baseline"), ("Signal", "signal"), ("Hypothesis", "hypothesis"),
            ("Rival", "rival"), ("Test", "test"), ("If supported", "if_supported"),
            ("If rival wins", "if_rival"), ("If unclear", "if_unclear")))
        timeline = ""
        for event in reversed(item["history"]):
            timeline += "<section><h3>" + escape(" · ".join(
                event[k] for k in ("date", "status", "decision"))) + "</h3><dl>"
            timeline += "".join(row(k.replace("_", " ").title(), event[k]) for k in
                                ("owner", "review", "follow_up", "evidence", "note")
                                if k in event) + "</dl></section>"
        cards.append(f'''<details data-tags="{kind} {status} {' '.join(tags)} {current['decision']}">
<summary><span class="{kind}">{kind}</span> {escape(item['area'])} / {item['id']}
<strong>{escape(item['question'])}</strong>
{status} · {current['decision']} · {escape(current['owner'])} · {timing} <b>{flags}</b></summary>
<p><strong>Latest note</strong> · {escape(current['note'])}</p>
<dl>{body}</dl><h2>Decision history</h2>{timeline}</details>''')
    stats = "".join(f'<div><strong>{counts[k]}</strong>{k}</div>'
                    for k in ("active", "queued", "overdue", "closed", "changed"))
    title = escape(data["title"])
    next_date = entries[0][0]
    if counts["overdue"] or counts["today"]:
        lead = f'{counts["overdue"]} overdue · {counts["today"]} due today'
    else:
        lead = f"Next review {next_date}" if next_date else "No reviews scheduled"
    changes = filters = ""
    if previous:
        changes = (f'<p>Since the {previous["as_of"]} snapshot · {counts["new"]} new · '
                   f'{counts["updated"]} updated</p>')
        filters = "<option>new</option><option>updated</option>"
    return f'''<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{title} | Discovery Workbench</title>
<style>
*{{box-sizing:border-box}}body{{margin:auto;padding:4vw;max-width:970px;background:#f5f5ee;color:#183936;font:16px/1.55 system-ui;overflow-wrap:anywhere}}
header,nav{{display:flex;gap:1rem;flex-wrap:wrap;align-items:center}}
header{{justify-content:space-between;font-weight:650}}h1{{font:clamp(2rem,5vw,3.6rem)/1.1 Georgia;margin:.6em 0}}
article{{display:grid;grid-template-columns:repeat(5,1fr);background:#114d47;color:white;padding:1rem;border-radius:12px;text-align:center}}
article strong{{display:block;font-size:1.65rem}}nav{{margin:1.4rem 0}}
input,select{{max-width:100%;padding:.65rem;font:inherit;border:1px solid #78918d;border-radius:6px}}input{{flex:1;min-width:10rem}}
details{{background:white;border:1px solid #ccd6d3;border-radius:10px;margin:1rem 0;padding:1.2rem}}
summary{{cursor:pointer}}summary strong{{display:block;font-size:1.2rem;margin:.6rem 0}}
span{{font-size:.78rem;text-transform:uppercase;letter-spacing:.08em;font-weight:bold;color:#006a5b}}b,.risk{{color:#a13d16}}
dl>div{{display:grid;grid-template-columns:9rem 1fr;padding:.6rem 0;border-top:1px solid #e1e8e6}}dt{{font-weight:650}}dd{{margin:0}}
section{{border-left:3px solid #39817b;padding-left:1rem}}
@media(max-width:600px){{dl>div{{display:block}}article{{font-size:.8rem;padding:.5rem .2rem;grid-template-columns:repeat(3,1fr)}}}}
</style>
<main><header>Discovery Workbench <time>{data['as_of']}</time></header>
<h1>{title}</h1><article aria-label="Snapshot totals">{stats}</article>
<h2>{lead}</h2>
<p>Scheduled follow-ups on closed decisions · {counts["follow-up"]}</p>
{changes}
<nav><input type="search" aria-label="Search findings" placeholder="Search evidence">
<select aria-label="Filter findings"><option value="">All findings</option>
<option>risk</option><option>opportunity</option><option>active</option><option>queued</option>
<option>overdue</option><option>today</option><option>follow-up</option>{filters}
<option>closed</option><option>changed</option><option>retained</option></select>
<output aria-live="polite">{len(cards)} shown</output></nav>
{''.join(cards)}</main>
<script>
const search=document.querySelector('input'), filter=document.querySelector('select');
function update(){{
  let count=0;
  for(const card of document.querySelectorAll('details')){{
    card.hidden=!(card.textContent.toLowerCase().includes(search.value.trim().toLowerCase())
      && (!filter.value || card.dataset.tags.split(' ').includes(filter.value)));
    if(!card.hidden) count++;
  }}
  document.querySelector('output').textContent=count+' shown';
}}
search.addEventListener('input',update);
filter.addEventListener('change',update);
</script></html>
'''


def read(path):
    require(path.is_file() and path.suffix.lower() == ".json", "Expected a JSON file")
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    validate(data)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    try:
        data = read(args.snapshot)
        previous = read(args.previous) if args.previous else None
        if previous:
            compare(previous, data)
        require(args.output.suffix.lower() == ".html", "Choose a new .html file")
        page = render(data, previous).encode("utf-8")
        with args.output.open("xb") as output:
            output.write(page)
    except (ValueError, OSError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
