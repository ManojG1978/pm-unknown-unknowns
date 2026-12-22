"""Compare separately written lists of concerns and estimate how many remain unnamed."""
import argparse
from datetime import date
from html import escape
import json
from pathlib import Path
import re

KINDS = ("person", "ai", "record")
STANDING = ("open", "confirmed", "rejected")
AI = "AI passes (pooled)"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def text(value, label):
    require(isinstance(value, str) and value.strip(), f"Missing text for {label}")


def names(value, label, allowed=None, empty=False):
    require(isinstance(value, list) and (value or empty), f"Empty or invalid {label}")
    for name in value:
        text(name, label)
        require(allowed is None or name in allowed, f"Unknown entry in {label}")
    require(len(set(value)) == len(value), f"Duplicate entry in {label}")


def fields(obj, keys, label):
    require(isinstance(obj, dict) and set(obj) == set(keys.split()), f"{label} expects {keys}")


def identify(items, keys, label):
    require(isinstance(items, list) and items, f"Empty or invalid {label}")
    seen = {}
    for item in items:
        fields(item, keys, label)
        key = item["id"]
        require(isinstance(key, str) and re.fullmatch(r"[a-zA-Z0-9_-]+", key) and key not in seen,
                f"Invalid or duplicate ID in {label}")
        seen[key] = item
    return seen


def validate(data):
    fields(data, "title as_of decision areas scope sources concerns", "Census")
    for key in ("title", "as_of", "decision"):
        text(data[key], key)
    require(date.fromisoformat(data["as_of"]).isoformat() == data["as_of"], "Use YYYY-MM-DD")
    names(data["areas"], "areas")
    names(data["scope"], "scope", data["areas"])
    sources = identify(data["sources"], "id role kind separate covered", "sources")
    for key, source in sources.items():
        text(source["role"], f"{key} role")
        require(source["kind"] in KINDS, f"{key} invalid kind")
        require(isinstance(source["separate"], bool), f"{key} separate must be true or false")
        names(source["covered"], f"{key} covered", data["areas"])
    for key, item in identify(data["concerns"], "id area concern named_by standing note",
                              "concerns").items():
        for field in ("concern", "note"):
            text(item[field], f"{key} {field}")
        require(item["area"] in data["areas"], f"{key} unknown area")
        require(item["standing"] in STANDING, f"{key} invalid standing")
        names(item["named_by"], f"{key} named_by", sources)
        require(all(item["area"] in sources[s]["covered"] for s in item["named_by"]),
                f"{key} named by a source that did not cover {item['area']}")


def floor(m, once, twice):
    """Bias-corrected Chao2 lower bound on items no source named."""
    return (m - 1) / m * once * (once - 1) / (2 * (twice + 1))


def analyze(data):
    voices = {}
    for source in data["sources"]:
        if source["separate"]:
            name = AI if source["kind"] == "ai" else source["id"]
            voice = voices.setdefault(name, {"kind": source["kind"], "ids": set(), "covered": set()})
            voice["ids"].add(source["id"])
            voice["covered"].update(source["covered"])
    counted = {k: v for k, v in voices.items() if v["covered"] >= set(data["scope"])}
    people = sum(v["kind"] == "person" for v in counted.values())

    def mentions(item, group):
        return sum(bool(v["ids"] & set(item["named_by"])) for v in group.values())

    tally = [n for item in data["concerns"]
             if item["area"] in data["scope"] and item["standing"] != "rejected"
             and (n := mentions(item, counted))]
    m, once, twice = len(counted), tally.count(1), tally.count(2)
    result = {"sources": m, "people": people, "observed": len(tally), "once": once, "twice": twice,
              "unseen": None, "if_merged": None, "reason": ""}
    if m < 3:
        result["reason"] = f"Needs three separate sources across the shared scope. Found {m}."
    elif people < 2:
        result["reason"] = f"Needs at least two people among the separate sources. Found {people}."
    elif not tally:
        result["reason"] = "No concerns were counted in the shared scope."
    else:
        result["unseen"] = floor(m, once, twice)
        if once >= 2:
            result["if_merged"] = floor(m, once - 2, twice + 1)
    result["areas"] = [
        (area, sum(area in v["covered"] for v in voices.values()),
         sum(i["area"] == area and i["standing"] != "rejected" for i in data["concerns"]))
        for area in data["areas"]]
    result["single"] = [item for item in data["concerns"]
                        if item["standing"] != "rejected" and mentions(item, voices) == 1]
    return result


def headline(result):
    if result["unseen"] is None:
        return "No estimate. " + result["reason"]
    if result["unseen"] < 0.5:
        return "Separate lists mostly agree. Another review of the same kind is unlikely to add much."
    n = max(1, round(result["unseen"]))
    return f"Roughly {n} or more concerns probably remain unnamed."


def coverage(sources, concerns):
    if sources == 0:
        return "Nobody examined this separately"
    if sources == 1:
        return "One source only"
    return "Examined, some concerns named" if concerns else "Examined, nothing named"


