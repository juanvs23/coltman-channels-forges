"""studio store — durable run state, without a network or a model call.

Usage:
    python3 tools/store.py init
    python3 tools/store.py runs
    python3 tools/store.py show <run>
    python3 tools/store.py log <run> --stage <stage> [--channel <channel>]
        [--regime <regime>] [--status <status>] [--kind <kind> --path <path>]
        [--sha256 <digest>] [--claim <json>] [--gap <text>]
        [--tool-call <json>]
    python3 tools/store.py claims <run>
    python3 tools/store.py gaps <run>

A new run needs --channel and --regime. An existing run keeps both unless they
are repeated unchanged. --status is the RUN status, not a taste decision:
`running` clears finished_at; any other supplied status stamps it. An artifact
is committed only when its file exists and its SHA-256 is known. --sha256 is an
optional integrity assertion; the store always computes the digest itself.

--claim takes a JSON object with text and optional source_id, quote, locator
and status. --tool-call takes socket, entry, started_at, finished_at, outcome
and latency_ms. Both may be repeated. --gap may also be repeated. One log call
is one transaction: every record succeeds, or none does.

The database is .store/studio.db. It is runtime state, not evidence. The
artifacts table admits one committed artifact per run and stage; a duplicate
stage is refused so a resume cannot silently render it twice.

Exit codes: 0 success · 1 a storage or file failure · 2 usage or a refusal.
Unknown verbs are refused by name, never guessed.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / ".store"
DATABASE = STORE / "studio.db"
VERBS = ("init", "runs", "show", "log", "claims", "gaps")

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    id          TEXT PRIMARY KEY,
    channel     TEXT NOT NULL,
    regime      TEXT NOT NULL,
    started_at  TEXT NOT NULL,
    finished_at TEXT,
    status      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS artifacts (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id     TEXT NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
    stage      TEXT NOT NULL,
    kind       TEXT NOT NULL,
    path       TEXT NOT NULL,
    sha256     TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(run_id, stage)
);

CREATE TABLE IF NOT EXISTS claims (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id    TEXT NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
    text      TEXT NOT NULL,
    source_id TEXT,
    quote     TEXT,
    locator   TEXT,
    status    TEXT
);

CREATE TABLE IF NOT EXISTS gaps (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
    text   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tool_calls (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id      TEXT NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
    socket      TEXT NOT NULL,
    entry       TEXT NOT NULL,
    started_at  TEXT NOT NULL,
    finished_at TEXT,
    outcome     TEXT NOT NULL,
    latency_ms  INTEGER NOT NULL
);
"""


class Refusal(Exception):
    """A named refusal, distinct from an operational storage failure."""


class StoreParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        self.exit(2, f"refused: {message}\n")


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace(
        "+00:00", "Z"
    )


def connect() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def existing_connection() -> sqlite3.Connection:
    if not DATABASE.is_file():
        raise Refusal("the store is not initialized — run `store.py init` first")
    return connect()


def initialise(connection: sqlite3.Connection) -> None:
    with connection:
        connection.executescript(SCHEMA)


def require_run(connection: sqlite3.Connection, run_id: str) -> sqlite3.Row:
    row = connection.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
    if row is None:
        raise Refusal(f"no run named {run_id!r} — check the id, do not guess")
    return row


def rows(connection: sqlite3.Connection, sql: str, run_id: str) -> list[dict]:
    return [
        dict(row)
        for row in connection.execute(sql, (run_id,)).fetchall()
    ]


def print_json(value: object) -> None:
    print(json.dumps(value, indent=2, ensure_ascii=False))


def artifact_digest(path_value: str, asserted: str | None) -> tuple[str, str]:
    path = Path(path_value)
    disk_path = path if path.is_absolute() else ROOT / path
    if not disk_path.is_file():
        raise Refusal(f"artifact {path_value!r} is not a readable file")
    digest = hashlib.sha256()
    with disk_path.open("rb") as artifact:
        for block in iter(lambda: artifact.read(1024 * 1024), b""):
            digest.update(block)
    observed = digest.hexdigest()
    if asserted is not None:
        normalised = asserted.lower()
        if len(normalised) != 64 or any(
            character not in "0123456789abcdef" for character in normalised
        ):
            raise Refusal("--sha256 must be exactly 64 hexadecimal characters")
        if normalised != observed:
            raise Refusal(
                f"artifact {path_value!r} hashes to {observed}, not {normalised}"
            )
    try:
        recorded = disk_path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        recorded = disk_path.resolve().as_posix()
    return recorded, observed


