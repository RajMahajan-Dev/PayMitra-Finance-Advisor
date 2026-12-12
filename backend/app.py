import os
import json
import time
import re
from flask import Flask, request, jsonify
from flask_cors import CORS
import pdfplumber
import fitz  # PyMuPDF
import requests
from datetime import datetime, timedelta
import tempfile

# ---------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------
# Gemini key comes from the environment (Vercel project settings).
# Never hardcode a real key in this file.
API_KEY = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
GEN_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"

# Demo account shown on the website for recruiters.
DEMO_EMAIL = os.environ.get("DEMO_EMAIL", "demo@paymitra.app")
DEMO_PASSWORD = os.environ.get("DEMO_PASSWORD", "paymitra123")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def gemini_post(payload, timeout=60):
    """Call Gemini generateContent. Returns parsed JSON, {} if not configured."""
    if not API_KEY:
        return {}
    r = requests.post(
        GEN_URL,
        json=payload,
        headers={"x-goog-api-key": API_KEY, "Content-Type": "application/json"},
        timeout=timeout,
    )
    return r.json()

app = Flask(__name__)

# Allow all origins for production
CORS(app, origins="*", supports_credentials=False)

# Serverless-safe upload folder (/tmp is the only writable path on Vercel).
UPLOAD_FOLDER = os.path.join(tempfile.gettempdir(), "paymitra_uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Cap upload size (Vercel functions accept ~4.5 MB payloads).
app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024
MAX_PDF_PAGES = 5

# Simple per-IP rate limit for AI endpoints, to protect the free Gemini quota.
_ai_calls = {}


@app.before_request
def guard_ai_endpoints():
    if request.method != "POST":
        return None
    if request.path not in ("/process_pdf", "/loan_advisor_ai", "/future_advisor"):
        return None
    origin = request.headers.get("Origin", "")
    if origin and "localhost" not in origin and "127.0.0.1" not in origin:
        from urllib.parse import urlparse
        if urlparse(origin).netloc != request.host:
            return jsonify({"error": "Cross-origin requests are not allowed"}), 403
    now = time.time()
    ip = request.headers.get("x-forwarded-for", request.remote_addr or "unknown").split(",")[0]
    calls = [t for t in _ai_calls.get(ip, []) if now - t < 3600]
    if len(calls) >= 30:
        return jsonify({"error": "Demo rate limit reached. Please try again in an hour."}), 429
    calls.append(now)
    _ai_calls[ip] = calls
    return None



class PurchaseOptimizer:
    def __init__(self):
        self.credit_cards = [
            {"name": "SBI Cashback", "reward": 5.0, "fee": 999},
            {"name": "HDFC Infinia", "reward": 3.3, "fee": 12500},
            {"name": "Axis Magnus", "reward": 2.4, "fee": 12500},
            {"name": "ICICI Amazon Pay", "reward": 2.0, "fee": 0},
            {"name": "AmEx Platinum", "reward": 2.8, "fee": 3500},
        ]
        
        self.investments = [
            {"name": "Sovereign Gold Bonds", "return": 12.0, "risk": "Medium"},
            {"name": "Physical Gold", "return": 10.5, "risk": "Low"},
            {"name": "Equity Mutual Funds", "return": 14.0, "risk": "High"},
            {"name": "Debt Mutual Funds", "return": 7.5, "risk": "Low"},
            {"name": "Fixed Deposits", "return": 7.0, "risk": "Low"},
            {"name": "Hybrid Funds", "return": 11.0, "risk": "Medium"},
            {"name": "Index Funds", "return": 12.5, "risk": "Medium"},
        ]
        
        self.loans = [
            {"name": "HDFC Personal", "rate": 10.5, "processing": 2.0},
            {"name": "SBI Personal", "rate": 11.0, "processing": 1.5},
            {"name": "ICICI Personal", "rate": 10.75, "processing": 2.0},
            {"name": "Bajaj Finserv", "rate": 13.0, "processing": 3.0},
        ]
        
    
    def emi(self, p, r, n):
        if r == 0 or p == 0: return p / n if n > 0 else 0
        mr = r / 1200
        return p * mr * ((1 + mr) ** n) / (((1 + mr) ** n) - 1)
    
    def maturity(self, p, r, n):
        return p * ((1 + r / 100) ** (n / 12))
    
    def normal_strategy(self, item, cash, tenure):
        loan_amt = item - cash
        loan = self.loans[1]  # SBI
        proc_fee = loan_amt * loan["processing"] / 100
        total_loan = loan_amt + proc_fee
        emi = self.emi(total_loan, loan["rate"], tenure)
        total_interest = (emi * tenure) - total_loan
        total_cost = cash + proc_fee + (emi * tenure)
        
        return {
            "strategy": "Normal Purchase (Direct Loan)",
            "item_cost": item,
            "cash_upfront": cash,
            "loan": {
                "type": loan["name"],
                "amount": round(loan_amt, 2),
                "processing_fee": round(proc_fee, 2),
                "rate": loan["rate"],
                "tenure": tenure
            },
            "emi": {
                "monthly": round(emi, 2),
                "count": tenure,
                "total": round(emi * tenure, 2)
            },
            "costs": {
                "principal": round(loan_amt, 2),
                "interest": round(total_interest, 2),
                "processing_fee": round(proc_fee, 2),
                "cash_used": cash,
                "total": round(total_cost, 2)
            }
        }
    
    def optimized_strategy(self, item, cash, tenure, cc, inv, loan):
        reward = item * cc["reward"] / 100
        cc_bill = item - reward
        
        inv_amt = cash
        mat_val = self.maturity(inv_amt, inv["return"], tenure)
        inv_gain = mat_val - inv_amt
        
        loan_amt = cc_bill
        proc_fee = loan_amt * loan["processing"] / 100
        total_loan_principal = loan_amt + proc_fee
        
        standard_emi = self.emi(total_loan_principal, loan["rate"], tenure)
        total_interest = (standard_emi * tenure) - total_loan_principal
        
        reg_emis = tenure - 1
        total_debt = total_loan_principal + total_interest
        monthly_emi = (total_debt - mat_val) / reg_emis
        reg_total = monthly_emi * reg_emis
        
        remaining_debt_24th = total_debt - reg_total
        if mat_val > remaining_debt_24th:
            refund = mat_val - remaining_debt_24th
            final_payment = 0
        else:
            refund = 0
            final_payment = remaining_debt_24th - mat_val
        
        total_cost = inv_amt + proc_fee + cc["fee"] + reg_total + final_payment
        savings = item - total_cost
        
        return {
            "strategy": f"{cc['name']} + {inv['name']} + {loan['name']}",
            "credit_card": {
                "name": cc["name"],
                "reward_rate": cc["reward"],
                "reward_earned": round(reward, 2),
                "annual_fee": cc["fee"],
                "bill_amount": round(cc_bill, 2)
            },
            "investment": {
                "type": inv["name"],
                "amount": cash,
                "return_rate": inv["return"],
                "tenure_months": tenure,
                "maturity_value": round(mat_val, 2),
                "gain": round(inv_gain, 2),
                "risk": inv["risk"]
            },
            "loan": {
                "type": loan["name"],
                "amount": round(loan_amt, 2),
                "processing_fee": round(proc_fee, 2),
                "rate": loan["rate"],
                "tenure": tenure,
                "total_principal": round(total_loan_principal, 2)
            },
            "emi": {
                "monthly": round(monthly_emi, 2),
                "regular_count": reg_emis,
                "regular_total": round(reg_total, 2),
                "final_payment": round(final_payment, 2),
                "paid_by_investment": round(min(mat_val, remaining_debt_24th), 2)
            },
            "costs": {
                "total_emi": round(reg_total + final_payment, 2),
                "cc_fee": cc["fee"],
                "processing_fee": round(proc_fee, 2),
                "interest": round(total_interest, 2),
                "refund": round(refund, 2),
                "total": round(total_cost, 2),
                "savings": round(savings, 2),
                "savings_pct": round(savings / item * 100, 2)
            }
        }
    
    def find_best(self, item, cash, tenure):
        strategies = []
        for cc in self.credit_cards:
            for inv in self.investments:
                for loan in self.loans:
                    try:
                        s = self.optimized_strategy(item, cash, tenure, cc, inv, loan)
                        strategies.append(s)
                    except:
                        pass
        strategies.sort(key=lambda x: x["costs"]["total"])
        return strategies
    
    def analyze(self, item, cash, tenure=24):
        normal = self.normal_strategy(item, cash, tenure)
        optimized = self.find_best(item, cash, tenure)
        top5 = optimized[:5]
        
        for s in top5:
            s["costs"]["vs_normal"] = round(normal["costs"]["total"] - s["costs"]["total"], 2)
        
        best = top5[0]
        normal_cost = normal["costs"]["cash_used"] + normal["costs"]["principal"] + normal["costs"]["interest"]
        best_cost = best["costs"]["total"]
        max_savings = normal_cost - best_cost
        savings_pct = (max_savings / normal_cost) * 100
        
        result = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "input": {"item_cost": item, "cash": cash, "tenure": tenure},
            "normal_strategy": normal,
            "top_5_optimized": top5,
            "all_strategies": optimized,
            "comparison": {
                "normal_cost": round(normal_cost, 2),
                "best_cost": round(best_cost, 2),
                "max_savings": round(max_savings, 2),
                "savings_pct": round(savings_pct, 2)
            }
        }
        
        return result