def arithmetic(result):
    parts = [f"{result['observed']} concerns from {result['sources']} separate sources in the shared "
             f"scope. {result['once']} named once, {result['twice']} named twice."]
    if result["unseen"] is not None:
        parts.append(f"Estimated unnamed {result['unseen']:.1f}.")
    if result["if_merged"] is not None:
        parts.append("If one pair of single mentions is really the same concern, "
                     f"{result['if_merged']:.1f}.")
    return " ".join(parts)


LIMIT = ("A rough figure that usually runs low. It covers concerns these reviewers could name in the "
         "shared scope. It gives no odds or severity.")


def summary(data, result):
    lines = [data["title"], headline(result), arithmetic(result), LIMIT, "", "Areas"]
    lines += [f"- {area}: {coverage(n, c)} (sources {n}, concerns {c})"
              for area, n, c in result["areas"]]
    lines += ["", "Named by one source"]
    lines += [f"- {i['id']} {i['concern']}" for i in result["single"]] or ["- None"]
    return "\n".join(lines)


def render(data, result):
    e = escape
    sources = data["sources"]
    head = "".join(f'<th scope="col">{e(s["role"])}<small>{e(s["kind"])}'
                   f'{"" if s["separate"] else ", not separate"}</small></th>' for s in sources)
    rows = ""
    for area, n, c in result["areas"]:
        shared = " <small>shared scope</small>" if area in data["scope"] else ""
        cells = ""
        for s in sources:
            count = sum(i["area"] == area and s["id"] in i["named_by"]
                        and i["standing"] != "rejected" for i in data["concerns"])
            cells += (f"<td>{count}</td>" if area in s["covered"]
                      else '<td class="gap">Not examined</td>')
        rows += (f'<tr{" class=alert" if n < 2 else ""}><th scope="row">{e(area)}{shared}</th>'
                 f"<td>{coverage(n, c)}</td>{cells}</tr>")
    roles = {s["id"]: s["role"] for s in sources}
    single = {i["id"] for i in result["single"]}
    cards = ""
    for item in sorted(data["concerns"], key=lambda i: (i["standing"] == "rejected",
                                                        i["id"] not in single)):
        flag = " · <b>one source</b>" if item["id"] in single else ""
        cards += (f'<li><strong>{e(item["concern"])}</strong><span>{e(item["id"])} · {e(item["area"])}'
                  f' · {item["standing"]}{flag}</span><span>Named by '
                  f'{e(", ".join(roles[s] for s in item["named_by"]))}</span><p>{e(item["note"])}</p></li>')
    return f'''<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{e(data["title"])} | Blind Spot Census</title>
<style>
*{{box-sizing:border-box}}body{{margin:auto;padding:4vw;max-width:1040px;background:#f5f5ee;color:#183936;font:16px/1.55 system-ui;overflow-wrap:anywhere}}
header{{display:flex;justify-content:space-between;gap:1rem;font-weight:650}}h1{{font:clamp(1.8rem,4.5vw,3rem)/1.15 Georgia;margin:.6em 0 .3em}}
article{{background:#114d47;color:white;padding:1.2rem 1.4rem;border-radius:12px;margin:1.4rem 0}}article strong{{display:block;font-size:1.4rem;line-height:1.3}}
.scroll{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;background:white}}th,td{{border:1px solid #ccd6d3;padding:.55rem .7rem;text-align:left;vertical-align:top;overflow-wrap:normal}}
small,li span{{display:block;font-size:.82rem;font-weight:400;color:#4b6662}}.gap{{color:#a13d16;font-size:.85rem}}.alert th,.alert td:nth-child(2),b{{color:#a13d16}}
ul{{list-style:none;padding:0}}li{{background:white;border:1px solid #ccd6d3;border-radius:10px;padding:1rem 1.2rem;margin:.8rem 0}}li p{{margin:.5rem 0 0}}
</style>
<main><header>Blind Spot Census <time>{data["as_of"]}</time></header>
<h1>{e(data["title"])}</h1><p>Decision · {e(data["decision"])}</p>
<article><strong>{e(headline(result))}</strong><p>{e(arithmetic(result))}</p><p>{LIMIT}</p></article>
<h2>Who looked where</h2><div class="scroll"><table><thead><tr><th scope="col">Area</th><th scope="col">Reading</th>{head}</tr></thead><tbody>{rows}</tbody></table></div>
<p>Numbers count concerns named. All AI passes count as one source.</p>
<h2>Concerns</h2><ul>{cards}</ul></main></html>
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("census", type=Path)
    parser.add_argument("output", type=Path, nargs="?")
    args = parser.parse_args()
    try:
        require(args.census.is_file() and args.census.suffix.lower() == ".json", "Expected a JSON file")
        data = json.loads(args.census.read_text(encoding="utf-8"), object_pairs_hook=unique)
        validate(data)
        result = analyze(data)
        if args.output:
            require(args.output.suffix.lower() == ".html", "Choose a new .html file")
            page = render(data, result).encode("utf-8")
            with args.output.open("xb") as output:
                output.write(page)
        print(summary(data, result))
    except (ValueError, TypeError, OSError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
