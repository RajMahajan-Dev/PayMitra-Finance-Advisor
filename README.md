# PayMitra Finance

PayMitra is a full-stack AI finance advisor. Upload a bank statement PDF and
Google Gemini extracts every transaction; PayMitra then shows spending
analytics, recommends credit cards for your spending categories, optimizes
loan/purchase splits, and generates AI repayment advice and offers.

## Live demo

**https://paymitra.rajmahajan.qzz.io/**

Demo login (also shown on the website, no signup needed):

| ID | Password |
|---|---|
| `demo@paymitra.app` | `paymitra123` |

After login the dashboard already shows a demo analysis. To see the AI
pipeline end to end, open **Spending Tracker** and click
**Try Sample Statement** — a synthetic statement is generated and processed
by Gemini exactly like a real upload. You can also upload your own PDF
statement (max 5 pages, 4 MB); sensitive details such as phone, email, PAN
and card numbers are masked before AI processing, and the PDF is deleted
after processing.

## Features

- AI bank statement analysis: transaction extraction (date, amount,
  category, payment method) from PDF, with image fallback for scanned pages
- Spending dashboard: total credit/debit/net, category breakdown, monthly
  trend, weekly debit vs credit, full transactions table
- Credit card recommendations matched to your top spending category
- Loan Planner: compares a normal loan against 140 card + investment + loan
  combinations and ranks the cheapest strategies
- AI Advisor: Gemini-generated loan advice, suggested products and offers
- Future Advisor: 7 ranked purchase recommendations (cash / card / EMI)
- Download your analysis as CSV or JSON report
- Demo account with seeded data, so output is visible immediately
- Graceful fallbacks: if the AI quota is exhausted, built-in plans are
  shown instead of errors

## Tech stack

| Layer | Tech |
|---|---|
| Frontend | React, Vite, Tailwind CSS, Zustand, Recharts/Chart.js |
| Backend | Flask (Python), pdfplumber, PyMuPDF |
| AI | Google Gemini (`gemini-2.5-flash` by default) |
| Hosting | Vercel — frontend and Flask API on one domain |

## Architecture

```
Browser (React SPA)
   |
   |  /api/*  (same domain)
   v
Vercel Function  api/index.py  ->  backend/app.py (Flask)
                                      |
                                      +-- Gemini API (extraction + advice)
                                      +-- backend/cards.json (card data)
```

The React build is served as static files; every `/api/*` request goes to
the Flask app running as a Vercel Python function. No separate backend
hosting and no database are required: the demo analysis is seeded by the
backend and your own results are kept in your browser's localStorage.

## API endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/health` | GET | Backend + AI status |
| `/api/login` | POST | Demo login |
| `/api/sample_statement` | GET | Synthetic sample statement PDF |
| `/api/process_pdf` | POST | Upload PDF (multipart `pdf`) -> transactions + summary |
| `/api/latest_analysis` | GET | Seeded demo analysis |
| `/api/recommend_cards` | POST | Card picks from category summary |
| `/api/bestsplit` | POST | Loan/purchase optimizer |
| `/api/latest_optimizer_analysis` | GET | Seeded optimizer result |
| `/api/loan_advisor_ai` | POST | Gemini loan advice + offers |
| `/api/future_advisor` | POST | 7 purchase recommendations |

## Run locally

Backend (terminal 1):

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
export GEMINI_API_KEY=your_key  # free key from Google AI Studio
python app.py                   # http://127.0.0.1:5000
```

Frontend (terminal 2):

```bash
cd client
npm install
npm run dev                     # http://localhost:5173
```

Vite proxies `/api` to the Flask server in local dev, so no extra config
is needed.

## Deploy on Vercel

1. Import this repo in Vercel. Keep **Root Directory** as the repo root
   (`./`) — `vercel.json` builds `client/` and routes `/api/*` to Flask.
2. Add environment variables (see `.env.example`):
   - `GEMINI_API_KEY` (required, free from Google AI Studio)
   - `GEMINI_MODEL` (optional, default `gemini-2.5-flash`)
   - `DEMO_EMAIL` / `DEMO_PASSWORD` (optional)
3. Deploy. Every push to `main` redeploys automatically.

## Project structure

```
PayMitra-Finance-Advisor/
├── api/index.py          Vercel entrypoint (serves the Flask app)
├── backend/
│   ├── app.py            Flask API: extraction, summary, optimizer, AI advice
│   ├── cards.json        Credit card recommendation data
│   └── requirements.txt
├── client/               React + Vite frontend
│   └── src/
│       ├── pages/        Dashboard, Spending Tracker, AI Advisor, Future, Login, Settings
│       ├── LoanPlanner/  Loan optimizer UI
│       ├── components/   Sidebar, charts, upload, AI status badge
│       └── store/        Zustand analysis store (persisted)
├── requirements.txt      Python deps for the Vercel function
└── vercel.json           Build + routing config
```

## Notes

- The demo login is a public demo gate for recruiters, not production
  authentication. AI endpoints are rate-limited and size-capped to protect
  the free Gemini quota.
- Card, loan and offer data is indicative, based on typical Indian bank
  reward structures, and is not financial advice.

## License

[MIT License](LICENSE)
