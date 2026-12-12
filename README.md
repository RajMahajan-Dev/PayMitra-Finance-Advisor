<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:4F46E5,50:7C3AED,100:06B6D4&height=190&section=header&text=PayMitra%20Finance&fontSize=52&fontColor=ffffff&animation=fadeIn&fontAlignY=38&desc=Your%20Adaptive%20AI%20Financial%20Companion&descAlignY=58&descSize=18" width="100%" />

[![Typing SVG](https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=21&pause=1000&color=6366F1&center=true&vCenter=true&width=640&lines=%F0%9F%A4%96+AI+Bank+Statement+Analysis;%F0%9F%92%B3+Smart+Credit+Card+Recommendations;%F0%9F%8F%A6+Loan+%26+Purchase+Optimisation;%E2%9C%A8+Gemini-Powered+Finance+Advisor)](https://paymitra.rajmahajan.qzz.io/)

</div>

Upload a bank statement PDF and
Google Gemini extracts every transaction; PayMitra then shows spending
analytics, recommends credit cards for your spending categories, optimizes
loan/purchase splits, and generates AI repayment advice and offers.

[![Live Demo](https://img.shields.io/badge/Live_Demo-paymitra.rajmahajan.qzz.io-2ea44f?style=for-the-badge)](https://paymitra.rajmahajan.qzz.io/)
[![GitHub](https://img.shields.io/badge/GitHub-RajMahajan--Dev-181717?style=for-the-badge&logo=github)](https://github.com/RajMahajan-Dev/PayMitra-Finance-Advisor)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Raj_Mahajan-0A66C2?style=for-the-badge&logo=linkedin)](https://www.linkedin.com/in/rajmahajan2151/)
[![Portfolio](https://img.shields.io/badge/Portfolio-rajportfolio.framer.ai-0055FF?style=for-the-badge)](https://rajportfolio.framer.ai/)

## 🚀 Live demo

**https://paymitra.rajmahajan.qzz.io/**

Demo login (also shown on the website, no signup needed):

| ID | Password |
|---|---|
| `demo@paymitra.app` | `paymitra123` |

After login the dashboard already shows a demo analysis, so output is
visible immediately. To see the AI pipeline end to end, open
**Spending Tracker** and click **Try Sample Statement** — a synthetic
statement is generated and processed by Gemini exactly like a real upload.
You can also upload your own PDF statement (max 5 pages, 4 MB); sensitive
details such as phone, email, PAN and card numbers are masked before AI
processing, and the PDF is deleted after processing.

## 📸 Screenshots

![PayMitra landing page](client/Screenshot%20(6382).png)

![PayMitra dashboard with spending analytics](client/Screenshot%20(6381).png)

## ✨ Features

- **AI bank statement analysis** — transaction extraction (date, amount,
  category, payment method) from PDF, with image fallback for scanned pages
- **Spending dashboard** — total credit/debit/net, category breakdown,
  monthly trend, weekly debit vs credit, full transactions table
- **Credit card recommendations** matched to your top spending category
- **Loan Planner** — compares a normal loan against 140 card + investment
  + loan combinations and ranks the cheapest strategies
- **AI Advisor** — Gemini-generated loan advice, suggested products and offers
- **Future Advisor** — ranked purchase recommendations (cash / card / EMI)
  with correctly computed costs: amortising EMI interest, capped card
  cashback, emergency-buffer and monthly-surplus checks. Gemini only
  explains the numbers, it never invents them
- **CSV / JSON report download** of your analysis
- **Demo account with seeded data**, so recruiters see output immediately
  and can also generate real output from their own inputs
- **Dark mode** across the whole app
- **Graceful fallbacks** — if the AI quota is exhausted, built-in plans are
  shown instead of errors

## 🛠️ Skills used

<div align="center">

<img src="https://skillicons.dev/icons?i=react,vite,tailwind,js,python,flask,vercel,git,github,vscode&perline=10" alt="Skills" />

<br/><br/>

<img src="https://img.shields.io/badge/Google_Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white" alt="Google Gemini" />
<img src="https://img.shields.io/badge/Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white" alt="Vercel" />
<img src="https://img.shields.io/badge/React_19-20232A?style=for-the-badge&logo=react&logoColor=61DAFB" alt="React" />
<img src="https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask" />
<img src="https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white" alt="Tailwind CSS" />
<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />

</div>

- **Frontend:** React, Vite, React Router, Tailwind CSS, Zustand state
  management, Recharts / Chart.js data visualisation, Lucide icons,
  responsive UI, dark mode theming
- **Backend:** Python, Flask REST APIs, serverless deployment,
  pdfplumber + PyMuPDF document processing, sensitive-data masking,
  rate limiting and upload size caps
- **AI / ML:** Google Gemini API (`gemini-2.5-flash`), prompt engineering
  for structured JSON extraction, vision fallback for scanned PDFs,
  deterministic financial modelling with AI-generated explanations
- **Finance logic:** amortising EMI calculation, credit-card reward
  modelling, loan/purchase optimisation across 140 strategy combinations,
  emergency-fund and affordability analysis
- **DevOps:** Vercel (frontend + Python function on one domain),
  environment-variable configuration, Git / GitHub

## 💻 Tech stack

| Layer | Tech |
|---|---|
| Frontend | React 19, Vite, Tailwind CSS, Zustand, Recharts, Chart.js |
| Backend | Flask (Python), pdfplumber, PyMuPDF |
| AI | Google Gemini (`gemini-2.5-flash`) |
| Hosting | Vercel — frontend and Flask API on one domain |

## 🏗️ Architecture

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

## 🔌 API endpoints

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
| `/api/future_advisor` | POST | Ranked purchase recommendations |

## 🌳 Project structure

```
PayMitra-Finance-Advisor/
├── api/
│   └── index.py                 Vercel entrypoint (serves the Flask app)
├── backend/
│   ├── app.py                   Flask API: extraction, summary, optimizer, AI advice
│   ├── cards.json               Credit card recommendation data
│   └── requirements.txt         Backend Python dependencies
├── client/                      React + Vite frontend
│   ├── public/                  Static assets
│   └── src/
│       ├── App.jsx              Routes and auth guard
│       ├── home/
│       │   └── home.jsx         Landing page with demo login
│       ├── pages/
│       │   ├── DashboardMain.jsx  Spending dashboard and charts
│       │   ├── UPForm.jsx         Spending Tracker (PDF upload + sample)
│       │   ├── AIAdvisor.jsx      Gemini loan advisor
│       │   ├── Future.jsx         Future Advisor (cash / card / EMI)
│       │   ├── Login.jsx          Demo login page
│       │   └── Settings.jsx       Theme, backend and AI status
│       ├── LoanPlanner/         Loan optimizer UI
│       ├── components/          Sidebar, header, charts, upload, AI status badge
│       ├── hooks/
│       │   └── useTheme.js      Light / dark theme hook
│       ├── store/
│       │   └── useAnalysisStore.js  Zustand analysis store (persisted)
│       └── utils/               API base URL and demo auth helpers
├── requirements.txt             Python deps for the Vercel function
├── vercel.json                  Build + routing config
└── README.md
```

## 📝 Notes

- The demo login is a public demo gate for recruiters, not production
  authentication. AI endpoints are rate-limited and size-capped to protect
  the free Gemini quota.
- Card, loan and offer data is indicative, based on typical Indian bank
  reward structures, and is not financial advice.

## 👨‍💻 Author

**Raj Mahajan**

- Live demo: https://paymitra.rajmahajan.qzz.io/
- GitHub: https://github.com/RajMahajan-Dev
- LinkedIn: https://www.linkedin.com/in/rajmahajan2151/
- Portfolio: https://rajportfolio.framer.ai/

## 📄 License

[MIT License](LICENSE)

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:06B6D4,50:7C3AED,100:4F46E5&height=110&section=footer" width="100%" />

⭐ Star this repo if PayMitra helped you plan smarter ⭐

</div>
