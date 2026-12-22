import asyncio
import os
import socket
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import httpx
import jwt
import uvicorn
from cryptography.hazmat.primitives.asymmetric import rsa
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from decision_mcp.app import Auth, configured_app, create_app
from decision_mcp.calculations import PUBLIC
from decision_mcp.memory import DELETE, READ, WRITE, Journal

ISSUER = "https://issuer.invalid"
DECISION = {
    "confirmed": True,
    "question": "Which reminder?",
    "baseline": "None",
    "choice": "One reminder",
    "alternatives": "No reminder",
    "rationale": "Missed renewals",
    "evidence": "Aggregate report",
    "prediction": "20 renewals",
    "reversal_condition": "Complaints rise",
    "review_on": "2026-05-02",
    "tags": ["Renewal"],
}


class HTTP(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        cls.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    async def asyncSetUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "private.sqlite"
        self.db = Journal(self.path, os.urandom(32))
        self.auth = Auth(ISSUER, ISSUER + "/keys")
        # Only the provider key lookup is stubbed. Exercise signature and claim validation.
        self.auth.keys.get_signing_key_from_jwt = lambda token: SimpleNamespace(
            key=self.key.public_key()
        )
        sock = socket.socket()
        sock.bind(("127.0.0.1", 0))
        self.url = f"http://127.0.0.1:{sock.getsockname()[1]}/mcp"
        app = (
            create_app(self.url)
            if self._testMethodName == "test_anonymous"
            else create_app(self.url, self.auth, self.db)
        )
        self.server = uvicorn.Server(
            uvicorn.Config(app, log_level="error", access_log=False, ws="none")
        )
        self.task = asyncio.create_task(self.server.serve(sockets=[sock]))
        async with asyncio.timeout(10):
            while not self.server.started:
                await asyncio.sleep(0.01)
        self.client = httpx.AsyncClient(trust_env=False)
        self.addAsyncCleanup(self.client.aclose)

    async def asyncTearDown(self):
        self.server.should_exit = True
        await self.task

    def headers(self, **changes):
        now = int(time.time())
        claims = {
            "iss": ISSUER,
            "sub": "one",
            "aud": self.url,
            "iat": now,
            "exp": now + 300,
            "scope": "decisions:read decisions:write decisions:delete",
        }
        token = jwt.encode(claims | changes, self.key, algorithm="RS256")
        return {"Authorization": "Bearer " + token}

    async def rpc(self, name, arguments, headers=None, failed=False):
        result = await self.client.post(
            self.url,
            headers={
                "Accept": "application/json, text/event-stream",
                **(self.headers() if headers is None else headers),
            },
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {"name": name, "arguments": arguments},
            },
        )
        data = result.json()["result"]
        self.assertEqual(data.get("isError", False), failed, data)
        return data if failed else data["structuredContent"]

    async def discover(self):
        async with (
            streamable_http_client(self.url, http_client=self.client) as (read, write, _),
            ClientSession(read, write) as session,
        ):
            await session.initialize()
            tools = await session.list_tools()
            result = await session.call_tool(
                "calculate_break_even",
                {"fixed_cost": 10, "revenue_per_unit": "1.1", "variable_cost_per_unit": "0.2"},
            )
            self.assertEqual(result.structuredContent["units_to_cover_cost"], 12)
            return {t.name: t for t in tools.tools}

    async def test_anonymous(self):
        self.assertEqual(set(await self.discover()), set(PUBLIC))
        await self.rpc("record_decision", DECISION, {}, True)
        self.assertFalse(self.path.read_bytes().find(b"Which reminder") >= 0)

    async def test_access(self):
        tools = await self.discover()
        self.assertEqual(set(tools), set(PUBLIC | READ | WRITE | DELETE))
        self.assertTrue(tools["delete_record"].annotations.destructiveHint)
        self.assertEqual(
            tools["export_records"].meta["securitySchemes"][0]["scopes"], ["decisions:read"]
        )
        metadata = self.url.replace("/mcp", "/.well-known/oauth-protected-resource/mcp")
        self.assertEqual((await self.client.get(metadata)).json()["resource"], self.url)
        for headers in [
            {},
            {"Authorization": "Bearer invalid"},
            self.headers(aud="elsewhere"),
            self.headers(exp=1),
            self.headers(iss="https://other.invalid"),
            self.headers(scope="decisions:read"),
        ]:
            failed = await self.rpc("record_decision", DECISION, headers, True)
            self.assertIn(metadata, failed["_meta"]["mcp/www_authenticate"][0])
        for change in ({"confirmed": False}, {"confirmed": "true"}, {"owner": "other"}):
            await self.rpc("record_decision", DECISION | change, failed=True)
        self.assertFalse((await self.rpc("export_records", {}))["records"])
        invalid = await self.client.post(
            self.url,
            headers={"Origin": "https://other.invalid", "Content-Type": "application/json"},
        )
        self.assertEqual(invalid.status_code, 403)

    async def test_concurrent_owners_and_conflicting_writes(self):
        accounts = [self.headers(sub=str(n)) for n in range(4)]
        receipts = await asyncio.gather(
            *(self.rpc("record_decision", DECISION, h) for h in accounts)
        )
        pages = await asyncio.gather(*(self.rpc("export_records", {}, h) for h in accounts))
        for receipt, page in zip(receipts, pages, strict=True):
            self.assertEqual([receipt["id"]], [record["id"] for record in page["records"]])
        update = {
            "id": receipts[0]["id"],
            "revision": 1,
            "confirmed": True,
            "evidence": "Readout",
            "observation": "No change",
            "decision": "pending",
            "lesson": "Check reach",
            "next_review": "2026-06-01",
        }

        async def post():
            response = await self.client.post(
                self.url,
                headers={"Accept": "application/json, text/event-stream", **accounts[0]},
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {"name": "record_decision_outcome", "arguments": update},
                },
            )
            return response.json()["result"]["isError"]

        self.assertEqual(sorted(await asyncio.gather(post(), post())), [False, True])

    async def test_journal(self):
        first, other = [
            await self.rpc("record_decision", DECISION | {"choice": v}) for v in ("A", "B")
        ]
        self.assertNotIn("choice", first)
        rid = first["id"]
        assumption = await self.rpc(
            "register_assumption",
            {
                "confirmed": True,
                "belief": "Timing matters",
                "evidence": "Survey",
                "falsifier": "No change",
                "review_on": "2026-05-01",
                "decision_ids": [rid],
            },
        )
        change = {
            "confirmed": True,
            "id": assumption["id"],
            "revision": 1,
            "evidence": "Trial",
            "observation": "No lift",
            "assessment": "contradicts",
            "link_decision": other["id"],
        }
        await self.rpc("record_assumption_evidence", change)
        await self.rpc("record_assumption_evidence", change, failed=True)
        query = {"contradictions_only": True, "shared_only": True, "decision_id": rid}
        links = (await self.rpc("assumption_dependencies", query))["records"]
        self.assertEqual(set(links[0]["decision_ids"]), {rid, other["id"]})
        similar = await self.rpc("find_similar_decisions", {"id": rid})
        self.assertEqual(similar["matches"][0]["id"], other["id"])
        update = {
            "id": rid,
            "revision": 1,
            "confirmed": True,
            "evidence": "Report",
            "observation": "Three renewals",
            "decision": "changed",
            "lesson": "Try another time",
            "next_review": "2026-06-01",
        }
        await self.rpc("record_decision_outcome", update, failed=True)
        await self.rpc("record_decision_outcome", update | {"human_choice": "Suspend"})
        original = await self.rpc("get_record", {"id": rid})
        self.assertEqual(original["prediction"], DECISION["prediction"])
        self.assertEqual(original["history"][0]["human_choice"], "Suspend")
        for day, n in [("2026-05-02", 1), ("2026-06-01", 2)]:
            self.assertEqual(
                len((await self.rpc("list_reviews_due", {"as_of": day}))["records"]), n
            )
        self.assertEqual(
            len((await self.rpc("search_decisions", {"query": "three"}))["records"]), 1
        )
        page = await self.rpc("export_records", {})
        last = await self.rpc("export_records", {"after_id": page["next_after_id"]})
        self.assertEqual(len(last["records"]), 1)
        self.assertNotIn(b"Three renewals", self.path.read_bytes())
        stranger = self.headers(sub="two")
        for name, args in [
            ("export_records", {}),
            ("search_decisions", {"query": "three"}),
            ("assumption_dependencies", {}),
        ]:
            self.assertEqual((await self.rpc(name, args, stranger))["records"], [])
        await self.rpc("get_record", {"id": rid}, stranger, True)
        deletion = {"confirmed": True, "id": rid, "revision": 2}
        for headers in (stranger, self.headers(scope="decisions:write")):
            await self.rpc("delete_record", deletion, headers, True)
        await self.rpc("delete_record", deletion)
        await self.rpc("get_record", {"id": rid}, failed=True)
        self.assertEqual((await self.rpc("assumption_dependencies", query))["records"], [])
        with self.db.transaction("unused", True) as records:
            records.db.execute("UPDATE records SET expires='2000'")
        self.assertFalse((await self.rpc("export_records", {}))["records"])
        self.db.purge()
        with self.db.transaction("unused", False) as records:
            self.assertEqual(records.db.execute("SELECT count(*) FROM records").fetchone()[0], 0)


