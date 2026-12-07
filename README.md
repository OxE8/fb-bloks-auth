# 📱 Facebook Mobile Login Flow — Educational Analysis

> **Purpose:** This repository demonstrates how Facebook's mobile web login works at the HTTP level — token extraction, Bloks API request structure, and response parsing. Intended for security researchers, reverse engineers, and developers studying authentication flows.

---

## 🧭 What This Is

Facebook's mobile site (`m.facebook.com`) uses a system called **Bloks** — a server-driven UI framework where the server sends both UI layout and action logic as JSON. The login endpoint is part of this system.

This script reverse-engineers that flow:
1. Fetches the login page to extract CSRF/session tokens
2. Builds the exact POST payload Bloks expects
3. Sends it to the async endpoint
4. Parses the response to identify the outcome

---

## 🗂️ Files

```
fb_login.py   — main script
README.md     — this file
```

---

## ⚙️ System Requirements

| Requirement | Version |
|-------------|---------|
| Python      | 3.8+    |
| requests    | any recent |

Install dependency:
```bash
pip install requests
```

---

## 🔧 How to Use

1. Open `fb_login.py`
2. Set your credentials at the top:
```python
USERNAME = "your_email_or_phone@example.com"
PASSWORD = "your_password_here"
```
3. Run:
```bash
python fb_login.py
```

---

## 🔄 Login Flow — Step by Step

```
┌─────────────────────────────────────────────────────────┐
│                    LOGIN FLOW                           │
│                                                         │
│  1. GET m.facebook.com/login/                           │
│     └── Extract: __rev, fb_dtsg, jazoest, lsd, __hsi   │
│                                                         │
│  2. Build POST payload                                  │
│     ├── CSRF tokens (from step 1)                       │
│     ├── contact_point = username/email/phone            │
│     ├── password = #PWD_BROWSER:0:<timestamp>:<pass>    │
│     └── waterfall_id = fresh UUID (session tracking)   │
│                                                         │
│  3. POST /async/wbloks/fetch/                           │
│     └── Bloks API endpoint                              │
│                                                         │
│  4. Parse response                                      │
│     ├── Cookie: c_user set?  → SUCCESS                  │
│     ├── FIRST_PASSWORD_FAILURE → Wrong password         │
│     ├── checkpoint           → Identity verify needed   │
│     ├── two_factor / 2fa     → 2FA code required        │
│     ├── captcha              → Bot check triggered      │
│     ├── rate / try again     → Rate limited             │
│     └── locked / disabled    → Account banned           │
└─────────────────────────────────────────────────────────┘
```

---

## 🪙 Token Glossary

| Token | What It Is | Where It Comes From |
|-------|-----------|---------------------|
| `__rev` | Server build revision number | Login page HTML |
| `fb_dtsg` | CSRF protection token (Double Submit) | Login page JSON |
| `jazoest` | Sprinkle/checksum param | Login page JSON |
| `lsd` | Lightweight State Data — anti-replay | Login page JSON |
| `__hsi` | Request hash / session identifier | Login page JSON |
| `waterfall_id` | UUID tracking a single login attempt session | Generated client-side |

---

## 📤 Password Format

Facebook mobile sends passwords as:
```
#PWD_BROWSER:0:<unix_timestamp>:<plaintext_password>
```

- `0` = encoding type (0 = plain, other values = encrypted with public key)
- `<unix_timestamp>` = `int(time.time())` at moment of request
- In production apps, Facebook uses RSA-encrypted passwords (`#PWD_BROWSER:5:...`) — this script uses type `0` (plain) which the mobile endpoint still accepts

---

## 📊 Response Codes Explained

| Code | Meaning | Signal in Response |
|------|---------|--------------------|
| `SUCCESS` | Login worked | `c_user` cookie present |
| `WRONG_PASSWORD` | Incorrect password | `FIRST_PASSWORD_FAILURE` in payload |
| `CHECKPOINT` | Facebook flagged as suspicious | `checkpoint` in response |
| `TWO_FACTOR` | Account has 2FA enabled | `two_factor` / `2fa` / `otp` |
| `CAPTCHA` | Bot detection triggered | `captcha` / `recaptcha` |
| `RATE_LIMITED` | Too many attempts | `rate` / `try again later` |
| `ACCOUNT_LOCKED` | Account disabled/banned | `locked` / `disabled` / `suspended` |
| `UNKNOWN` | Unrecognized response | Shows first 400 chars for debugging |

---

## 🏗️ Code Structure

```
main()
├── get_login_tokens(session)       # GET login page, regex-extract 5 tokens
├── build_payload(tokens, uid, pas) # Construct POST body + query params
└── detect_result(cookies, text)    # Classify outcome from cookies + response
```

Each function is documented inline with what it extracts and why.

---

## 🔍 What Bloks Is

Bloks (`bk.action.*`) is Facebook's server-driven UI system — the server sends a tree of actions and components as JSON, and the client executes them. The login response in `1.txt` shows:

- `bk.action.cds.PushScreen` — push a new screen
- `bk.action.logging.LogEvent` — fire a telemetry event  
- `bk.action.qpl.MarkerAnnotateV2` — QPL (Quality Performance Logger) timing markers
- `bk.action.bloks.GetVariable2` — read a local state variable

When login fails, the server pushes the account recovery screen via Bloks — that's why `FIRST_PASSWORD_FAILURE` appears in the action payload, not as a simple JSON error field.

---

## ⚠️ Notes

- This script sends one login attempt per run
- Facebook rate-limits repeated failures from the same IP
- The `__bkv` (Bloks version hash) and `__dyn` values are session-specific and may expire — if tokens stop working, re-fetch from a fresh browser session
- 2FA, checkpoint, and CAPTCHA outcomes require human interaction; this script only detects them

---

## 📚 Related Reading

- [Bloks Framework — Reverse Engineering Notes (GitHub)](https://github.com/topics/facebook-bloks)
- [Facebook's QPL Performance Logging](https://engineering.fb.com/2021/01/26/developer-tools/qpl/)
- [CSRF Token Patterns in Web Auth](https://owasp.org/www-community/attacks/csrf)
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)

---

*Study the flow. Understand the system. Build better things.*
