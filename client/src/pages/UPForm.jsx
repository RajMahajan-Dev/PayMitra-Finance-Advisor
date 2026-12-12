import React, { useEffect } from "react";
import { API_URL } from "../utils/api";
import UploadFile from "../components/UploadFile";
import SpendingPieChart from "../components/SpendingPieChart";
import MonthlyLineChart from "../components/MonthlyLineChart";
import LoadingSpinner from "../components/LoadingSpinner";
import { useAnalysisStore } from "../store/useAnalysisStore";
import MaskedChartPlaceholder from "../components/MaskedChartPlaceholder";
import WeeklyDebitCreditChart from "../components/WeeklyDebitCreditChart";
import WeeklyCategoryTrendChart from "../components/WeeklyCategoryTrendChart";


const UPform = () => {
    const {
        pdfFile,
        pdfPath,
        storageType,
        transactions,
        summary,
        cardRecs,
        status,
        loading,
        setState,
        reset,
    } = useAnalysisStore();

    // Load demo analysis on mount if the user has no saved analysis yet
    useEffect(() => {
        if (transactions && transactions.length > 0) return;
        (async () => {
            try {
                const res = await fetch(`${API_URL}/latest_analysis`);
                if (!res.ok) return; // no analysis yet
                const data = await res.json();
                setState({
                    transactions: data.transactions || [],
                    summary: data.summary || null,
                    pdfPath: data.path || "",
                    status: "Showing demo analysis. Upload your statement or try the sample.",
                });
            } catch (e) {
                // ignore if backend not running
            }
        })();
    }, [setState]);

    // ===========================
    // FILE SELECT
    // ===========================
    const handleFileSelect = (file) => {
        setState({
            pdfFile: file,
            status: "",
            transactions: [],
            summary: null,
            pdfPath: "",
            storageType: "temp",
            cardRecs: null,
        });
    };

    // ===========================
    // SINGLE ACTION — Upload then Analyze
    // ===========================
    const handleAnalyze = async () => {
        // Require a chosen file or an existing path
        if (!pdfFile && !pdfPath) {
            setState({ status: "Please choose a PDF first." });
            return;
        }

        if (!pdfFile) {
            setState({ status: "Please choose a PDF first, or use the sample statement." });
            return;
        }

        setState({
            loading: true,
            status: "Analyzing PDF using AI...",
        });

        try {
            const formData = new FormData();
            formData.append("pdf", pdfFile);
            const res = await fetch(`${API_URL}/process_pdf`, {
                method: "POST",
                body: formData,
            });
            const data = await res.json();

            if (res.ok) {
                const statusMessage = data.cleanup_success 
                    ? "✅ Analysis complete! PDF processed and deleted from storage."
                    : "✅ Analysis complete! (Note: Storage cleanup may have failed)";
                
                setState({
                    transactions: data.transactions,
                    summary: data.summary,
                    status: statusMessage,
                    loading: false,
                });
                console.log(`✓ Analysis completed for ${data.filename}`);
            } else {
                setState({ 
                    status: "❌ Processing failed: " + (data.error || "Unknown error"),
                    loading: false 
                });
            }
        } catch (err) {
            console.error("Backend error:", err);
            setState({ 
                status: "❌ Error contacting backend. Please check your connection.",
                loading: false 
            });
        }
    };


    // Sample statement: fetch the synthetic PDF, run it through the
    // same AI pipeline as a real upload.
    const handleSample = async () => {
        setState({ loading: true, status: "Fetching sample statement..." });
        try {
            const res = await fetch(`${API_URL}/sample_statement`);
            if (!res.ok) throw new Error("Sample statement unavailable");
            const blob = await res.blob();
            const file = new File([blob], "paymitra-sample-statement.pdf", { type: "application/pdf" });
            setState({ pdfFile: file, status: "Analyzing sample statement using AI..." });
            const formData = new FormData();
            formData.append("pdf", file);
            const analyzeRes = await fetch(`${API_URL}/process_pdf`, { method: "POST", body: formData });
            const data = await analyzeRes.json();
            if (analyzeRes.ok) {
                setState({
                    transactions: data.transactions,
                    summary: data.summary,
                    status: "✅ Sample analysis complete! This output was generated by AI from the sample PDF.",
                    loading: false,
                });
            } else {
                setState({ status: "❌ " + (data.error || "Sample analysis failed"), loading: false });
            }
        } catch (err) {
            setState({ status: "❌ Error contacting backend. Please check your connection.", loading: false });
        }
    };

    const downloadReport = (kind) => {
        if (!transactions || transactions.length === 0) return;
        let content, filename, type;
        if (kind === "csv") {
            const rows = [["date", "description", "category", "method", "type", "amount"]];
            transactions.forEach((t) => rows.push([t.date, `"${(t.description || "").replace(/"/g, '""')}"`, t.category, t.method, t.type, t.amount]));
            content = rows.map((r) => r.join(",")).join("\n");
            filename = "paymitra-transactions.csv"; type = "text/csv";
        } else {
            content = JSON.stringify({ summary, transactions }, null, 2);
            filename = "paymitra-report.json"; type = "application/json";
        }
        const url = URL.createObjectURL(new Blob([content], { type }));
        const a = document.createElement("a");
        a.href = url; a.download = filename; a.click();
        URL.revokeObjectURL(url);
    };

    // ===========================
    // STEP 3 — Card Recommendations
    // ===========================
    const handleGetCards = async () => {
        if (!summary) {
            setState({ status: "Run analysis first." });
            return;
        }

        setState({
            loading: true,
            status: "Finding best cards for your spending...",
        });

        try {
            const res = await fetch(`${API_URL}/recommend_cards`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    category_summary: summary.category_summary,
                }),
            });

            const data = await res.json();

            if (res.ok) {
                setState({
                    cardRecs: data,
                    status: "Recommendations ready!",
                });
            } else {
                setState({ status: "Unable to fetch recommendations." });
            }
        } catch (err) {
            setState({ status: "Backend error." });
        }

        setState({ loading: false });
    };

    // Simple stats row for persistence UX
    const totals = summary ? {
        total_debit: summary.total_debit || 0,
        total_credit: summary.total_credit || 0,
        net: (summary.total_credit || 0) - (summary.total_debit || 0),
        count: (transactions || []).length,
    } : null;

    return (
        <div className=" font-roboto min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50  ">
        <div className="mx-auto p-6">

            {/* LOADING OVERLAY */}
            {loading && (
                <div className="fixed inset-0 bg-black/30 backdrop-blur-sm flex flex-col items-center justify-center z-50">
                    <LoadingSpinner />
                    <p className="mt-4 text-gray-200 text-lg font-medium animate-textfade">
                        {status}
                    </p>
                </div>
            )}


            {/* HEADER */}
            {/* <h1 className="text-3xl font-bold mb-6 text-gray-800 dark:text-gray-100">
                Financial Statement Analyzer
            </h1> */}

            {/* Stats row */}
            {/* {totals && (
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                    <div className="bg-white dark:bg-gray-900 rounded-xl shadow p-4">
                        <div className="text-xs text-gray-500">Total Debit</div>
                        <div className="text-xl font-semibold">₹{totals.total_debit.toFixed(2)}</div>
                    </div>
                    <div className="bg-white dark:bg-gray-900 rounded-xl shadow p-4">
                        <div className="text-xs text-gray-500">Total Credit</div>
                        <div className="text-xl font-semibold">₹{totals.total_credit.toFixed(2)}</div>
                    </div>
                    <div className="bg-white dark:bg-gray-900 rounded-xl shadow p-4">
                        <div className="text-xs text-gray-500">Net</div>
                        <div className="text-xl font-semibold">₹{totals.net.toFixed(2)}</div>
                    </div>
                    <div className="bg-white dark:bg-gray-900 rounded-xl shadow p-4">
                        <div className="text-xs text-gray-500">Transactions</div>
                        <div className="text-xl font-semibold">{totals.count}</div>
                    </div>
                </div>
            )} */}

<div className="bg-white border-b border-slate-200 mb-5">
<div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
<div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
                Finance Tracker
              </h1>
              </div>
              </div>
</div>


            {/* MAIN UPLOAD CARD */}
            <div className="bg-white dark:bg-gray-900 rounded-2xl shadow p-10 flex flex-col gap-6">

                {/* FULL WIDTH UPLOAD BOX */}
                <div className="w-full">
                    <UploadFile onFileSelect={handleFileSelect} big />
                </div>

                {/* Single action button */}
                <div className="flex flex-wrap gap-3 justify-center">
                <button
                    onClick={handleAnalyze}
                    className="px-6 py-3 rounded-xl bg-black hover:bg-black text-white font-semibold shadow transition-all"
                >
                     Track Spendings
                </button>
                <button
                    onClick={handleSample}
                    className="px-6 py-3 rounded-xl bg-yellow-400 hover:bg-yellow-500 text-black font-semibold shadow transition-all"
                >
                     Try Sample Statement
                </button>
                {transactions && transactions.length > 0 && (
                    <>
                    <button onClick={() => downloadReport("csv")} className="px-6 py-3 rounded-xl bg-white border border-gray-300 text-gray-800 font-semibold shadow transition-all">
                         Download CSV
                    </button>
                    <button onClick={() => downloadReport("json")} className="px-6 py-3 rounded-xl bg-white border border-gray-300 text-gray-800 font-semibold shadow transition-all">
                         Download Report
                    </button>
                    </>
                )}
                </div>

                {status && (
                    <p className="text-center mt-2 text-gray-500 dark:text-gray-300 text-sm">
                        {status}
                    </p>
                )}
            </div>


            {/* ACTION BUTTONS */}
            <div className="mt-6 flex gap-4">
                <button
                    onClick={handleGetCards}
                    className="px-6 py-3 rounded-xl bg-black hover:bg-black text-white font-semibold shadow transition-all"
                >
                     Recommend Best Credit Cards
                </button>
            </div>

            {/* RESULTS GRID */}

            <div className="mt-10 grid grid-cols-1 lg:grid-cols-2 gap-6">

                {/* PIE CHART */}
                {summary?.category_summary ? (
                    <div className="bg-white dark:bg-gray-900 rounded-xl shadow p-4 h-[360px]">
                        <h2 className="text-lg font-semibold mb-2">Spending Breakdown</h2>
                        <SpendingPieChart data={summary.category_summary} />
                    </div>
                ) : (
                    <MaskedChartPlaceholder title="Spending Breakdown" />
                )}

                {/* RIGHT COLUMN: Monthly trend */}
                {summary?.monthly_summary ? (
                    <div className="bg-white dark:bg-gray-900 rounded-xl shadow p-4 h-[360px]">
                        <h2 className="text-lg font-semibold mb-2">Monthly Spending Trend</h2>
                        <MonthlyLineChart data={summary.monthly_summary} />
                    </div>
                ) : (
                    <MaskedChartPlaceholder title="Monthly Spending Trend" />
                )}
            </div>

            {/* FULL-WIDTH WEEKLY CHART */}
            <div className="mt-6">
                {(transactions && transactions.length > 0) ? (
                    <div className="bg-white dark:bg-gray-900 rounded-xl shadow p-4 h-[360px] w-full">
                        <h2 className="text-lg font-semibold mb-2">Weekly Debit vs Credit</h2>
                        <WeeklyDebitCreditChart transactions={transactions} />
                    </div>
                ) : (
                    <MaskedChartPlaceholder title="Weekly Debit vs Credit" />
                )}
            </div>

            {/* TRANSACTIONS TABLE */}
            {transactions && transactions.length > 0 && (
                <div className="mt-6 bg-white dark:bg-gray-900 rounded-xl shadow p-6 overflow-x-auto">
                    <h2 className="text-xl font-semibold mb-4">
                        Transactions ({transactions.length})
                    </h2>
                    <table className="w-full text-sm">
                        <thead>
                            <tr className="text-left border-b">
                                <th className="py-2 pr-4">Date</th>
                                <th className="py-2 pr-4">Description</th>
                                <th className="py-2 pr-4">Category</th>
                                <th className="py-2 pr-4">Method</th>
                                <th className="py-2 pr-4">Type</th>
                                <th className="py-2 text-right">Amount</th>
                            </tr>
                        </thead>
                        <tbody>
                            {transactions.slice(0, 50).map((t, i) => (
                                <tr key={i} className="border-b last:border-0">
                                    <td className="py-2 pr-4 whitespace-nowrap">{t.date}</td>
                                    <td className="py-2 pr-4">{t.description}</td>
                                    <td className="py-2 pr-4">{t.category}</td>
                                    <td className="py-2 pr-4">{t.method}</td>
                                    <td className={`py-2 pr-4 font-medium ${t.type === "Credit" ? "text-emerald-600" : "text-rose-600"}`}>{t.type}</td>
                                    <td className="py-2 text-right whitespace-nowrap">₹{Number(t.amount || 0).toLocaleString("en-IN")}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}

            {/* CARD RECOMMENDATIONS */}
            {cardRecs && (
                <div className="mt-6 bg-white dark:bg-gray-900 rounded-xl shadow p-6">
                    <h2 className="text-xl font-semibold mb-4">
                        Best Cards for Your Spending ({cardRecs.top_category})
                    </h2>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        {cardRecs.recommended_cards.map((card, idx) => (
                            <div key={idx} className="p-4 border rounded-xl bg-gray-50 dark:bg-gray-800 shadow-sm">
                                <h3 className="font-bold text-lg">{card.bank} — {card.name}</h3>
                                <p className="mt-1 text-sm text-gray-600 dark:text-gray-300">
                                    {card.description}
                                </p>
                            </div>
                        ))}
                    </div>
                </div>
            )}
        </div>
        </div>
    );
};

export default UPform;