class Configuration(unittest.TestCase):
    def test_partial_fails_closed(self):
        with (
            patch.dict(os.environ, {"PM_ISSUER": ISSUER}, clear=True),
            self.assertRaises(ValueError),
        ):
            configured_app()
        with self.assertRaises(ValueError):
            create_app("http://example.com/mcp")


@unittest.skipUnless(os.name == "posix", "Local storage requires POSIX permissions")
class Local(unittest.IsolatedAsyncioTestCase):
    async def test_private_process_restart(self):
        import sys

        from mcp import StdioServerParameters
        from mcp.client.stdio import stdio_client

        with tempfile.TemporaryDirectory() as home:
            params = StdioServerParameters(
                command=sys.executable,
                args=["-B", "-m", "decision_mcp", "--stdio", "--local-journal"],
                env={"HOME": home},
            )
            for attempt in (1, 2):
                async with (
                    stdio_client(params) as (reader, writer),
                    ClientSession(reader, writer) as session,
                ):
                    await session.initialize()
                    self.assertEqual(len((await session.list_tools()).tools), 19)
                    if attempt == 1:
                        receipt = await session.call_tool("record_decision", DECISION)
                        rid = receipt.structuredContent["id"]
                    else:
                        item = await session.call_tool("get_record", {"id": rid})
                        self.assertEqual(item.structuredContent["question"], DECISION["question"])
            db = Path(home) / ".local/share/pm-decision-mcp/journal.sqlite"
            key = Path(home) / ".config/pm-decision-mcp/journal.key"
            for file in (db, key):
                self.assertEqual(file.stat().st_mode & 0o077, 0)
            self.assertNotIn(DECISION["question"].encode(), db.read_bytes())
            with self.assertRaises(ValueError):
                Journal(db, os.urandom(32))
            key.chmod(0o644)
            from decision_mcp.__main__ import local_journal

            with patch.dict(os.environ, {"HOME": home}), self.assertRaises(ValueError):
                local_journal()
