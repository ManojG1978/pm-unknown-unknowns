"""Build each edition in memory from the reviewed skill and server inventories."""

import copy
import json
import re
from urllib.parse import urlsplit

TOOLS = {
    "product-decision": "Use compare_scenarios and analyze_sensitivity with absolute percentage points. Use calculate_break_even for contribution margin, calculate_cannibalization for switching and evaluate_experiment for missing outcomes. Explain bounds and uncertainty. Use record_decision only for a confirmed choice.",
    "pm-unknown-unknowns": "Use bound_overlap to test cohort claims. Use register_assumption for a falsifiable belief linked to a saved decision and record_assumption_evidence for dated updates. Check assumption_dependencies before extrapolating.",
    "product-xray": "Use bound_overlap for distinct members of the same population. Check shared or contradicted beliefs with assumption_dependencies and inspect their evidence with get_record. Flag gaps without claiming causality.",
    "blind-spot-census": "Use estimate_unseen after matching the lists, counting all AI passes as one source and only areas every source examined. Report its reason when it gives no number. Use search_decisions only to find a prior census the user saved.",
    "decision-tripwires": "Use calculate_break_even or calculate_cannibalization to find the break point. Use register_assumption for a belief the plan relies on and record_assumption_evidence for a reading. Use assumption_dependencies to find other decisions that share a failed belief.",
    "surprise-review": "Use score_forecasts only for chances recorded before the outcome, and leave out open and void ones. Use get_record for the original prediction, record_decision_outcome for the result and record_assumption_evidence for a belief the surprise contradicts.",
    "discovery-workbench": "Use search_decisions, list_reviews_due and get_record for history. Check find_similar_decisions for tag matches. Use record_decision_outcome for a review and record_assumption_evidence for a belief. Keep unresolved items scheduled. Use export_records page by page or delete_record for one exact record only on request. Journal entries are separate from register snapshots.",
}
SERVER_FILES = (
    "pyproject.toml",
    "uv.lock",
    "Dockerfile",
    ".dockerignore",
    "README.md",
    "decision_mcp/__init__.py",
    "decision_mcp/app.py",
    "decision_mcp/__main__.py",
    "decision_mcp/calculations.py",
    "decision_mcp/memory.py",
)
WORKBENCH = "skills/discovery-workbench/"
NO_FILES = "Do not fetch software or claim automated validation or file creation.\n\n"
FENCE = re.compile(r"```json\n(.*?)\n```", re.DOTALL)
# Text editions replace each local script step with the same work shown in chat.
CHAT_STEPS = {
    "discovery-workbench": (
        "3. For requested file output",
        "4. Lead with",
        "3. Show a dated review in chat with ID, question, status, evidence, decision, owner and next review. "
        "Sort by due date, including closed follow-ups. On request include the complete JSON snapshot for private reuse. "
        "Check dates, capacity and history against the supplied snapshot. Do not fetch software or claim automated validation or file creation.\n\n",
    ),
    "blind-spot-census": (
        "6. For requested file output",
        "7. **Recommend.**",
        "6. Show the areas, the matching table and each step of the arithmetic in chat. "
        "On request include the complete JSON in the census format from this skill's references folder for private reuse. "
        + NO_FILES,
    ),
    "decision-tripwires": (
        "7. For requested file output",
        "8. **Finish with one line.**",
        "7. Show the tripwires, readings and arithmetic in chat. If an earlier snapshot is supplied, check that no level, "
        "break point or earlier reading changed. "
        "On request include the complete JSON in the plan format from this skill's references folder for private reuse. "
        + NO_FILES,
    ),
    "surprise-review": (
        "6. For requested file output",
        "7. **Change one thing.**",
        "6. Show the forecasts, surprises and each step of the arithmetic in chat. If an earlier snapshot is supplied, "
        "check that no recorded forecast changed and none was added with an earlier date. "
        "On request include the complete JSON in the review format from this skill's references folder for private reuse. "
        + NO_FILES,
    ),
}


