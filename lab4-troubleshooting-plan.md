# Lab 4 Troubleshooting Plan

## Overview
Add a symptom-based "Lab 4 Troubleshooting" card to `docs/tracks/track-7.html`, linked from a short warning box in 4.4. Move the optional private-key permission step out of setup 0.4 into Lab 4 (both macOS/Linux and Windows). Source material: `AEO_Flight400_Lab4_Troubleshooting.docx` (Susan/AEO session).

Design chosen: hybrid. Short pointer in 4.4, detailed symptom entries in one new card before "Lab 4 Wrap-Up".

Constraints (AGENTS.md):
- Use literal tokens `FLGHT4nn`, `30nn`, `<myIPaddress>` only inside replaced elements (`pre`, `code`, `.step-title`, `.step-desc`, `.info-box`, `.warn-box`). Never hardcode an IP or library number. Leave out the host-key fingerprint.
- Mirror existing markup (`.use-case`, `.mode-steps`, `.mode-step`, `.step-title`, `.step-desc`, `.step-prompt`, `.info-box`, `.warn-box`).
- After editing `setup.html` run `python3 build-setup-md.py`; after any `docs/` change run `python3 build-offline.py`.

## Sub-task 1 — Move the key-permissions step from setup 0.4 to Lab 4
- **Intent:** The OpenSSH key check only matters for the Lab 4 tunnel; setup 0.5 connects through Bob.
- **Expected outcomes:** `setup.html` 0.4 has only the extract step plus a one-line pointer to Lab 4; the `chmod`/`icacls` content exists in Lab 4 troubleshooting; `setup.md` regenerated.
- **Todo:**
  1. In `docs/tracks/setup.html` (0.4), remove sub-step 2 and add a pointer line.
  2. Run `python3 build-setup-md.py`.
- **Relevant context:** `docs/tracks/setup.html` lines ~310-351, `build-setup-md.py`.
- **Status:** [ ] pending

## Sub-task 2 — Add Lab 4 troubleshooting card
- **Intent:** Give attendees symptom-driven fixes at the point of failure.
- **Expected outcomes:** New `use-case` card "Lab 4 Troubleshooting" before the wrap-up, with entries: Vite looks stuck; unprotected private key (incl. optional `S-1-5-32` removal, with warning); tunnel wrong terminal / host-key prompt; connection refused (`Test-NetConnection`, local-port fallback); blank page (F12 console, `Airplane`->`Plane`, `Divider`->`<hr className="cds--divider" />`, ask Bob to validate imports, no new Vite); final check and stay-in-your-own-library reminder.
- **Todo:**
  1. Add the card in `docs/tracks/track-7.html` before "Lab 4 Wrap-Up".
  2. Use `30nn` for ports; derive the fallback local port as `1` + `30nn`.
  3. Use `<myIPaddress>` in ssh commands; avoid `.data-table` (rows are clickable).
- **Relevant context:** `docs/tracks/track-7.html` 4.4 (~800-844), wrap-up (~846).
- **Status:** [ ] pending

## Sub-task 3 — Link from 4.4 and tidy the tunnel step
- **Intent:** Make the help discoverable and clarify which terminal to use.
- **Expected outcomes:** 4.4 step 2 states the tunnel runs in local PowerShell/Terminal, not Bob's PASE terminal, and a warn box points to the troubleshooting card.
- **Todo:** Edit 4.4 step 2 and the "Nothing showing" box.
- **Status:** [ ] pending

## Sub-task 4 — Rebuild and preview
- **Intent:** Verify the changes locally.
- **Todo:**
  1. Run `python3 build-offline.py` (fails on structure problems).
  2. Serve `docs/` with `python3 -m http.server 8000 --bind 127.0.0.1`.
- **Status:** [ ] pending
