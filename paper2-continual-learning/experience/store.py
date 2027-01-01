"""Persistent Experience Store (SQLite, standard library only).

An experience is one request with its first tool call, every retry, and all evidence about whether the correction is right.
Three kinds of evidence are kept in separate tables and never overwrite each other:
  checks    automated decisions (append-only)
  feedback  human decisions     (append-only; a reviewer name is required; "simulated" reviewers are marked and never count as human)
  events    every status change with its reason
Status: unverified -> auto_verified -> human_verified, or rejected. Rules (see `derive`) set it; there is no way to write it directly.
Hidden benchmark labels are not stored here.
"""
import datetime
import hashlib
import json
import sqlite3
from pathlib import Path

VERSION = 1
STATUS = ("unverified", "auto_verified", "human_verified", "rejected")
FEEDBACK = ("positive", "negative", "partial", "uncertain", "not_reviewed")
FAILURES = ("execution_error", "checker_rejected", "user_reported")
SPLITS_TRAINABLE = ("fresh", "collect")

DDL = """
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS experience (
  id TEXT PRIMARY KEY, content_hash TEXT NOT NULL UNIQUE, request_hash TEXT NOT NULL,
  request TEXT NOT NULL, candidate_tools TEXT NOT NULL, tool_schema_version TEXT NOT NULL,
  initial_tool TEXT, initial_parameters TEXT, initial_result TEXT NOT NULL,
  failure_evidence TEXT NOT NULL, failure_type TEXT, diagnosis TEXT,
  retry_history TEXT NOT NULL, corrected_tool TEXT, corrected_parameters TEXT, corrected_result TEXT,
  model_version TEXT NOT NULL, provenance TEXT NOT NULL, created_at TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'unverified' CHECK (status IN ('unverified','auto_verified','human_verified','rejected')),
  human_status TEXT NOT NULL DEFAULT 'not_reviewed' CHECK (human_status IN ('positive','negative','partial','uncertain','not_reviewed')),
  revision INTEGER NOT NULL DEFAULT 1);
CREATE INDEX IF NOT EXISTS by_request ON experience(request_hash);
CREATE INDEX IF NOT EXISTS by_status ON experience(status);
CREATE TABLE IF NOT EXISTS checks (n INTEGER PRIMARY KEY, id TEXT NOT NULL REFERENCES experience(id), rule TEXT NOT NULL, checker TEXT NOT NULL,
  accepted INTEGER NOT NULL, evidence TEXT NOT NULL, at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS feedback (n INTEGER PRIMARY KEY, id TEXT NOT NULL REFERENCES experience(id), reviewer TEXT NOT NULL, simulated INTEGER NOT NULL,
  verdict TEXT NOT NULL CHECK (verdict IN ('positive','negative','partial','uncertain')), corrected_tool TEXT, corrected_parameters TEXT,
  corrected_diagnosis TEXT, final_outcome TEXT, comment TEXT, at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS events (n INTEGER PRIMARY KEY, id TEXT NOT NULL, from_status TEXT, to_status TEXT NOT NULL, reason TEXT NOT NULL, at TEXT NOT NULL);
CREATE TRIGGER IF NOT EXISTS checks_keep BEFORE UPDATE ON checks BEGIN SELECT RAISE(ABORT, 'checks are append-only'); END;
CREATE TRIGGER IF NOT EXISTS checks_nodel BEFORE DELETE ON checks BEGIN SELECT RAISE(ABORT, 'checks are append-only'); END;
CREATE TRIGGER IF NOT EXISTS feedback_keep BEFORE UPDATE ON feedback BEGIN SELECT RAISE(ABORT, 'feedback is append-only'); END;
CREATE TRIGGER IF NOT EXISTS feedback_nodel BEFORE DELETE ON feedback BEGIN SELECT RAISE(ABORT, 'feedback is append-only'); END;
"""


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def canon(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False)


def sha(x, n=16):
    return hashlib.sha256(canon(x).encode()).hexdigest()[:n]


