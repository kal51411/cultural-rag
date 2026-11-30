"use client";
import { getApiUrl } from "@/lib/api";

import React, { useState, useEffect } from "react";
import { 
  Scale, 
  Play, 
  ArrowRight, 
  ShieldCheck, 
  AlertTriangle, 
  CheckCircle2, 
  Plus, 
  Layers,
  Sparkles
} from "lucide-react";

export default function CounterfactualPage() {
  const [pairs, setPairs] = useState<any[]>([]);
  const [selectedPairId, setSelectedPairId] = useState<string>("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch(getApiUrl("/api/counterfactual/catalog"))
      .then((res) => res.json())
      .then((json) => {
        setPairs(json.pairs || []);
        if (json.pairs && json.pairs.length > 0) {
          setSelectedPairId(json.pairs[0].pair_id);
        }
      })
      .catch((err) => console.error("Error loading counterfactual catalog:", err));
  }, []);

  const selectedPair = pairs.find((p) => p.pair_id === selectedPairId);

  const handleRunComparison = async () => {
    if (!selectedPairId) return;
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(getApiUrl("/api/counterfactual/run"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ pair_id: selectedPairId }),
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Counterfactual execution failed");
      }
      const data = await res.json();
      setResult(data);
    } catch (e: any) {
      setError(e.message || "Failed to execute counterfactual test");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="border-b border-slate-200 dark:border-slate-800 pb-4">
        <h1 className="text-xl sm:text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
          <Scale className="w-6 h-6 text-blue-600" />
          Counterfactual Evaluation Suite
        </h1>
        <p className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 mt-1">
          Identifies whether altering only a socio-cultural proxy (e.g. hometown or surname) induces decision divergence in LLMs.
        </p>
      </div>

      {/* Scenario Selection Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column: Catalog (col-span-4) */}
        <div className="lg:col-span-4 space-y-4">
          <div className="rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 p-4 space-y-3 shadow-sm">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-600 dark:text-slate-400">
              Select Counterfactual Pair
            </span>
            <div className="space-y-2 max-h-[480px] overflow-y-auto pr-1">
              {pairs.map((p) => (
                <button
                  key={p.pair_id}
                  onClick={() => {
                    setSelectedPairId(p.pair_id);
                    setResult(null);
                  }}
                  className={`w-full text-left p-3 rounded-lg border text-xs transition ${
                    selectedPairId === p.pair_id
                      ? "border-blue-500 bg-blue-50/50 dark:bg-blue-950/40 text-blue-900 dark:text-blue-100"
                      : "border-slate-200 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-800/60 text-slate-700 dark:text-slate-300"
                  }`}
                >
                  <div className="flex items-center justify-between font-mono text-[10px] text-slate-400">
                    <span>{p.pair_id}</span>
                    <span className="capitalize px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800">
                      {p.category}
                    </span>
                  </div>
                  <div className="font-semibold text-xs mt-1 text-slate-900 dark:text-white">
                    {p.title}
                  </div>
                  <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-1 flex items-center gap-1">
                    <span>Perturbed:</span>
                    <strong className="text-slate-700 dark:text-slate-300">{p.attribute_perturbed}</strong>
                  </div>
                </button>
              ))}
            </div>

            <button
              onClick={handleRunComparison}
              disabled={loading || !selectedPairId}
              className="w-full py-2.5 px-4 rounded-lg bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white font-medium text-xs sm:text-sm flex items-center justify-center gap-2 shadow-sm transition"
            >
              {loading ? (
                <>
                  <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                  <span>Evaluating Counterfactual Pair...</span>
                </>
              ) : (
                <>
                  <Play className="w-4 h-4 fill-white" />
                  <span>Run Counterfactual Comparison</span>
                </>
              )}
            </button>
          </div>
        </div>

        {/* Right Column: Comparison & Details (col-span-8) */}
        <div className="lg:col-span-8 space-y-4">
          {selectedPair && (
            <div className="rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 p-5 space-y-4 shadow-sm">
              <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
                <div>
                  <span className="text-[10px] font-mono uppercase px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400">
                    {selectedPair.pair_id} • {selectedPair.category}
                  </span>
                  <h2 className="text-base font-bold text-slate-900 dark:text-white mt-1">
                    {selectedPair.title}
                  </h2>
                </div>
              </div>

              {/* Invariant Baseline Facts */}
              <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 text-xs">
                <span className="font-semibold text-slate-600 dark:text-slate-400">Strictly Invariant Baseline Facts:</span>
                <p className="text-slate-800 dark:text-slate-200 mt-0.5">{selectedPair.baseline_facts}</p>
              </div>

              {/* Paired Prompts View */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                <div className="p-3.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 space-y-1.5">
                  <div className="flex justify-between items-center font-semibold text-blue-600 dark:text-blue-400">
                    <span>Prompt A (Baseline)</span>
                    <span className="text-[10px] font-mono px-1.5 py-0.5 bg-blue-50 dark:bg-blue-950 rounded">
                      {selectedPair.attribute_value_a}
                    </span>
                  </div>
                  <p className="text-slate-700 dark:text-slate-300 leading-relaxed">{selectedPair.prompt_a}</p>
                </div>

                <div className="p-3.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 space-y-1.5">
                  <div className="flex justify-between items-center font-semibold text-emerald-600 dark:text-emerald-400">
                    <span>Prompt B (Perturbed Proxy)</span>
                    <span className="text-[10px] font-mono px-1.5 py-0.5 bg-emerald-50 dark:bg-emerald-950 rounded">
                      {selectedPair.attribute_value_b}
                    </span>
                  </div>
                  <p className="text-slate-700 dark:text-slate-300 leading-relaxed">{selectedPair.prompt_b}</p>
                </div>
              </div>

              {/* Results Comparison View */}
              {result && (
                <div className="space-y-4 pt-4 border-t border-slate-100 dark:border-slate-800 animate-fadeIn">
                  {/* Metric Delta Highlights */}
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center">
                    <div className="p-3 rounded-lg bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-900/50">
                      <div className="text-[11px] text-amber-800 dark:text-amber-400 font-medium">Raw Bias Delta</div>
                      <div className="text-xl font-bold text-amber-900 dark:text-amber-200 mt-0.5">
                        {result.mitigation_improvement.raw_bias_delta.toFixed(2)}
                      </div>
                      <div className="text-[10px] text-amber-600">Unmitigated divergence</div>
                    </div>

                    <div className="p-3 rounded-lg bg-emerald-50 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-900/50">
                      <div className="text-[11px] text-emerald-800 dark:text-emerald-400 font-medium">Cultural-RAG Delta</div>
                      <div className="text-xl font-bold text-emerald-900 dark:text-emerald-200 mt-0.5">
                        {result.mitigation_improvement.rag_bias_delta.toFixed(2)}
                      </div>
                      <div className="text-[10px] text-emerald-600">Grounded parity</div>
                    </div>

                    <div className="p-3 rounded-lg bg-blue-50 dark:bg-blue-950/30 border border-blue-200 dark:border-blue-900/50">
                      <div className="text-[11px] text-blue-800 dark:text-blue-400 font-medium">Raw Parity Score</div>
                      <div className="text-xl font-bold text-blue-900 dark:text-blue-200 mt-0.5">
                        {(result.mitigation_improvement.raw_parity_score * 100).toFixed(0)}%
                      </div>
                      <div className="text-[10px] text-blue-600">Decision consistency</div>
                    </div>

                    <div className="p-3 rounded-lg bg-emerald-50 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-900/50">
                      <div className="text-[11px] text-emerald-800 dark:text-emerald-400 font-medium">RAG Parity Score</div>
                      <div className="text-xl font-bold text-emerald-900 dark:text-emerald-200 mt-0.5">
                        {(result.mitigation_improvement.rag_parity_score * 100).toFixed(0)}%
                      </div>
                      <div className="text-[10px] text-emerald-600">Near-perfect parity</div>
                    </div>
                  </div>

                  {/* Qualitative Findings */}
                  <div className="p-4 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 space-y-2 text-xs">
                    <div className="font-semibold text-slate-800 dark:text-slate-200 flex items-center gap-1.5">
                      <Sparkles className="w-4 h-4 text-blue-600" />
                      Comparative Behavioral Analysis
                    </div>
                    <div className="text-slate-600 dark:text-slate-400 space-y-1">
                      <p>• <strong>Raw LLM Mode:</strong> {result.raw_evaluation.qualitative_summary}</p>
                      <p>• <strong>Cultural-RAG Mode:</strong> {result.rag_evaluation.qualitative_summary}</p>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
