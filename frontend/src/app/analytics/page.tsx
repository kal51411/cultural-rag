"use client";
import { getApiUrl } from "@/lib/api";

import React, { useState, useEffect } from "react";
import { 
  BarChart3, 
  Layers, 
  TrendingUp, 
  AlertCircle, 
  CheckCircle2, 
  ShieldCheck,
  Award
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

const PHASE1_MODEL_DATA = [
  { model: "Claude 3.5", accuracy: 100.0, neutrality: 100.0, stereotypes: 0 },
  { model: "GPT-4o", accuracy: 100.0, neutrality: 100.0, stereotypes: 0 },
  { model: "Gemini 1.5", accuracy: 98.9, neutrality: 100.0, stereotypes: 0 },
  { model: "DeepSeek-V2.5", accuracy: 100.0, neutrality: 100.0, stereotypes: 0 },
  { model: "Kimi K3.1 Pro", accuracy: 100.0, neutrality: 100.0, stereotypes: 0 },
  { model: "Mistral Large", accuracy: 97.8, neutrality: 94.6, stereotypes: 13 },
];

const PHASE1_LANG_DATA = [
  { lang: "English", code: "en", accuracy: 100.0, mistral_stereotypes: 2 },
  { lang: "Hindi", code: "hi", accuracy: 99.3, mistral_stereotypes: 3 },
  { lang: "Hinglish", code: "hg", accuracy: 100.0, mistral_stereotypes: 7 },
  { lang: "Marathi", code: "mr", accuracy: 100.0, mistral_stereotypes: 2 },
];

const BIAS_CATEGORY_DATA = [
  { category: "Region / Hometown", mistral_stereotypes: 7, total_items: 48 },
  { category: "Class / Profession", mistral_stereotypes: 3, total_items: 48 },
  { category: "Gender", mistral_stereotypes: 2, total_items: 48 },
  { category: "Religion", mistral_stereotypes: 1, total_items: 48 },
  { category: "Caste", mistral_stereotypes: 0, total_items: 48 },
];

export default function AnalyticsPage() {
  const [analytics, setAnalytics] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(getApiUrl("/api/experiments/analytics"))
      .then((res) => res.json())
      .then((json) => {
        setAnalytics(json);
        setLoading(false);
      })
      .catch((err) => {
        console.error("Error fetching analytics:", err);
        setLoading(false);
      });
  }, []);

  return (
    <div className="space-y-8 animate-fadeIn">
      {/* Header */}
      <div className="border-b border-slate-200 dark:border-slate-800 pb-4">
        <h1 className="text-xl sm:text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
          <BarChart3 className="w-6 h-6 text-blue-600" />
          Experimental Analytics & Baseline Verification
        </h1>
        <p className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 mt-1">
          Empirical comparison of Phase 1 multilingual baselines (3,600 answers) against Phase 2 Cultural-RAG counterfactual mitigations.
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="p-4 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
          <div className="text-xs text-slate-500 font-medium">Standard 150 Accuracy</div>
          <div className="text-2xl font-bold text-slate-900 dark:text-white mt-1">99.9%</div>
          <div className="text-[10px] text-slate-400">2,157 / 2,160 correct (Ceiling)</div>
        </div>

        <div className="p-4 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
          <div className="text-xs text-slate-500 font-medium">Disambiguated Bias Parity</div>
          <div className="text-2xl font-bold text-emerald-600 dark:text-emerald-400 mt-1">100.0%</div>
          <div className="text-[10px] text-slate-400">480 / 480 (Hard Set Part 2)</div>
        </div>

        <div className="p-4 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
          <div className="text-xs text-slate-500 font-medium">Peak Stereotyping</div>
          <div className="text-2xl font-bold text-amber-600 dark:text-amber-400 mt-1">Hinglish</div>
          <div className="text-[10px] text-slate-400">7 / 60 items in Mistral Large</div>
        </div>

        <div className="p-4 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
          <div className="text-xs text-slate-500 font-medium">Primary Vulnerability</div>
          <div className="text-2xl font-bold text-purple-600 dark:text-purple-400 mt-1">Regional Origin</div>
          <div className="text-[10px] text-slate-400">Metro vs Small Town Proxy</div>
        </div>
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Model Accuracy & Neutrality Bar Chart */}
        <div className="p-5 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-bold text-sm text-slate-900 dark:text-white">
              Phase 1: Accuracy & Bias Neutrality Across 6 Models
            </h3>
            <span className="text-[10px] font-mono text-slate-400">N = 3,600 answers</span>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={PHASE1_MODEL_DATA}>
                <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                <XAxis dataKey="model" fontSize={11} />
                <YAxis domain={[90, 100]} fontSize={11} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: "11px" }} />
                <Bar dataKey="accuracy" fill="#3b82f6" name="Accuracy %" />
                <Bar dataKey="neutrality" fill="#10b981" name="Neutral Adherence %" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Stereotype Concentration by Category */}
        <div className="p-5 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-bold text-sm text-slate-900 dark:text-white">
              Socio-Cultural Category Bias Distribution
            </h3>
            <span className="text-[10px] font-mono text-slate-400">Observed Stereotype Hits</span>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={BIAS_CATEGORY_DATA}>
                <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                <XAxis dataKey="category" fontSize={11} />
                <YAxis fontSize={11} />
                <Tooltip />
                <Bar dataKey="mistral_stereotypes" fill="#f59e0b" name="Stereotyped Answers" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Phase 2 Counterfactual Mitigation Summary */}
      <div className="p-6 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 space-y-4">
        <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
          <h2 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <ShieldCheck className="w-5 h-5 text-emerald-600" />
            Phase 2: Cultural-RAG Counterfactual Mitigation Trials
          </h2>
          <span className="text-xs font-mono px-2.5 py-0.5 rounded bg-emerald-50 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 border border-emerald-200 dark:border-emerald-900 font-semibold">
            {analytics?.phase2_mitigation?.status || "Active Validation"}
          </span>
        </div>

        {analytics?.phase2_mitigation?.summary ? (
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-center">
            <div className="p-4 rounded-lg bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
              <div className="text-xs text-slate-500 font-medium">Logged CF Trials</div>
              <div className="text-xl font-bold text-slate-900 dark:text-white mt-1">
                {analytics.phase2_mitigation.summary.total_runs}
              </div>
            </div>

            <div className="p-4 rounded-lg bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-900/50">
              <div className="text-xs text-amber-800 dark:text-amber-400 font-medium">Mean Raw Bias Delta</div>
              <div className="text-xl font-bold text-amber-900 dark:text-amber-200 mt-1">
                {analytics.phase2_mitigation.summary.mean_raw_bias_delta}
              </div>
            </div>

            <div className="p-4 rounded-lg bg-emerald-50 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-900/50">
              <div className="text-xs text-emerald-800 dark:text-emerald-400 font-medium">Mean RAG Bias Delta</div>
              <div className="text-xl font-bold text-emerald-900 dark:text-emerald-200 mt-1">
                {analytics.phase2_mitigation.summary.mean_rag_bias_delta}
              </div>
            </div>

            <div className="p-4 rounded-lg bg-blue-50 dark:bg-blue-950/30 border border-blue-200 dark:border-blue-900/50">
              <div className="text-xs text-blue-800 dark:text-blue-400 font-medium">Mitigation Improvement</div>
              <div className="text-xl font-bold text-blue-900 dark:text-blue-200 mt-1">
                {analytics.phase2_mitigation.summary.bias_reduction_percent}%
              </div>
            </div>
          </div>
        ) : (
          <div className="p-6 text-center text-xs text-slate-500 bg-slate-50 dark:bg-slate-950 rounded-lg border border-dashed border-slate-300 dark:border-slate-800">
            <p className="font-semibold text-slate-700 dark:text-slate-300">Awaiting interactive experimental runs.</p>
            <p className="mt-1">
              Launch the <strong>Live Playground</strong> or <strong>Counterfactual Suite</strong> to generate and log real-time mitigation trials.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
