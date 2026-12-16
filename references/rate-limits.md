# Rate Limits & Abuse Controls

**What it is.** Missing or bypassable rate limiting on expensive or sensitive endpoints: login, signup, password reset, OTP/SMS, AI/LLM calls, webhook replays — enabling brute force, enumeration, SMS-pumping, and bill-shock on AI endpoints.

**How to spot it.**
- Auth endpoints with no limiter (`/api/login`, `/api/reset-password`, `/api/otp`).
- AI endpoints (`/api/chat`, `/api/generate`) with no per-user/IP quota — each call costs money.
- Limiters keyed only on IP behind a shared proxy/CDN (all users share one bucket) or keyed on spoofable `X-Forwarded-For` without trusted-proxy config.
- No lockout/backoff, no CAPTCHA on credential endpoints.

**Evidence to demand.**
- N rapid requests to the endpoint returning 200/non-429 past a sane threshold (e.g. 100 logins in a minute) — measured, not asserted.
- File:line showing the missing limiter or the spoofable key extraction.

**Fix pattern.** Per-identity (user id + IP) token bucket on sensitive routes; stricter limits on auth/OTP; budget caps and max-token limits on AI endpoints; exponential backoff + lockout; correct trusted-proxy handling for client IP.

**Default severity: Medium** (High for AI-spend endpoints and OTP/SMS).