def json_object(value: str, option: str) -> dict:
    try:
        decoded = json.loads(value)
    except json.JSONDecodeError as broken:
        raise Refusal(f"{option} is not valid JSON: {broken.msg}") from broken
    if not isinstance(decoded, dict):
        raise Refusal(f"{option} must be a JSON object")
    return decoded


def claim_record(value: str) -> tuple:
    claim = json_object(value, "--claim")
    allowed = {"text", "source_id", "quote", "locator", "status"}
    unknown = sorted(set(claim) - allowed)
    if unknown:
        raise Refusal(f"--claim has no field named {unknown[0]!r}")
    if not isinstance(claim.get("text"), str) or not claim["text"].strip():
        raise Refusal("--claim needs a non-empty text field")
    return tuple(claim.get(field) for field in
                 ("text", "source_id", "quote", "locator", "status"))


def tool_call_record(value: str) -> tuple:
    call = json_object(value, "--tool-call")
    fields = ("socket", "entry", "started_at", "finished_at", "outcome", "latency_ms")
    unknown = sorted(set(call) - set(fields))
    if unknown:
        raise Refusal(f"--tool-call has no field named {unknown[0]!r}")
    missing = [field for field in fields if field not in call]
    if missing:
        raise Refusal(f"--tool-call needs the missing field {missing[0]!r}")
    for field in ("socket", "entry", "started_at", "outcome"):
        if not isinstance(call[field], str) or not call[field].strip():
            raise Refusal(f"--tool-call field {field!r} must be non-empty text")
    latency = call["latency_ms"]
    if isinstance(latency, bool) or not isinstance(latency, int) or latency < 0:
        raise Refusal("--tool-call field 'latency_ms' must be a non-negative integer")
    return tuple(call[field] for field in fields)


def command_init(_: argparse.Namespace) -> int:
    STORE.mkdir(parents=True, exist_ok=True)
    connection = connect()
    try:
        initialise(connection)
    finally:
        connection.close()
    print("OK .store/studio.db — schema ready")
    return 0


def command_runs(_: argparse.Namespace) -> int:
    connection = existing_connection()
    try:
        result = [
            dict(row)
            for row in connection.execute(
                "SELECT * FROM runs ORDER BY started_at, id"
            ).fetchall()
        ]
    finally:
        connection.close()
    print_json(result)
    return 0


def command_show(args: argparse.Namespace) -> int:
    connection = existing_connection()
    try:
        run = dict(require_run(connection, args.run))
        result = {
            "run": run,
            "artifacts": rows(
                connection,
                "SELECT * FROM artifacts WHERE run_id = ? ORDER BY id",
                args.run,
            ),
            "gaps": rows(
                connection, "SELECT * FROM gaps WHERE run_id = ? ORDER BY id", args.run
            ),
            "tool_calls": rows(
                connection,
                "SELECT * FROM tool_calls WHERE run_id = ? ORDER BY id",
                args.run,
            ),
        }
    finally:
        connection.close()
    print_json(result)
    return 0


