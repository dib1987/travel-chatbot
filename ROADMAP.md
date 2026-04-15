# Roadmap & Future Improvements

## Phase 1 — DONE (Local)
- [x] Wiki knowledge base (16 pages, 5 sources, ~42k chars)
- [x] FastAPI backend with SSE streaming
- [x] Claude Haiku integration (free tier model)
- [x] Next.js 14 frontend (landing + chat page)
- [x] Real-time token streaming in browser
- [x] Git repository initialized

---

## Phase 2 — AWS Deployment

### Backend (EC2)
- [ ] Launch EC2 t3.micro (Ubuntu 22.04)
- [ ] Install Python 3.11, nginx, certbot
- [ ] Clone repo, create `.env` with production API key
- [ ] Run uvicorn via systemd service (auto-restart on crash)
- [ ] nginx reverse proxy: port 80/443 → 8000
- [ ] SSL certificate via Let's Encrypt (certbot)
- [ ] Set CORS `allow_origins` to CloudFront domain

### Frontend (S3 + CloudFront)
- [ ] Set `NEXT_PUBLIC_API_URL` to EC2 domain in production `.env`
- [ ] Run `next build` + static export
- [ ] Upload `out/` to S3 bucket
- [ ] Create CloudFront distribution pointing at S3
- [ ] Set up custom domain (optional)

---

## Phase 3 — Rate Limiting & Auth

- [ ] Add IP-based rate limiting (10 questions/day free tier)
  - Use Redis or a simple SQLite counter per IP
- [ ] Return `429 Too Many Requests` with reset time in response
- [ ] Show "Daily limit reached" UI in frontend
- [ ] Middleware in FastAPI for rate check before calling Claude

---

## Phase 4 — Paid Tier (Stripe)

- [ ] Stripe Checkout integration (monthly subscription)
- [ ] User accounts: email + password (or Google OAuth)
- [ ] JWT tokens — backend validates on each request
- [ ] Paid users → Claude Sonnet model, unlimited questions, richer answers
- [ ] Webhook: Stripe payment success → upgrade user tier in DB
- [ ] Frontend: account page, upgrade button, billing portal link

---

## Phase 5 — B2B / White-Label

- [ ] Make knowledge base swappable via config (not hardcoded to `wiki/`)
- [ ] Multi-tenant: each org has its own wiki folder + API key + subdomain
- [ ] Admin dashboard: upload docs, see usage stats
- [ ] Branded UI: org logo, color theme via config
- [ ] SaaS pricing page for org plans

---

## Ongoing Improvements

### Quality
- [ ] Add citation linking — clicking `[work-exchange]` opens the wiki page
- [ ] Response rating (thumbs up/down) — collect feedback for tuning
- [ ] Fallback message when Claude says "not in knowledge base"
- [ ] Better mobile UI (currently desktop-first)

### Ops
- [ ] GitHub Actions CI — lint + type-check on every PR
- [ ] Automated wiki linting in CI (catch format breaks)
- [ ] CloudWatch alerts for API errors > threshold
- [ ] Cost monitoring: set Anthropic spend limit alert

### Wiki Growth
- [ ] Add 5 more sources (r/solotravel, housesitting forums, nomad blogs)
- [ ] Ingest and create pages for: Travel Insurance, Visa Runs, Slow Travel
- [ ] User-submitted questions → auto-create wiki gaps report