optimizer = PurchaseOptimizer()

# ---------------------------------------------------------------------
# Currently Not In Use - /bestsplit endpoint
# This route is implemented but not connected to frontend
# Frontend uses /loan_advisor_ai instead for loan planning
# ---------------------------------------------------------------------
@app.route('/bestsplit', methods=['POST'])
def best_split():
    try:
        data = request.get_json()
        item = float(data.get('item_cost', 100000))
        cash = float(data.get('cash', 40000))
        tenure = int(data.get('tenure', 24))
        
        if item <= 0 or cash < 0:
            return jsonify({"error": "Invalid input values"}), 400
        
        if cash >= item:
            return jsonify({"message": "You have enough cash!"}), 200
        
        result = optimizer.analyze(item, cash, tenure)
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500




# ---------------------------------------------------------------------
# PDF TEXT EXTRACTION (PAGE BY PAGE)
# ---------------------------------------------------------------------
def extract_pages_text(pdf_path):
    pages = []
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages, 1):
                text = page.extract_text() or ""
                text = clean_sensitive(text)
                pages.append((i, text))
    except Exception as e:
        print("⚠ TEXT EXTRACTION FAILED → IMAGE MODE", e)
        return []
    return pages


def clean_sensitive(text):
    """Remove phone, email, PAN, card numbers"""
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL]', text)
    text = re.sub(r'\b(?:\+91|0)?[6-9]\d{9}\b', '[PHONE]', text)
    text = re.sub(r'\b[A-Z]{5}[0-9]{4}[A-Z]\b', '[PAN]', text)
    text = re.sub(r'\b\d{12,16}\b', '[CARD]', text)
    return text

