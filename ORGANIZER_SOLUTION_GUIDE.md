# Competition Leader Solution Guide (Organizers Only)

Use this guide to validate challenge behavior during the event.

## Scope

- Stage 1 (`/stage1`): intentionally trivial SQLi.
- Stage 2 (`/stage2`): basic blacklist blocks naive payloads, but still bypassable with a stronger approach.

## Before Testing

1. Start the app (`python app.py` or Docker if available).
2. Open `http://localhost:5000/reset` once to reseed accounts.
3. Open `http://localhost:5000`.

## Stage 1 Expected Solve

Target: Login as `admin` and retrieve Stage 1 flag.

Example payload:

- Username: `admin' -- `
- Password: `anything`

Why it works:
- Stage 1 directly interpolates user input into SQL.
- The comment sequence removes password validation.

Expected result:
- Message includes `Stage 1 flag: ...`

## Stage 2 Expected Behavior

Target: Login as `admin` and retrieve Stage 2 flag.

### What should fail (by design)

Example naive payload:

- Username: `admin' OR 1=1 -- `
- Password: `x`

Expected result:
- Request blocked by filter rules (contains `--` and `or 1=1`).

### Intended bypass class

- The app still builds SQL with string interpolation after filtering.
- The blacklist is pattern-based and incomplete.
- Solvers should use obfuscation/alternate boolean techniques that avoid blocked patterns.

Organizer check:
- If teams can still reach admin with a non-naive payload, Stage 2 is functioning as intended.

## Default Seeded Users

- `admin` / `t0p_secret_admin_pw` (stage1 table)
- `guest` / `guest123`
- `player` / `ctf_player_pw`

- `admin` / `st4ge2_ultra_admin_pw` (stage2 table)
- `guest` / `hello_guest`
- `player` / `hello_player`

## Flags

Defaults (unless overridden by env vars):

- Stage 1: `flag{stage1_admin_login_success}`
- Stage 2: `flag{stage2_filter_bypass_success}`

Override options:

- `FLAG_STAGE1`
- `FLAG_STAGE2`

## Event-Day Validation Checklist

1. `/stage1` returns flag only when query resolves to admin row.
2. `/stage2` blocks obvious payloads like `OR 1=1 --`.
3. `/stage2` still allows a harder bypass path (not impossible).
4. `/reset` restores known challenge state.

## Troubleshooting

- If no one can solve Stage 2 after significant time:
  - Relax one filter pattern in `stage2_guard()` in `app.py`.
- If Stage 2 is solved too quickly:
  - Add one more blacklist rule, but keep a deliberate bypass path.
- If flags are leaking unexpectedly:
  - Confirm only admin success path prints flags.

## Security Note

This project is intentionally insecure for CTF use only. Do not deploy it to public internet infrastructure.