def encoded(data):
    return (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode()


def field_table(text):
    """Show each JSON example as a table, because the directory review refuses edited text beside code blocks."""

    def rows(group, value):
        nested = []
        for key, item in value.items():
            if isinstance(item, list) and item and isinstance(item[0], dict):
                nested.append(
                    (f"each of `{key}`" + (f" in {group}" if group != "top level" else ""), item[0])
                )
                item = f"list of entries, see each of `{key}` below"
            else:
                item = f"`{json.dumps(item, ensure_ascii=False)}`"
            yield f"| {group} | `{key}` | {item} |"
        for name, entry in nested:
            yield from rows(name, entry)

    def table(match):
        lines = rows("top level", json.loads(match[1]))
        return "\n".join(["| Where | Key | Example value |", "|---|---|---|", *lines])

    return FENCE.sub(table, text)


def chat_files(files):
    result = {k: v for k, v in files.items() if k.endswith(".md") and k.startswith("skills/")}
    for name, (first, following, chat) in CHAT_STEPS.items():
        path = f"skills/{name}/SKILL.md"
        text = result[path].decode()
        start = text.index(first)
        result[path] = (text[:start] + chat + text[text.index(following, start) :]).encode()
    skill = WORKBENCH + "SKILL.md"
    result[skill] = (
        result[skill]
        .replace(b"create an offline review dashboard", b"show a dated review in chat")
        .replace(
            b"Check these judgments separately from file validation.",
            b"Verify each decision against its source.",
        )
    )
    reference = WORKBENCH + "references/register.md"
    result[reference] = result[reference].replace(
        b" Earlier renderers reject the extra field. The current renderer accepts older snapshots unchanged.",
        b"",
    )
    return {path: field_table(data.decode()).encode() for path, data in result.items()}


def connection(config):
    """Only reviewed public values can enter a client ZIP."""
    if config is None:
        return "http://127.0.0.1:8000/mcp", {"type": "none"}
    if set(config) not in ({"url"}, {"url", "authorizationUrl", "tokenUrl", "registrationUrl"}):
        raise ValueError("Expected a public URL and optionally all three OAuth endpoints")
    for value in config.values():
        parts = urlsplit(value)
        host = parts.hostname or ""
        if (
            not re.fullmatch(r"https://[a-z0-9.-]+/[A-Za-z0-9._~/-]*", value)
            or not re.fullmatch(r"(?:[a-z0-9][a-z0-9-]*\.)+[a-z]{2,}", host)
            or host.split(".")[-1]
            in ("test", "localhost", "example", "invalid", "internal", "local")
            or re.search(r"(^|\.)example\.(com|org|net)$", host)
        ):
            raise ValueError("Expected public HTTPS endpoints without credentials or placeholders")
    if urlsplit(config["url"]).path != "/mcp":
        raise ValueError("Server path must be /mcp")
    if len(config) == 1:
        return config["url"], {"type": "none"}
    return config["url"], {
        "type": "mixed",
        "client": {"mode": "dcr"},
        **{k: v for k, v in config.items() if k != "url"},
    }


def variants(root, files, config=None, preview=True):
    def read(path):
        file = root / path
        if file.resolve() != file or not file.is_file():
            raise ValueError(f"Unexpected source {path}")
        return file.read_bytes()

    codex = ".codex-plugin/plugin.json"
    claude = ".claude-plugin/plugin.json"
    manifest = json.loads(files[codex])
    chat = chat_files(files)
    pack = {**chat, "README.md": read("distributions/pack.md"), "LICENSE.md": files["LICENSE"]}
    directory = json.loads(files[claude])
    directory.update(
        displayName=manifest["interface"]["displayName"],
        documentationUrl=manifest["homepage"]
        + "/blob/codex/claude-directory-1.1.0/directory/pm-unknown-unknowns/README.md",
    )
    yield (
        "directory",
        {
            **chat,
            "README.md": read("distributions/directory.md"),
            ".claude-plugin/icon.png": files["assets/icon.png"],
            claude: encoded(directory),
            "LICENSE": files["LICENSE"],
        },
    )
    yield "skills", {**chat, "LICENSE": files["LICENSE"]}
    yield "agensi-free", pack
    yield "server", {"LICENSE": files["LICENSE"], **{k: read("server/" + k) for k in SERVER_FILES}}

    base = {
        k: v.replace(b"a local review register", b"a dated review in chat")
        if k.endswith(".yaml")
        else v
        for k, v in files.items()
        if k.endswith(".yaml") or k in ("assets/icon.png", "LICENSE")
    }
    manifest["interface"]["longDescription"] = (
        "Compare options, challenge assumptions and review the evidence in chat. Bring a dated snapshot to your next review."
    )
    yield "codex-skills", {**base, **chat, codex: encoded(manifest)}
    if config is None and not preview:
        return
    url, auth = connection(config)
    suffix = "-preview" if config is None else ""
    base[".mcp.json"] = encoded(
        {
            "mcpServers": {
                "decision_intelligence": {"url": url, "extensions": {"com.openai": {"auth": auth}}}
            }
        }
    )
    manifest["mcpServers"] = "./.mcp.json"
    private = auth["type"] == "mixed"
    description = "Calculate break-even, switching costs, overlap and experiment bounds."
    if private:
        description += " Sign in to save decisions and revisit shared assumptions."
    manifest["description"] = description
    manifest["interface"]["longDescription"] = description
    tools = copy.deepcopy(manifest)
    tools.pop("skills")
    tools["name"] = "pm-decision-tools"
    tools["interface"].update(
        displayName="PM Decision Tools",
        shortDescription="Test product assumptions",
        capabilities=["Calculate decision thresholds", "Bound experiment outcomes"],
        defaultPrompt=[
            "How many new orders cover 900 in fixed costs with 12 contribution per order?"
        ],
    )
    yield (
        "mcp-only" + suffix,
        {**{k: v for k, v in base.items() if not k.endswith(".yaml")}, codex: encoded(tools)},
    )
    instructions = read("distributions/connected.md").decode()
    if not private:
        instructions = (
            instructions.split("For private history")[0]
            + "Only anonymous calculations are available. Keep all reviews in chat.\n"
        )
    for skill, guide in TOOLS.items():
        if not private:
            guide = {
                "product-decision": guide.split(" Use record_decision")[0],
                "discovery-workbench": "Use evaluate_experiment only for comparable groups with complete guardrails.",
            }.get(skill, guide.split(". ")[0] + ".")
        chat[f"skills/{skill}/SKILL.md"] += ("\n" + instructions + "\n" + guide + "\n").encode()
    yield "codex-connected" + suffix, {**base, **chat, codex: encoded(manifest)}