# ---------------------------------------------------------------------
# DEMO DATA + PERSISTENCE
# No database is required: the demo account loads a seeded analysis so
# outputs are visible immediately, and the browser keeps the user's own
# results in localStorage. Save endpoints stay for API compatibility.
# ---------------------------------------------------------------------
def demo_transactions():
    """Deterministic sample transactions, dated relative to today."""
    rows = [
        # (days_ago, description, amount, type, method, category)
        (2, "Amazon.in order", 2499, "Debit", "Card", "Shopping"),
        (3, "Swiggy order", 640, "Debit", "UPI", "Food"),
        (4, "Salary credit", 85000, "Credit", "NEFT", "Salary"),
        (5, "Electricity bill BBPS", 1850, "Debit", "Auto Debit", "Bills"),
        (7, "Flipkart order", 3999, "Debit", "Card", "Shopping"),
        (9, "BigBasket groceries", 2750, "Debit", "UPI", "Groceries"),
        (11, "Zomato order", 820, "Debit", "UPI", "Food"),
        (13, "Metro card recharge", 500, "Debit", "UPI", "Travel"),
        (15, "Mobile recharge", 719, "Debit", "UPI", "Bills"),
        (17, "Myntra order", 1899, "Debit", "Card", "Shopping"),
        (19, "Netflix subscription", 649, "Debit", "Auto Debit", "Entertainment"),
        (21, "Petrol pump", 2000, "Debit", "Card", "Travel"),
        (24, "DMart groceries", 3200, "Debit", "Card", "Groceries"),
        (27, "Amazon.in order", 1599, "Debit", "Card", "Shopping"),
        (30, "Broadband bill", 999, "Debit", "Auto Debit", "Bills"),
        (33, "Salary credit", 85000, "Credit", "NEFT", "Salary"),
        (36, "Swiggy order", 560, "Debit", "UPI", "Food"),
        (39, "Croma electronics", 7499, "Debit", "Card", "Shopping"),
        (42, "Uber ride", 420, "Debit", "UPI", "Travel"),
        (45, "BigBasket groceries", 2400, "Debit", "UPI", "Groceries"),
        (48, "BookMyShow tickets", 900, "Debit", "Card", "Entertainment"),
        (52, "Electricity bill BBPS", 1720, "Debit", "Auto Debit", "Bills"),
        (56, "Zomato order", 745, "Debit", "UPI", "Food"),
        (60, "Amazon.in order", 2199, "Debit", "Card", "Shopping"),
        (64, "Salary credit", 85000, "Credit", "NEFT", "Salary"),
        (68, "DMart groceries", 2950, "Debit", "Card", "Groceries"),
        (72, "Petrol pump", 1800, "Debit", "Card", "Travel"),
        (76, "Mobile recharge", 719, "Debit", "UPI", "Bills"),
        (80, "Flipkart order", 2799, "Debit", "Card", "Shopping"),
        (84, "Swiggy order", 610, "Debit", "UPI", "Food"),
    ]
    today = datetime.now().date()
    return [
        {
            "date": (today - timedelta(days=d)).isoformat(),
            "time": "10:30",
            "description": desc,
            "amount": float(amount),
            "type": typ,
            "method": method,
            "category": category,
        }
        for d, desc, amount, typ, method, category in rows
    ]


def save_optimizer_analysis(input_payload, result_payload):
    return "demo-local"


def get_latest_optimizer_analysis():
    result = optimizer.analyze(100000, 40000, 24)
    return {
        "id": "demo",
        "created_at": datetime.utcnow().isoformat(),
        "input": {"item_cost": 100000, "cash": 40000, "tenure": 24},
        "result": result,
    }


def save_analysis(filename, path, transactions, summary):
    return "demo-local"


def get_latest_analysis():
    transactions = demo_transactions()
    return {
        "id": "demo",
        "filename": "sample-statement.pdf",
        "path": "",
        "created_at": datetime.utcnow().isoformat(),
        "transactions": transactions,
        "summary": summarize(transactions),
        "demo": True,
    }


