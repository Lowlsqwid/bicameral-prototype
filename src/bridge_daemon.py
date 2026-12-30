"""ERMM diagnostic bridge daemon, Phase 3.

Read-only status and evidence packets. Optional LM Studio watcher summary
through localhost only. No shell, no training launch. Writes only inside
<ermm>/bridge.

Usage:
    python bridge_daemon.py status --ermm C:\\Users\\Groog\\Documents\\ERMM
    python bridge_daemon.py process-inbox --ermm C:\\Users\\Groog\\Documents\\ERMM --watcher
    python bridge_daemon.py watch --ermm C:\\Users\\Groog\\Documents\\ERMM --interval 30 --watcher

Stop watch mode by creating bridge/STOP or closing the window.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.error
import urllib.request

VERSION = "0.3.0"
LM_STUDIO_BASE = os.environ.get("ERMM_LM_STUDIO_BASE", "http://127.0.0.1:1234/v1")
ALLOWED_KINDS = {"status", "eval_summary", "log_triage", "checkpoint_compare", "gpu_check"}
ALLOWED_SCOPES = {"ermm_process", "weights", "latest_eval", "gpu", "files", "history_count"}
TRACKED_FILES = [
    "sovereign_core_v3.py",
    "sovereign_weights_v3.pt",
    "sovereign_weights_v3.pt.bak",
    "ermm_coherency_eval.py",
    "sovereign_history.json",
]


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec="seconds")


def sha256_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def file_record(root: Path, name: str) -> dict:
    path = root / name
    if not path.exists():
        return {"name": name, "exists": False}
    stat = path.stat()
    return {
        "name": name,
        "exists": True,
        "size_bytes": stat.st_size,
        "mtime": dt.datetime.fromtimestamp(stat.st_mtime, dt.timezone.utc).astimezone().isoformat(timespec="seconds"),
        "sha256": sha256_file(path),
    }


def latest_eval(root: Path) -> dict | None:
    candidates = sorted(root.glob("ermm_eval_*.txt"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not candidates:
        return None
    path = candidates[0]
    return {
        "name": path.name,
        "size_bytes": path.stat().st_size,
        "mtime": dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc).astimezone().isoformat(timespec="seconds"),
        "sha256": sha256_file(path),
    }


def history_count(root: Path) -> int | None:
    path = root / "sovereign_history.json"
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if isinstance(data, list):
        return len(data)
    if isinstance(data, dict):
        return len(data)
    return None


def gpu_status() -> dict:
    result = {"name": None, "vram_total_mb": None, "vram_used_mb": None, "temp_c": None}
    try:
        proc = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=name,memory.total,memory.used,temperature.gpu",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=5,
            shell=False,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return result
    if proc.returncode != 0 or not proc.stdout.strip():
        return result
    first = proc.stdout.strip().splitlines()[0]
    parts = [p.strip() for p in first.split(",")]
    if len(parts) >= 4:
        result["name"] = parts[0]
        for key, value in zip(["vram_total_mb", "vram_used_mb", "temp_c"], parts[1:4]):
            try:
                result[key] = int(float(value))
            except ValueError:
                result[key] = None
    return result


def lm_studio_status() -> dict:
    result = {"server_reachable": False, "model_id": None}
    try:
        with urllib.request.urlopen(f"{LM_STUDIO_BASE}/models", timeout=1) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except (OSError, urllib.error.URLError, json.JSONDecodeError):
        return result
    result["server_reachable"] = True
    models = data.get("data") if isinstance(data, dict) else None
    if isinstance(models, list) and models and isinstance(models[0], dict):
        result["model_id"] = models[0].get("id")
    return result


def lm_watcher_finding(req: dict, status: dict) -> dict:
    """Ask local LM Studio model for structured finding. Untrusted output."""
    lm = status.get("lm_studio", {})
    if not lm.get("server_reachable"):
        return {"ok": False, "error": "LM Studio server unreachable", "model_id": None}
    model_id = os.environ.get("ERMM_LM_MODEL") or lm.get("model_id")
    if not model_id:
        return {"ok": False, "error": "No LM Studio model id reported", "model_id": None}
    evidence = {
        "request": req,
        "status": status,
        "evidence_ids": ["status.files", "status.latest_eval", "status.gpu", "status.lm_studio"],
    }
    prompt = (
        "You are a local diagnostic watcher beside ERMM. Answer JSON only with keys: "
        "claim, evidence_ids, confidence, suggested_next_check, uncertainties. "
        "Cite only these exact evidence_ids: status.files, status.latest_eval, status.gpu, status.lm_studio. "
        "Null means unknown or absent, never running or healthy. Process state is unknown in this packet. "
        "Summarise weights presence, latest eval, history count, GPU VRAM, LM Studio model. "
        "claim and suggested_next_check must be non-empty strings, confidence a number from 0 to 1, uncertainties a list of strings. "
        "Mark uncertainty. Never claim you ran commands. Never invent file contents. Evidence packet follows:\n"
        + json.dumps(evidence, separators=(",", ":"))[:24000]
    )
    payload = {
        "model": model_id,
        "messages": [
            {"role": "system", "content": "Return strict JSON only."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.1,
        "max_tokens": 700,
    }
    headers = {"Content-Type": "application/json"}
    token = os.environ.get("LM_API_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(
        f"{LM_STUDIO_BASE}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except (OSError, urllib.error.URLError, json.JSONDecodeError) as exc:
        return {"ok": False, "error": str(exc), "model_id": model_id}
    try:
        content = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        return {"ok": False, "error": "Unexpected LM Studio response shape", "model_id": model_id, "raw": data}
    finding = None
    parse_error = None
    try:
        finding = json.loads(content)
    except json.JSONDecodeError as exc:
        parse_error = str(exc)
    validation_errors = []
    if isinstance(finding, dict):
        allowed = {"status.files", "status.latest_eval", "status.gpu", "status.lm_studio"}
        cited = finding.get("evidence_ids")
        if not isinstance(cited, list) or not cited or any(item not in allowed for item in cited):
            validation_errors.append(f"evidence_ids must be non-empty subset of {sorted(allowed)}")
        for key in ["claim", "confidence", "suggested_next_check", "uncertainties"]:
            if key not in finding:
                validation_errors.append(f"missing key: {key}")
        if not isinstance(finding.get("claim"), str) or not finding["claim"].strip():
            validation_errors.append("claim must be non-empty string")
        if not isinstance(finding.get("suggested_next_check"), str) or not finding["suggested_next_check"].strip():
            validation_errors.append("suggested_next_check must be non-empty string")
        confidence = finding.get("confidence")
        if not isinstance(confidence, (int, float)) or isinstance(confidence, bool) or not 0 <= confidence <= 1:
            validation_errors.append("confidence must be number from 0 to 1")
        uncertainties = finding.get("uncertainties")
        if not isinstance(uncertainties, list) or any(not isinstance(item, str) for item in uncertainties):
            validation_errors.append("uncertainties must be list of strings")
    elif finding is not None:
        validation_errors.append("finding must be JSON object")
    return {
        "ok": finding is not None and not validation_errors,
        "model_id": model_id,
        "finding": finding,
        "raw_content": content if finding is None else None,
        "parse_error": parse_error,
        "validation_errors": validation_errors,
        "usage": data.get("usage"),
    }


def collect_status(root: Path, last_request_id: str | None = None) -> dict:
    return {
        "timestamp": now_iso(),
        "host": os.environ.get("COMPUTERNAME") or "unknown",
        "ermm": {
            "root": str(root),
            "process_running": None,
            "process_note": "Phase 1 does not inspect processes; Muse device process list is source.",
            "files": [file_record(root, name) for name in TRACKED_FILES],
            "latest_eval": latest_eval(root),
            "history_entries": history_count(root),
        },
        "gpu": gpu_status(),
        "lm_studio": lm_studio_status(),
        "bridge": {"version": VERSION, "mode": "read_only", "last_request_id": last_request_id},
    }


def bridge_dir(root: Path) -> Path:
    path = root / "bridge"
    (path / "evidence").mkdir(parents=True, exist_ok=True)
    (path / "logs").mkdir(parents=True, exist_ok=True)
    (path / "requests-archive").mkdir(parents=True, exist_ok=True)
    for name in ["inbox.jsonl", "outbox.jsonl"]:
        (path / name).touch(exist_ok=True)
    return path


def atomic_write_json(path: Path, data: dict) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def append_jsonl(path: Path, data: dict) -> None:
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(data, separators=(",", ":")) + "\n")


def validate_request(req: dict) -> list[str]:
    errors = []
    if req.get("kind") not in ALLOWED_KINDS:
        errors.append(f"kind not allowed: {req.get('kind')!r}")
    scope = req.get("scope", [])
    if not isinstance(scope, list) or any(s not in ALLOWED_SCOPES for s in scope):
        errors.append(f"scope not allowed: {scope!r}")
    limits = req.get("limits", {})
    if not isinstance(limits, dict) or limits.get("read_only") is not True:
        errors.append("limits.read_only must be true")
    if not req.get("id"):
        errors.append("id required")
    return errors


def process_inbox(root: Path, watcher: bool = False) -> int:
    bridge = bridge_dir(root)
    if (bridge / "STOP").exists():
        print("STOP file present; not processing inbox.")
        return 0
    inbox = bridge / "inbox.jsonl"
    lines = [line.strip() for line in inbox.read_text(encoding="utf-8").splitlines() if line.strip()]
    processed = 0
    for line in lines:
        try:
            req = json.loads(line)
        except json.JSONDecodeError as exc:
            append_jsonl(bridge / "outbox.jsonl", {"timestamp": now_iso(), "ok": False, "error": f"bad json: {exc}"})
            continue
        errors = validate_request(req)
        if errors:
            append_jsonl(
                bridge / "outbox.jsonl",
                {"timestamp": now_iso(), "request_id": req.get("id"), "ok": False, "errors": errors},
            )
            continue
        status = collect_status(root, last_request_id=req["id"])
        finding = lm_watcher_finding(req, status) if watcher else None
        evidence = {
            "request": req,
            "status": status,
            "evidence_ids": ["status.files", "status.latest_eval", "status.gpu", "status.lm_studio"],
            "local_model_finding": finding,
            "note": "Local model finding is untrusted; Muse verifies against status evidence.",
        }
        evidence_path = bridge / "evidence" / f"{req['id']}.json"
        atomic_write_json(evidence_path, evidence)
        atomic_write_json(bridge / "status.json", status)
        append_jsonl(
            bridge / "outbox.jsonl",
            {
                "timestamp": now_iso(),
                "request_id": req["id"],
                "ok": True,
                "evidence": str(evidence_path),
                "evidence_sha256": sha256_file(evidence_path),
                "watcher_ok": bool(finding and finding.get("ok")) if watcher else None,
                "watcher_model": finding.get("model_id") if finding else None,
            },
        )
        processed += 1
    if lines:
        archive = bridge / "requests-archive" / f"inbox-{dt.datetime.now():%Y%m%d-%H%M%S}.jsonl"
        archive.write_text("\n".join(lines) + "\n", encoding="utf-8")
        inbox.write_text("", encoding="utf-8")
    print(f"Processed {processed} request(s).")
    return processed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ERMM diagnostic bridge daemon Phase 1")
    parser.add_argument("command", choices=["status", "process-inbox", "watch"])
    parser.add_argument("--ermm", required=True, help="Path to ERMM folder")
    parser.add_argument("--interval", type=int, default=30, help="Watch interval seconds")
    parser.add_argument("--watcher", action="store_true", help="Ask LM Studio local model for structured finding")
    args = parser.parse_args(argv)

    root = Path(args.ermm).expanduser().resolve()
    if not root.is_dir():
        print(f"ERMM folder not found: {root}", file=sys.stderr)
        return 2
    bridge = bridge_dir(root)

    if args.command == "status":
        status = collect_status(root)
        atomic_write_json(bridge / "status.json", status)
        print(json.dumps(status, indent=2))
        return 0
    if args.command == "process-inbox":
        process_inbox(root, watcher=args.watcher)
        return 0
    if args.command == "watch":
        print(f"Watching {root} every {args.interval}s. Create {bridge / 'STOP'} to stop.")
        while not (bridge / "STOP").exists():
            status = collect_status(root)
            atomic_write_json(bridge / "status.json", status)
            process_inbox(root, watcher=args.watcher)
            time.sleep(max(5, args.interval))
        print("STOP file found; exiting.")
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