class Store:
    def __init__(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.executescript(DDL)
        v = self.db.execute("SELECT value FROM meta WHERE key='schema_version'").fetchone()
        if v is None:
            self.db.execute("INSERT INTO meta VALUES ('schema_version', ?)", (str(VERSION),))
            self.db.commit()
        elif int(v[0]) != VERSION:
            raise RuntimeError(f"store has schema version {v[0]}, this code needs {VERSION}")

    # ------------------------------------------------------------ writing
    def add(self, e):
        """-> (id, created). The same request, tools, calls and model give the same id; a repeat is not stored twice."""
        for k in ("request", "candidate_tools", "initial", "failure_evidence", "retries", "model_version", "provenance"):
            if k not in e:
                raise ValueError(f"missing field: {k}")
        if e["failure_evidence"] not in FAILURES:
            raise ValueError("unknown failure evidence")
        if "audit" in canon(e) or "gold" in canon(e["provenance"]):
            raise ValueError("hidden labels must not enter the store")
        tools = sorted(e["candidate_tools"], key=lambda t: t["function"]["name"])
        last = e["retries"][-1] if e["retries"] else None
        h = sha([e["request"], [t["function"]["name"] for t in e["candidate_tools"]], e["initial"]["call"], [r["call"] for r in e["retries"]], e["model_version"]], 64)
        i = "exp_" + h[:16]
        if self.db.execute("SELECT 1 FROM experience WHERE id=?", (i,)).fetchone():
            return i, False
        c0, c1 = e["initial"]["call"], last and last["call"]
        self.db.execute("INSERT INTO experience (id,content_hash,request_hash,request,candidate_tools,tool_schema_version,initial_tool,initial_parameters,initial_result,failure_evidence,"
                        "failure_type,diagnosis,retry_history,corrected_tool,corrected_parameters,corrected_result,model_version,provenance,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        (i, h, sha(str(e["request"]).strip().lower()), e["request"], canon(e["candidate_tools"]), sha(tools), c0 and c0["name"], c0 and canon(c0["arguments"]), canon(e["initial"]["result"]),
                         e["failure_evidence"], e.get("failure_type"), e.get("diagnosis"), canon(e["retries"]), c1 and c1["name"], c1 and canon(c1["arguments"]), last and canon(last["result"]),
                         e["model_version"], canon(e["provenance"]), e.get("created_at") or now()))
        self._event(i, None, "unverified", "stored")
        self.db.commit()
        return i, True

    def add_check(self, i, rule, checker, accepted, evidence):
        self._need(i)
        self.db.execute("INSERT INTO checks (id,rule,checker,accepted,evidence,at) VALUES (?,?,?,?,?,?)", (i, rule, checker, int(bool(accepted)), canon(evidence), now()))
        self._update(i, f"check {rule} by {checker}: {'accepted' if accepted else 'not accepted'}")

    def add_feedback(self, i, reviewer, verdict, *, simulated=False, tool=None, parameters=None, diagnosis=None, outcome=None, comment=None):
        self._need(i)
        if not reviewer or not reviewer.strip():
            raise ValueError("a reviewer name is required")
        if verdict not in FEEDBACK[:-1]:
            raise ValueError("verdict must be positive, negative, partial or uncertain")
        if parameters is not None and not isinstance(parameters, dict):
            raise ValueError("corrected parameters must be an object")
        self.db.execute("INSERT INTO feedback (id,reviewer,simulated,verdict,corrected_tool,corrected_parameters,corrected_diagnosis,final_outcome,comment,at) VALUES (?,?,?,?,?,?,?,?,?,?)",
                        (i, reviewer.strip(), int(simulated), verdict, tool, None if parameters is None else canon(parameters), diagnosis, outcome, comment, now()))
        self._update(i, f"{'simulated' if simulated else 'human'} feedback: {verdict}")

    # ------------------------------------------------------------ status
    def derive(self, i):
        """Human verdicts outrank automated checks; the newest human verdict counts. Simulated reviewers never change a status."""
        h = self.db.execute("SELECT verdict FROM feedback WHERE id=? AND simulated=0 ORDER BY n DESC LIMIT 1", (i,)).fetchone()
        if h:
            v = h["verdict"]
            return {"positive": "human_verified", "negative": "rejected"}.get(v, "unverified"), v
        rules = self.db.execute("SELECT accepted FROM checks WHERE id=? AND n IN (SELECT MAX(n) FROM checks WHERE id=? GROUP BY rule)", (i, i)).fetchall()
        return ("auto_verified" if rules and all(r["accepted"] for r in rules) else "unverified"), "not_reviewed"

    def _update(self, i, why):
        old = self.db.execute("SELECT status, human_status FROM experience WHERE id=?", (i,)).fetchone()
        s, h = self.derive(i)
        if (s, h) != tuple(old):
            self.db.execute("UPDATE experience SET status=?, human_status=?, revision=revision+1 WHERE id=?", (s, h, i))
            if s != old["status"]:
                self._event(i, old["status"], s, why)
        self.db.commit()

    def _event(self, i, a, b, why):
        self.db.execute("INSERT INTO events (id,from_status,to_status,reason,at) VALUES (?,?,?,?,?)", (i, a, b, why, now()))

    def _need(self, i):
        if not self.db.execute("SELECT 1 FROM experience WHERE id=?", (i,)).fetchone():
            raise KeyError(i)

    # ------------------------------------------------------------ reading
    def get(self, i):
        self._need(i)
        r = dict(self.db.execute("SELECT * FROM experience WHERE id=?", (i,)).fetchone())
        for k in ("candidate_tools", "initial_parameters", "initial_result", "retry_history", "corrected_parameters", "corrected_result", "provenance"):
            r[k] = json.loads(r[k]) if r[k] else None
        r["checks"] = [{**dict(c), "evidence": json.loads(c["evidence"])} for c in self.db.execute("SELECT * FROM checks WHERE id=? ORDER BY n", (i,))]
        r["feedback"] = [dict(c) for c in self.db.execute("SELECT * FROM feedback WHERE id=? ORDER BY n", (i,))]
        return r

    def ids(self, status=None):
        q = "SELECT id FROM experience" + (" WHERE status=?" if status else "") + " ORDER BY id"
        return [r[0] for r in self.db.execute(q, (status,) if status else ())]

    def counts(self):
        c = {s: 0 for s in STATUS}
        c.update({r[0]: r[1] for r in self.db.execute("SELECT status, COUNT(*) FROM experience GROUP BY status")})
        return c

    def final_call(self, e):
        """The correction to learn from: a human's corrected call if there is one, else the agent's."""
        f = next((f for f in reversed(e["feedback"]) if not f["simulated"]), None)
        if f and f["verdict"] == "positive" and (f["corrected_tool"] or f["corrected_parameters"]):
            return {"name": f["corrected_tool"] or e["corrected_tool"], "arguments": json.loads(f["corrected_parameters"]) if f["corrected_parameters"] else e["corrected_parameters"]}
        return None if e["corrected_tool"] is None else {"name": e["corrected_tool"], "arguments": e["corrected_parameters"]}

    def training_rows(self, trust=("human_verified",)):
        """SFT and preference rows from trusted experiences only. `auto_verified` must be asked for by name; unverified and rejected are refused."""
        if set(trust) - {"human_verified", "auto_verified"}:
            raise ValueError("only verified experiences can become training rows")
        sft, pref = [], []
        for s in trust:
            for i in self.ids(s):
                e = self.get(i)
                if e["provenance"].get("split") not in SPLITS_TRAINABLE:
                    continue
                good = self.final_call(e)
                base = {"id": i, "trust": s, "request": e["request"], "tools": e["candidate_tools"]}
                sft.append({**base, "target": good})
                bad = None if e["initial_tool"] is None else {"name": e["initial_tool"], "arguments": e["initial_parameters"]}
                outage = str(e["initial_result"].get("error") or "").startswith(("TEMPORARY_UNAVAILABLE", "TIMEOUT", "PERMANENT_FAILURE"))
                if bad != good and not outage:
                    pref.append({**base, "chosen": good, "rejected": bad})
        return sft, pref

    def similar(self, request, k=3, trust=("human_verified", "auto_verified"), exclude_split=()):
        """Word-overlap search over trusted experiences; a placeholder for semantic retrieval."""
        q = set(request.lower().split())
        out = []
        for s in trust:
            for i in self.ids(s):
                r = self.db.execute("SELECT request, provenance FROM experience WHERE id=?", (i,)).fetchone()
                if json.loads(r["provenance"]).get("split") in exclude_split:
                    continue
                w = set(r["request"].lower().split())
                out.append((len(q & w) / max(1, len(q | w)), i))
        return sorted(out, key=lambda x: (-x[0], x[1]))[:k]