# ---------------------------------------------------------------------
# IMAGE FALLBACK
# ---------------------------------------------------------------------
def pdf_page_to_image_b64(path, page_num):
    try:
        doc = fitz.open(path)
        page = doc.load_page(page_num - 1)
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
        b = pix.tobytes("png")
        import base64
        return base64.b64encode(b).decode("utf-8")
    except Exception as e:
        print("ERROR converting PDF to image:", e)
        return None


# ---------------------------------------------------------------------
# GEMINI PAGE PROCESSING (TEXT MODE)
# ---------------------------------------------------------------------
def gemini_process_text(page_num, text):
    prompt = f"""
Analyze page {page_num} of this bank statement and extract ALL transactions.

For each transaction return:
- date (YYYY-MM-DD)
- time (HH:MM or 00:00)
- description
- amount (float)
- type: Credit/Debit
- method: UPI/Card/NEFT/IMPS/Auto Debit/BBPS/Cash/Other
- category (use the 7-category system you defined)
Return ONLY a JSON array [].

PAGE TEXT:
{text}
"""
    payload = {
        "contents": [{ "parts": [{ "text": prompt }] }],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 4096,
            "responseMimeType": "application/json"
        }
    }

    try:
        result = gemini_post(payload, timeout=55)
        txt = result["candidates"][0]["content"]["parts"][0]["text"]
        if txt.startswith("["):
            return json.loads(txt)
        match = re.search(r"\[[\s\S]*\]", txt)
        return json.loads(match.group(0)) if match else []
    except Exception as e:
        print("Gemini parsing error:", e)
        return []


# ---------------------------------------------------------------------
# GEMINI PAGE PROCESSING (IMAGE MODE)
# ---------------------------------------------------------------------
def gemini_process_image(page_num, image_b64):
    prompt = f"""
Analyze this BANK STATEMENT PAGE IMAGE and return ALL transactions.
Format: JSON array only.
"""
    payload = {
        "contents": [{
            "parts": [
                {"text": prompt},
                {"inline_data": {"mime_type": "image/png", "data": image_b64}}
            ]
        }],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 4096,
            "responseMimeType": "application/json"
        }
    }

    try:
        result = gemini_post(payload, timeout=55)
        txt = result["candidates"][0]["content"]["parts"][0]["text"]
        if txt.startswith("["):
            return json.loads(txt)
        match = re.search(r"\[[\s\S]*\]", txt)
        return json.loads(match.group(0)) if match else []
    except:
        return []


# ---------------------------------------------------------------------
# COMBINE ALL TRANSACTIONS + SUMMARY
# ---------------------------------------------------------------------
def summarize(transactions):
    summary = {
        "total_credit": 0.0,
        "total_debit": 0.0,
        "net": 0.0,
        "category_summary": {},
        "monthly_summary": {},
    }
    if not transactions:
        return summary

    for tx in transactions:
        try:
            amount = float(tx.get("amount") or 0)
        except (TypeError, ValueError):
            amount = 0.0
        typ = str(tx.get("type") or "").lower()
        if typ == "credit":
            summary["total_credit"] += amount
        elif typ == "debit":
            summary["total_debit"] += amount
            category = tx.get("category") or "Other"
            summary["category_summary"][category] = (
                summary["category_summary"].get(category, 0.0) + amount
            )
            month = str(tx.get("date") or "")[:7]
            if len(month) == 7:
                summary["monthly_summary"][month] = (
                    summary["monthly_summary"].get(month, 0.0) + amount
                )

    summary["net"] = summary["total_credit"] - summary["total_debit"]
    summary["category_summary"] = dict(
        sorted(summary["category_summary"].items(), key=lambda x: x[1], reverse=True)
    )
    summary["monthly_summary"] = dict(sorted(summary["monthly_summary"].items()))
    return summary


@app.route("/recommend_cards", methods=["POST"])
def recommend_cards():
    data = request.get_json(silent=True) or {}
    category_summary = data.get("category_summary", {})

    if not category_summary:
        return jsonify({"error": "No category summary provided"}), 400

    # Load cards database
    with open(os.path.join(BASE_DIR, "cards.json"), "r") as f:
        cards = json.load(f)

    # Identify top spending category
    sorted_cats = sorted(category_summary.items(), key=lambda x: x[1], reverse=True)
    top_category = sorted_cats[0][0].lower()

    # Filter cards that match user spending category
    recommended = [
        card for card in cards
        if top_category in [c.lower() for c in card["best_for"]]
    ] or cards

    return jsonify({
        "top_category": top_category,
        "recommended_cards": recommended
    }), 200



# ---------------------------------------------------------------------
# ROUTE 1 - upload_pdf (kept for compatibility; stores to /tmp)
# The frontend now sends the file straight to /process_pdf in one
# request, which is what works on Vercel serverless.
# ---------------------------------------------------------------------
@app.route("/upload_pdf", methods=["POST"])
def upload_pdf():
    if "pdf" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    file = request.files["pdf"]
    filename = os.path.basename(file.filename or "statement.pdf")
    path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(path)
    return jsonify({
        "message": "PDF uploaded to temporary storage",
        "filename": filename,
        "path": path,
        "storage": "temp",
    })


