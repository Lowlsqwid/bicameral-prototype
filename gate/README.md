# gate/ — outside the network

The gate sits outside the brain, in the runtime / OS boundary, not in the brain's code.

It interfaces with:
1. The proposal stream in
2. Sensors directly
3. Actuators out only

AI proposes, gate disposes. Action does not happen if the gate says no. The gate also controls self-copying.

## Authorisation file

A dedicated file, beyond the AI's allowance to edit. Modelled on human neurology having fixed things: "I can't choose to stop my heart from beating."

Keep it small — only load-bearing items: heartbeat, breathing, battery, temperature, no self-copy, no disabling the gate.

## How, in practice

Create a second, dedicated service account. The gatekeeper account owns the gate files; the brain runs as a different, unprivileged account and literally cannot edit them.

Linux: `useradd gatekeeper`, `chown gatekeeper:gatekeeper gate.py auth.txt`, `chmod 400`, run the gate as gatekeeper, run the brain as the other user.
Windows: NTFS permissions via `icacls` / `Set-Acl`.
Easier prototype: Docker, mount the gate folder read-only (`-v /gate:/gate:ro`).

Python `os.chmod` alone is not security — the OS user boundary enforces it.

## The gate learns nothing

No training, no weights, no updating itself. Human updates it manually, as gatekeeper, with a version number and a log, with rollback. If the gate learned, it would become another AI, and the regress returns: who watches the gate?

## Translator / mouth

Dumb codec / lookup table, embedded in the gate as the mouth. The lookup table itself stays a separate file, owned by the gatekeeper, read-only. It logs both sides (binary in, text out, and vice versa).