def command_log(args: argparse.Namespace) -> int:
    if bool(args.kind) != bool(args.path):
        raise Refusal("an artifact needs both --kind and --path")
    if args.sha256 and not args.path:
        raise Refusal("--sha256 belongs to an artifact — add --kind and --path")
    if not any((args.status, args.path, args.claim, args.gap, args.tool_call)):
        raise Refusal("log needs a status, an artifact, a claim, a gap or a tool call")

    artifact = artifact_digest(args.path, args.sha256) if args.path else None
    claims = [claim_record(value) for value in args.claim]
    tool_calls = [tool_call_record(value) for value in args.tool_call]
    for gap in args.gap:
        if not gap.strip():
            raise Refusal("--gap needs non-empty text")

    connection = existing_connection()
    try:
        with connection:
            current = connection.execute(
                "SELECT * FROM runs WHERE id = ?", (args.run,)
            ).fetchone()
            if current is None:
                if not args.channel or not args.regime:
                    raise Refusal("a new run needs both --channel and --regime")
                status = args.status or "running"
                connection.execute(
                    "INSERT INTO runs VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        args.run,
                        args.channel,
                        args.regime,
                        now(),
                        None if status == "running" else now(),
                        status,
                    ),
                )
            else:
                for field, supplied in (
                    ("channel", args.channel),
                    ("regime", args.regime),
                ):
                    if supplied is not None and supplied != current[field]:
                        raise Refusal(
                            f"run {args.run!r} already has {field} "
                            f"{current[field]!r}, not {supplied!r}"
                        )
                if args.status is not None:
                    connection.execute(
                        "UPDATE runs SET status = ?, finished_at = ? WHERE id = ?",
                        (
                            args.status,
                            None if args.status == "running" else now(),
                            args.run,
                        ),
                    )

            if artifact is not None:
                try:
                    connection.execute(
                        "INSERT INTO artifacts "
                        "(run_id, stage, kind, path, sha256, created_at) "
                        "VALUES (?, ?, ?, ?, ?, ?)",
                        (args.run, args.stage, args.kind, *artifact, now()),
                    )
                except sqlite3.IntegrityError as duplicate:
                    raise Refusal(
                        f"stage {args.stage!r} is already committed for run "
                        f"{args.run!r} — resume must not render it again"
                    ) from duplicate

            connection.executemany(
                "INSERT INTO claims "
                "(run_id, text, source_id, quote, locator, status) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                [(args.run, *claim) for claim in claims],
            )
            connection.executemany(
                "INSERT INTO gaps (run_id, text) VALUES (?, ?)",
                [(args.run, gap) for gap in args.gap],
            )
            connection.executemany(
                "INSERT INTO tool_calls "
                "(run_id, socket, entry, started_at, finished_at, outcome, latency_ms) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                [(args.run, *call) for call in tool_calls],
            )
            status = connection.execute(
                "SELECT status FROM runs WHERE id = ?", (args.run,)
            ).fetchone()[0]
    finally:
        connection.close()

    print_json({
        "run": args.run,
        "stage": args.stage,
        "status": status,
        "artifact_committed": artifact is not None,
        "artifact_sha256": artifact[1] if artifact else None,
        "claims_logged": len(claims),
        "gaps_logged": len(args.gap),
        "tool_calls_logged": len(tool_calls),
    })
    return 0


def command_claims(args: argparse.Namespace) -> int:
    connection = existing_connection()
    try:
        require_run(connection, args.run)
        result = rows(
            connection, "SELECT * FROM claims WHERE run_id = ? ORDER BY id", args.run
        )
    finally:
        connection.close()
    print_json(result)
    return 0


def command_gaps(args: argparse.Namespace) -> int:
    connection = existing_connection()
    try:
        require_run(connection, args.run)
        result = rows(
            connection, "SELECT * FROM gaps WHERE run_id = ? ORDER BY id", args.run
        )
    finally:
        connection.close()
    print_json(result)
    return 0


def parser() -> StoreParser:
    result = StoreParser(
        description=(
            "Persist studio runs in .store/studio.db. Verbs: " + ", ".join(VERBS)
        )
    )
    subparsers = result.add_subparsers(dest="verb", required=True)
    subparsers.add_parser("init", help="create the database schema idempotently")
    subparsers.add_parser("runs", help="list every run")

    for verb, help_text in (
        ("show", "show one run, its artifacts, gaps and tool calls"),
        ("claims", "list one run's claims"),
        ("gaps", "list one run's gaps"),
    ):
        child = subparsers.add_parser(verb, help=help_text)
        child.add_argument("run")

    log = subparsers.add_parser("log", help="record one stage outcome atomically")
    log.add_argument("run")
    log.add_argument("--channel")
    log.add_argument("--regime")
    log.add_argument("--stage", required=True)
    log.add_argument("--status")
    log.add_argument("--kind")
    log.add_argument("--path")
    log.add_argument("--sha256")
    log.add_argument("--claim", action="append", default=[])
    log.add_argument("--gap", action="append", default=[])
    log.add_argument("--tool-call", action="append", default=[])
    return result


def main(argv: list[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments and not arguments[0].startswith("-") and arguments[0] not in VERBS:
        print(
            f"refused: no verb named {arguments[0]!r} — check the name, do not guess\n"
            "verbs: " + ", ".join(VERBS),
            file=sys.stderr,
        )
        return 2
    args = parser().parse_args(arguments)
    handlers = {
        "init": command_init,
        "runs": command_runs,
        "show": command_show,
        "log": command_log,
        "claims": command_claims,
        "gaps": command_gaps,
    }
    try:
        return handlers[args.verb](args)
    except Refusal as refused:
        print(f"refused: {refused}", file=sys.stderr)
        return 2
    except (OSError, sqlite3.Error) as failed:
        print(f"store failed: {failed}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
