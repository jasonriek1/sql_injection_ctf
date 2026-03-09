# SQL Injection CTF (2 Stages)

## Run Locally in Browser (Windows + Python)

1. Install Python 3.11+ and make sure **Add Python to PATH** is enabled.
2. From this folder, install deps:

```powershell
pip install -r requirements.txt
```

3. Start the app:

```powershell
python app.py
```

4. Open:

`http://localhost:5000`

## Run with Docker (No Python Install Needed)

1. Build and run:

```powershell
docker compose up --build
```

2. Open:

`http://localhost:5000`

## Challenge Design

- Stage 1 (`/stage1`): fully vulnerable login query using direct string interpolation.
- Stage 2 (`/stage2`): weak blacklist-based filter blocks obvious payloads, but query is still interpolated and bypassable.

## Flags

You can override flags with environment variables:

- `FLAG_STAGE1`
- `FLAG_STAGE2`

Example:

```powershell
$env:FLAG_STAGE1='flag{my_stage1}'
$env:FLAG_STAGE2='flag{my_stage2}'
python app.py
```

## Reset Data

- Visit `/reset` to reseed both challenge tables.

## Organizer Notes

- Default admin credentials are intentionally not shown to players.
- Stage 1 should be solvable with beginner SQLi payloads.
- Stage 2 blocks basic attempts like `OR 1=1 --`, but more advanced obfuscation can still work.

## Organizer Guide

- See ORGANIZER_SOLUTION_GUIDE.md for validation steps and intended solve paths.