# ---------------------------------------------------------------------
# ROUTE 2 - process_pdf (FULL AI ANALYSIS)
# Accepts either a multipart file upload (field name "pdf", used by the
# frontend) or the old JSON {"path": ...} form for local use.
# ---------------------------------------------------------------------
@app.route("/process_pdf", methods=["POST"])
def process_pdf():
    if not API_KEY:
        return jsonify({
            "error": "AI is not configured on the server yet (GEMINI_API_KEY missing). "
                     "The demo data and loan planner still work."
        }), 503

    local_path = None
    filename = "statement.pdf"
    try:
        if "pdf" in request.files and request.files["pdf"].filename:
            file = request.files["pdf"]
            filename = os.path.basename(file.filename)
            if not filename.lower().endswith(".pdf"):
                return jsonify({"error": "Please upload a PDF bank statement."}), 400
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf", dir=UPLOAD_FOLDER)
            file.save(tmp.name)
            local_path = tmp.name
        else:
            data = request.get_json(silent=True) or {}
            local_path = data.get("path")
            filename = os.path.basename(local_path or filename)
            if not local_path or not os.path.exists(local_path):
                return jsonify({"error": "PDF file not found. Please upload the file again."}), 400

        # Try TEXT extraction first, capped for serverless time limits.
        pages = extract_pages_text(local_path)[:MAX_PDF_PAGES]
        all_txn = []

        if pages and any(text.strip() for _, text in pages):
            for page_num, text in pages:
                if text.strip():
                    all_txn.extend(gemini_process_text(page_num, text))
        else:
            with fitz.open(local_path) as doc:
                for page_num in range(1, min(len(doc), MAX_PDF_PAGES) + 1):
                    img = pdf_page_to_image_b64(local_path, page_num)
                    if img:
                        all_txn.extend(gemini_process_image(page_num, img))

        if not all_txn:
            return jsonify({
                "error": "No transactions could be extracted from this PDF. "
                         "Try a clearer statement, or use the sample statement button."
            }), 422

        summary = summarize(all_txn)
        analysis_id = save_analysis(filename, "", all_txn, summary)
        return jsonify({
            "transactions": all_txn,
            "summary": summary,
            "analysis_id": analysis_id,
            "filename": filename,
            "storage_type": "temp",
            "cleanup_success": True,
            "message": "Analysis completed successfully. PDF deleted from storage.",
        })
    except Exception as e:
        return jsonify({"error": f"Processing failed: {str(e)}"}), 500
    finally:
        if local_path and os.path.exists(local_path):
            try:
                os.remove(local_path)
            except OSError:
                pass


# NEW: fetch latest persisted analysis
@app.route("/latest_analysis", methods=["GET"])
def latest_analysis():
    latest = get_latest_analysis()
    if not latest:
        return jsonify({"message": "No analysis found"}), 404
    return jsonify(latest), 200

# ---------------------------------------------------------------------
# ROOT & HEALTH CHECK
# ---------------------------------------------------------------------
@app.route("/")
def home():
    return jsonify({
        "status": "PayMitra Backend Running",
        "version": "1.0",
        "ai_configured": bool(API_KEY),
        "model": GEMINI_MODEL,
        "endpoints": {
            "health": "/health",
            "login": "/login",
            "sample_statement": "/sample_statement",
            "pdf_upload": "/upload_pdf",
            "pdf_process": "/process_pdf",
            "latest_analysis": "/latest_analysis",
            "recommend_cards": "/recommend_cards",
            "loan_advisor_ai": "/loan_advisor_ai",
            "future_advisor": "/future_advisor",
            "bestsplit": "/bestsplit",
        }
    }), 200

@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "message": "Backend running",
        "ai_configured": bool(API_KEY),
        "model": GEMINI_MODEL,
        "demo_email": DEMO_EMAIL,
    }), 200


# ---------------------------------------------------------------------
# DEMO LOGIN (credentials are shown on the website for recruiters)
# ---------------------------------------------------------------------
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    if email == DEMO_EMAIL.lower() and password == DEMO_PASSWORD:
        return jsonify({"ok": True, "email": DEMO_EMAIL, "token": "demo-session"}), 200
    return jsonify({"error": "Invalid demo credentials. Use the demo ID and password shown on the login page."}), 401


