import { create } from "zustand";
import { persist } from "zustand/middleware";

export const useAnalysisStore = create(
    persist(
        (set) => ({
            pdfFile: null,
            pdfPath: "",
            transactions: [],
            summary: null,
            cardRecs: null,
            status: "",
            loading: false,

            setState: (data) => set((state) => ({ ...state, ...data })),
            reset: () =>
                set({
                    pdfFile: null,
                    pdfPath: "",
                    transactions: [],
                    summary: null,
                    cardRecs: null,
                    status: "",
                    loading: false
                }),
        }),
        {
            name: "paymitra-analysis",
            partialize: (state) => ({
                transactions: state.transactions,
                summary: state.summary,
                cardRecs: state.cardRecs,
            }),
        }
    )
);
