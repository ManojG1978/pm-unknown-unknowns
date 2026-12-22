# PM Decision Tools

Run eight stateless product calculations on your own computer. No account, hosting subscription or model key required. Use Python 3.13 with `uv`. From this folder run

```sh
uv sync --locked --no-dev
uv run --locked --no-dev python -m decision_mcp
```

Check `curl http://127.0.0.1:8000/health`. Connect a Streamable HTTP client at `http://127.0.0.1:8000/mcp` or use the matching preview plugin. Keep the process running during use. Stop with Ctrl+C. Other local processes can call this endpoint. No journal exists in this mode.

## Try a real decision with fictional numbers

| Tool | Supply | Expected interpretation |
|---|---|---|
| calculate_break_even | fixed_cost 950, revenue_per_unit 30, variable_cost_per_unit 18 | 80 additional orders cover the cost. Zero or negative margin has no positive contribution. |
| compare_scenarios | unit orders, window week, scenarios named A and B with eligible 500 and 200, lift_points 12 and 20 | 60 versus 40 incremental orders. Check comparable cost and reach. |
| analyze_sensitivity | eligible 500, low_points 8, high_points 12, alternative_incremental 55 | 40–60. The estimate ties at 11 points. |
| calculate_cannibalization | current_new 100, proposed_new 140, current_price 50, proposed_price 40, existing_switching 80 | New buyers add 600. Switches cost 800. Gross revenue falls 200. |
| bound_overlap | population 100, count_a 70, count_b 65 | Between 35 and 65 people appear in both groups. |
| evaluate_experiment | Each arm assigned 1000. Control has 100 successes, 15 missing_outcomes and 2 guardrail_events. Treatment has 125, 5 and 5. minimum_lift_points 2, max_extra_events_per_1000 2 | Lift could be 1–3 points. The rule is inconclusive and the guardrail fails. |
| estimate_unseen | separate_sources 5, people 4, named_once 6, named_twice 2, named_more 3, same_ground true | About 4 concerns still unnamed. Pool all AI passes into one source first. With two sources it gives a reason and no number. |
| score_forecasts | Chances 75, 80, 60, 70 and 90 where only the first and fourth happened, recorded_before_outcome true | Brier score 0.3925. The team expected 3.75 of five and two happened. Five are too few to judge calibration. |

All amounts share one period and currency. Use absolute percentage points. Compare the same eligible population definition, outcome and follow-up window. Success counts exclude missing outcomes. Guardrail events can recur and must cover every assigned unit. Bounds make no statistical significance claim. The last two tools use the same arithmetic as the local scripts, and both are tested against [one set of answers](https://github.com/ManojG1978/pm-unknown-unknowns/blob/main/server/tests/vectors.json).

## Private process without hosting

On a personal POSIX account, run the server over standard input and output. The client starts its own process with no network listener. From the extracted server directory, install dependencies and register the command once.

```sh
uv sync --locked --no-dev
codex mcp add pm-decisions -- uv run --directory "$PWD" --locked --no-dev python -m decision_mcp --stdio --local-journal
```

Use a fresh session. Omit `--local-journal` for calculators alone. To disconnect, run `codex mcp remove pm-decisions`. This command leaves the journal in place.

With the flag, all 19 tools are available to the client without OAuth. Only use trusted clients. Every session and program running as that OS user can potentially access these records. The client may send results to its model provider. Never publish the process through a network bridge or share a login.

On first start the process creates an owner-only database at `~/.local/share/pm-decision-mcp/journal.sqlite` and a separate random key at `~/.config/pm-decision-mcp/journal.key`. Protect both. Do not sync them together. Losing the key makes records unreadable. Local retention is 365 days. Use the export and deletion tools below. To retire a local journal entirely, stop clients after any private export and remove both files and any backups you control. Never replace the key while retaining a database.

## Hosted private journal

Use a dedicated service account, a private persistent directory and one instance. Configure all four private settings together from your runtime secret store. Keep secrets out of builds, command arguments, chat and logs.

| Setting | Contract |
|---|---|
| PM_MCP_URL | Exact resource and token audience ending in /mcp. Public deployments require HTTPS. Default http://127.0.0.1:8000/mcp. |
| PM_ISSUER | Exact trusted HTTPS issuer with OAuth discovery and authorization code flow with PKCE. |
| PM_JWKS_URL | Fixed HTTPS signing key endpoint for that issuer. |
| PM_DATA_KEY | Base64 encoding of 32 random bytes. Protect independently from storage. Preserve across restarts. Loss makes records unrecoverable. |
| PM_DATABASE | Absolute path to a persistent SQLite file in an owner-only directory. |
| PM_RETENTION_DAYS | Optional 1–3650, default 365 from creation. Changes apply to new records. |
| PM_BIND and PORT | Internal listener, default 127.0.0.1 and 8000. Match the external origin in PM_MCP_URL. |

In HTTP journal mode the server is an OAuth resource server. Provision the issuer separately. Issue short-lived RS256 access tokens with iss, sub, aud, exp, iat and a space-separated scope claim. Use an audience dedicated to this resource. Keep subject IDs stable and unique. Never accept ID tokens for this audience. Use the protected resource metadata at `/.well-known/oauth-protected-resource/mcp`. Authenticate private calls with a bearer header. Anonymous calculations never need a token.

* `decisions:read` covers get_record, search_decisions, find_similar_decisions (shared tags), list_reviews_due, assumption_dependencies and export_records. Use next_after_id as after_id until null. Pause edits during export.
* `decisions:write` covers record_decision, register_assumption, record_assumption_evidence and record_decision_outcome. Ask for confirmation on the exact fields. Writes return a receipt. Read back before retrying any uncertain create.
* `decisions:delete` covers delete_record. Specify the exact ID and current revision. Deletion leaves other records and their historical references in place.

Use tools/list for schemas. For each change confirm the redacted payload with the user before setting confirmed to true. The server validates the flag. The client must obtain consent. Re-read and reconfirm after a revision conflict. A pending outcome requires a next review. Keep a follow-up on closed decisions with unresolved harm. Original predictions stay intact. Contradiction counts include prior objections even after later evidence. Due dates are calendar dates supplied by the caller. No reminders are sent.

## Deployment checks

Build with `docker build -t pm-decisions .` or run the locked environment directly. The container runs as UID 10001. Mount private storage writable by that UID under /data for the optional journal. Terminate TLS at a trusted proxy, preserve Host, limit request size to 128 KiB, rate-limit requests and disable body, token and query logging. Expose only the proxy. Restrict outbound access to the key provider. Keep one writer deployment on local durable storage. Test the issuer, keys, account separation, backups, deletion and restore before accepting any user data.

The journal encrypts payloads with AES-256-GCM. Storage retains a pseudonymous owner hash, record ID and expiry in clear text. Limits are 500 live records per subject and 16 KiB per record including history. Expired records disappear from reads immediately and are purged on startup and hourly while running. Apply the same retention to backups. Rehearse key rotation by exporting, verifying and migrating in a protected environment before retiring any previous key. Publish the operator's contact, retention and deletion process before going live.