# ---------------------------------------------------------------------
# SAMPLE STATEMENT PDF (synthetic, safe to share; runs through the
# same AI extraction pipeline as a real upload)
# ---------------------------------------------------------------------
@app.route("/sample_statement")
def sample_statement():
    from flask import Response
    doc = fitz.open()
    page = doc.new_page()
    lines = [
        "PayMitra Sample Bank Statement",
        "Account: Demo User  XXXX1234",
        "",
        "Date        Description                 Amount      Type",
        "-" * 62,
    ]
    for tx in demo_transactions():
        lines.append(
            f"{tx['date']}  {tx['description']:<28} {tx['amount']:>9.2f}  {tx['type']}"
        )
    y = 60
    for line in lines:
        page.insert_text((40, y), line, fontsize=9, fontname="courier")
        y += 14
        if y > 800:
            page = doc.new_page()
            y = 60
    pdf_bytes = doc.tobytes()
    doc.close()
    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={"Content-Disposition": "attachment; filename=paymitra-sample-statement.pdf"},
    )


# ---------------------------------------------------------------------
# Currently Not In Use - Optimizer Analysis Persistence Routes
# These routes save/retrieve bestsplit optimization results
# Not currently used by frontend
# ---------------------------------------------------------------------
@app.route("/save_optimizer_analysis", methods=["POST"])
def save_optimizer_analysis_route():
    data = request.json or {}
    input_payload = data.get("input") or {}
    result_payload = data.get("result") or {}
    analysis_id = save_optimizer_analysis(input_payload, result_payload)
    if not analysis_id:
        return jsonify({"error": "Failed to save optimizer analysis"}), 500
    return jsonify({"analysis_id": analysis_id}), 200

@app.route("/latest_optimizer_analysis", methods=["GET"])
def latest_optimizer_analysis():
    latest = get_latest_optimizer_analysis()
    if not latest:
        return jsonify({"message": "No optimizer analysis found"}), 404
    return jsonify(latest), 200

# ---------------------------------------------------------------------
# GEMINI-POWERED LOAN ADVISOR & OFFERS
# ---------------------------------------------------------------------
def gemini_process_load_advise(loan_amount, cash_available, tenure_months, bank_account, categories, monthly):
    """
    Generate AI-powered loan advice using Gemini
    """
    try:
        net_financed = max(float(loan_amount or 0) - float(cash_available or 0), 0.0)
        tenure = int(tenure_months or 0)
        emi = int(net_financed / tenure) if tenure > 0 else int(net_financed)
        
        prompt = f"""
You are a personal finance advisor in India.

Task: Provide actionable loan repayment and savings advice.

STRICT OUTPUT FORMAT (JSON only):
{{
  "overview": "string (1-2 sentences, advice summary)",
  "emi": integer (monthly EMI in INR),
  "est_benefit": integer (total estimated annual benefit in INR),
  "actions": ["string", ...],  // 3-5 action items
  "suggested_products": [
    {{
      "bank": "string",
      "product": "string",
      "reason": "string",
      "categories": ["string", ...],
      "est_annual_benefit": integer
    }}
  ]
}}

INPUTS:
- loan_amount: ₹{int(loan_amount or 0)}
- cash_available: ₹{int(cash_available or 0)}
- net_financed: ₹{int(net_financed)}
- tenure_months: {tenure}
- emi: ₹{emi}
- preferred_bank: {bank_account}
- spending_categories: {json.dumps(categories or {}, ensure_ascii=False)}
- monthly_summary: {json.dumps(monthly or {}, ensure_ascii=False)}

GUIDANCE:
- Recommend using existing card for top categories
- Suggest auto-sweep FD for idle cash
- Provide realistic benefit estimates (2-5% of annual EMI payments)
- Keep language simple and actionable
"""
        
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.3,
                "maxOutputTokens": 2048,
                "responseMimeType": "application/json"
            }
        }
        
        result = gemini_post(payload, timeout=45)
        
        txt = result["candidates"][0]["content"]["parts"][0]["text"]
        
        if txt.strip().startswith("{"):
            return json.loads(txt)
        
        # Try to extract JSON from response
        match = re.search(r"\{[\s\S]*\}", txt)
        if match:
            return json.loads(match.group(0))
        
        return None
        
    except Exception as e:
        print("gemini_process_load_advise error:", e)
        return None


def gemini_generate_offers(loan_amount, cash_available, tenure_months, bank_account, categories):
    try:
        net_financed = max(float(loan_amount or 0) - float(cash_available or 0), 0.0)
        tenure = int(tenure_months or 0)
        prompt = f"""
You are an Indian personal finance concierge.
Task: List CURRENT AVAILABLE OFFERS relevant to the user's loan and card situation.

STRICT OUTPUT:
Return ONLY a JSON array of 3–6 offers with this schema:
[
  {{
    "provider": "string",        // bank or card issuer or portal
    "title": "string",           // concise offer title
    "type": "credit_card|cashback|emi|savings|reward",
    "eligibility": "string",     // who qualifies
    "valid_till": "YYYY-MM-DD",  // best guess if unknown, use null
    "benefits": ["string", ...],
    "estimated_value": integer,   // INR annualized or total benefit, conservative
    "link": "string|null"        // official page if known, else null
  }}
]
- All currency values MUST be integers.
- Include at least one offer from the preferred_bank if relevant.
- Ground offers to user categories when provided (e.g., online, shopping, fuel, dining).
- Prefer widely known evergreen offers or typical bank reward constructs.

INPUTS:
- loan_amount: ₹{int(loan_amount or 0)}
- cash_available: ₹{int(cash_available or 0)}
- net_financed: ₹{int(net_financed)}
- tenure_months: {tenure}
- preferred_bank: {bank_account}
- top_categories: {json.dumps(categories or {}, ensure_ascii=False)}

GUIDANCE:
- Examples of typical offers: welcome bonus, milestone spends, fuel surcharge waiver, bill payment cashback, online portal rewards, EMI low-interest campaign.
- Use conservative estimates for benefit: online/shopping 1.5–5%, dining 1–3%, fuel 0.75–1%.
- Avoid hallucinating specific URLs; if unsure, set link to null.
"""
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.2,
                "maxOutputTokens": 2048,
                "responseMimeType": "application/json"
            }
        }
        result = gemini_post(payload, timeout=45)
        txt = None
        try:
            txt = result["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            txt = None
        if txt:
            if txt.strip().startswith("["):
                return json.loads(txt)
            m = re.search(r"\[[\s\S]*\]", txt)
            if m:
                return json.loads(m.group(0))
        return []
    except Exception as e:
        print("gemini_generate_offers error:", e)
        return []


@app.route("/loan_advisor_ai", methods=["POST"])
def loan_advisor_ai():
    try:
        data = request.json or {}
        loan_amount = float(data.get("loanAmount", 0) or 0)
        cash_available = float(data.get("cashAvailable", 0) or 0)
        tenure_months = int(data.get("tenureMonths", 0) or 0)
        bank_account = str(data.get("ownedCardBank", "")).strip()
        summary = data.get("summary") or {}
        categories = summary.get("category_summary", {}) if isinstance(summary, dict) else {}
        monthly = summary.get("monthly_summary", {}) if isinstance(summary, dict) else {}

        advisor = gemini_process_load_advise(loan_amount, cash_available, tenure_months, bank_account, categories, monthly)
        offers = gemini_generate_offers(loan_amount, cash_available, tenure_months, bank_account, categories)

        # Fallback if model fails
        net_financed = max(loan_amount - cash_available, 0)
        emi = int(net_financed / tenure_months) if tenure_months > 0 else int(net_financed)
        if not advisor:
            advisor = {
                "overview": "Use your existing card for online/shopping categories and allocate a fixed EMI each month. Consider auto-sweep FDs for idle cash.",
                "emi": emi,
                "est_benefit": int(emi * 12 * 0.03),
                "actions": [
                    "Fix a monthly EMI allocation equal to EMI",
                    "Enable auto-sweep FD on savings to earn interest",
                    "Route eligible spends through cashback/reward categories",
                    "Consolidate bill payments on a single portal to track rewards",
                ],
                "suggested_products": [
                    {
                        "bank": bank_account or "Your Bank",
                        "product": "Savings + Auto-sweep FD",
                        "reason": "Higher yield on idle balances while paying EMI",
                        "categories": ["savings", "online", "shopping"],
                        "est_annual_benefit": int(emi * 12 * 0.02)
                    }
                ]
            }

        # Attach offers or fallback offers
        if not offers:
            offers = [
                {
                    "provider": bank_account or "Your Bank",
                    "title": "Bill payment cashback",
                    "type": "cashback",
                    "eligibility": "Active savings/credit card users",
                    "valid_till": None,
                    "benefits": ["1-2% cashback on utility/bill payments", "Waiver on convenience fees on select portals"],
                    "estimated_value": int(emi * 12 * 0.01),
                    "link": None
                },
                {
                    "provider": bank_account or "Your Bank",
                    "title": "Fuel surcharge waiver",
                    "type": "reward",
                    "eligibility": "Select bank cards",
                    "valid_till": None,
                    "benefits": ["1% fuel surcharge waiver at partner pumps"],
                    "estimated_value": int(emi * 12 * 0.005),
                    "link": None
                }
            ]
        advisor["available_offers"] = offers

        return jsonify({"loan_advisor": advisor}), 200
    except Exception as e:
        print("loan_advisor_ai error:", e)
        # Graceful fallback
        loan_amount = float((request.json or {}).get("loanAmount", 0) or 0)
        cash_available = float((request.json or {}).get("cashAvailable", 0) or 0)
        tenure_months = int((request.json or {}).get("tenureMonths", 0) or 0)
        bank_account = str((request.json or {}).get("ownedCardBank", "")).strip()
        net_financed = max(loan_amount - cash_available, 0)
        emi = int(net_financed / tenure_months) if tenure_months > 0 else int(net_financed)
        fallback = {
            "overview": "Allocate a fixed EMI each month and maximize rewards on your top spend categories.",
            "emi": emi,
            "est_benefit": int(emi * 12 * 0.03),
            "actions": [
                "Automate EMI payment from a dedicated account",
                "Enable auto-sweep FD for idle funds",
                "Use card on categories with best rewards",
                "Review statements quarterly to optimize",
            ],
            "suggested_products": [
                {
                    "bank": bank_account or "Your Bank",
                    "product": "Savings + Auto-sweep FD",
                    "reason": "Conservative yield on idle balances",
                    "categories": ["savings"],
                    "est_annual_benefit": int(emi * 12 * 0.02)
                }
            ],
            "available_offers": [
                {
                    "provider": bank_account or "Your Bank",
                    "title": "Utility bill cashback",
                    "type": "cashback",
                    "eligibility": "Payments via bank app/card",
                    "valid_till": None,
                    "benefits": ["Up to 1% on BBPS/utility payments"],
                    "estimated_value": int(emi * 12 * 0.01),
                    "link": None
                }
            ]
        }
        return jsonify({"loan_advisor": fallback}), 200





# ---------------------------------------------------------------------
# FUTURE ADVISOR (Gemini) - powers the Future page recommendation cards
# ---------------------------------------------------------------------
def future_fallback(profile, purchase, financial):
    amount = float(purchase.get("amount") or 0)
    cash = float(profile.get("cash") or 0)
    cards = (financial or {}).get("creditCards") or []
    emis = (financial or {}).get("emiProviders") or []
    recs = []
    if cash >= amount and amount > 0:
        recs.append({
            "method": "Pay in full from cash", "provider": "Your savings",
            "type": "cash", "netCost": amount, "totalCost": amount, "savings": 0,
            "breakdown": "No interest, no fees. Keep an emergency buffer aside.",
            "pros": ["Zero interest", "No debt"], "cons": ["Reduces liquid cash"],
            "reasoning": "Your available cash covers the purchase.",
            "actionRequired": "Pay directly and rebuild savings next month.",
        })
    for card in cards[:3]:
        cashback = amount * float(card.get("cashback") or 0) / 100
        fee = float(card.get("annualFee") or 0)
        net = amount - cashback + fee
        recs.append({
            "method": f"Credit card + full repayment", "provider": card.get("name", "Card"),
            "type": "card", "netCost": round(net), "totalCost": round(net),
            "savings": round(max(amount - net, 0)),
            "breakdown": f"Cashback {round(cashback)} minus annual fee {round(fee)}.",
            "pros": ["Cashback/rewards", "Up to 50 days interest-free"],
            "cons": ["Interest is high if not repaid in full"],
            "reasoning": "Best when you repay the full bill on time.",
            "actionRequired": "Pay with card, set autopay for full amount.",
        })
    for emi in emis[:3]:
        rate = float(emi.get("interestRate") or 12)
        months = 12
        interest = amount * rate / 100
        fee = amount * float(emi.get("processingFee") or 0) / 100
        total = amount + interest + fee
        recs.append({
            "method": f"EMI over {months} months", "provider": emi.get("name", "EMI"),
            "type": "emi", "netCost": round(total), "totalCost": round(total),
            "savings": 0,
            "breakdown": f"Interest {round(interest)} + processing fee {round(fee)} at {rate}% p.a.",
            "pros": ["Spreads the cost", "Keeps cash liquid"],
            "cons": ["You pay interest", "Monthly commitment"],
            "reasoning": "Useful when cash is tight but income is steady.",
            "actionRequired": "Check eligibility and total payable before confirming.",
        })
    return recs[:7]


@app.route("/future_advisor", methods=["POST"])
def future_advisor():
    data = request.get_json(silent=True) or {}
    profile = data.get("userProfile") or {}
    purchase = data.get("purchaseDetails") or {}
    financial = data.get("financialData") or {}
    if not purchase.get("amount"):
        return jsonify({"error": "Purchase amount is required"}), 400

    if API_KEY:
        prompt = f"""
You are a personal finance advisor in India.
Return ONLY a JSON array of exactly 7 purchase recommendations.
Each item must have: method, provider, type (cash|card|emi), netCost (integer INR),
totalCost (integer INR), savings (integer INR), breakdown, pros (array of strings),
cons (array of strings), reasoning, actionRequired.
User profile: {json.dumps(profile)}
Purchase: {json.dumps(purchase)}
Banks/cards/EMI data: {json.dumps(financial)}
Base every number on the data given. Keep language simple.
"""
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.3,
                "maxOutputTokens": 4096,
                "responseMimeType": "application/json",
            },
        }
        try:
            result = gemini_post(payload, timeout=45)
            txt = result["candidates"][0]["content"]["parts"][0]["text"]
            match = re.search(r"\[[\s\S]*\]", txt)
            recs = json.loads(match.group(0)) if match else []
            clean = [r for r in recs if isinstance(r, dict) and (r.get("netCost") or r.get("totalCost"))]
            if clean:
                return jsonify({"recommendations": clean[:7], "source": "gemini"}), 200
        except Exception as e:
            print("future_advisor gemini error:", e)

    return jsonify({
        "recommendations": future_fallback(profile, purchase, financial),
        "source": "fallback",
    }), 200


if __name__ == "__main__":
    # Get port from environment variable (Cloud Run compatibility)
    port = int(os.environ.get("PORT", 5000))
    # Bind to 0.0.0.0 for Cloud Run
    app.run(host="0.0.0.0", port=port, debug=False)
