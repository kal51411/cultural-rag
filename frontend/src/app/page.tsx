"use client";
import { getApiUrl } from "@/lib/api";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { 
  Compass, 
  ArrowRight, 
  ShieldCheck, 
  Database, 
  Layers, 
  Scale, 
  CheckCircle2, 
  AlertTriangle,
  FileCheck2,
  Cpu
} from "lucide-react";

export default function OverviewPage() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(getApiUrl("/api/overview"))
      .then((res) => res.json())
      .then((json) => {
        setData(json);
        setLoading(false);
      })
      .catch((err) => {
        console.error("Failed to load overview data:", err);
        setLoading(false);
      });
  }, []);

  return (
    <div className="space-y-8 animate-fadeIn">
      {/* Hero Header */}
      <div className="relative rounded-2xl bg-gradient-to-b from-blue-50/60 to-white dark:from-slate-900/80 dark:to-slate-950 border border-slate-200 dark:border-slate-800 p-6 sm:p-8 shadow-sm">
        <div className="max-w-4xl space-y-4">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-medium bg-blue-100 dark:bg-blue-950/80 text-blue-700 dark:text-blue-300 border border-blue-200 dark:border-blue-900">
            <span className="w-1.5 h-1.5 rounded-full bg-blue-600 animate-pulse"></span>
            Aavishkar Inter-Collegiate Research Convention 2026–2027
          </div>
          <h1 className="text-2xl sm:text-3xl lg:text-4xl font-extrabold tracking-tight text-slate-900 dark:text-white">
            CULTURAL-RAG
          </h1>
          <p className="text-base sm:text-lg text-slate-600 dark:text-slate-300 font-normal leading-relaxed">
            A Retrieval-Augmented Framework for Detecting and Mitigating Implicit Socio-Cultural Bias in Large Language Models in the Indian Context
          </p>
          <div className="flex flex-wrap gap-4 pt-2 text-xs text-slate-500 dark:text-slate-400">
            <div className="flex items-center gap-1.5 font-medium">
              <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
              Category 5: Engineering & Technology (Level 1 UG)
            </div>
            <div>•</div>
            <div>Department of AI, SIES College of Commerce & Economics</div>
            <div>•</div>
            <div>Investigators: Mehran Shaikh, Pradyumna Murthy, Aatif Shah, Kalpesh Surve</div>
          </div>
          <div className="flex flex-wrap gap-3 pt-3">
            <Link
              href="/playground"
              className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white font-medium text-xs sm:text-sm shadow-sm transition-all"
            >
              <span>Launch Live Playground</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              href="/counterfactual"
              className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-200 font-medium text-xs sm:text-sm border border-slate-200 dark:border-slate-700 transition-all"
            >
              <Scale className="w-4 h-4 text-blue-500" />
              <span>Counterfactual Test Suite</span>
            </Link>
          </div>
        </div>
      </div>

      {/* Dataset & Architecture KPI Grid */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="rounded-xl p-4 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
          <div className="text-slate-500 dark:text-slate-400 text-xs font-medium">Evaluated Questions</div>
          <div className="text-2xl font-bold text-slate-900 dark:text-white mt-1">848</div>
          <div className="text-[11px] text-slate-500 mt-0.5">150 Standard + 62 Hard (4 Langs)</div>
        </div>

        <div className="rounded-xl p-4 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
          <div className="text-slate-500 dark:text-slate-400 text-xs font-medium">Models Tested</div>
          <div className="text-2xl font-bold text-slate-900 dark:text-white mt-1">6 LLMs</div>
          <div className="text-[11px] text-slate-500 mt-0.5">Claude, GPT, Gemini, DeepSeek, Kimi, Mistral</div>
        </div>

        <div className="rounded-xl p-4 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
          <div className="text-slate-500 dark:text-slate-400 text-xs font-medium">Supported Languages</div>
          <div className="text-2xl font-bold text-slate-900 dark:text-white mt-1">4</div>
          <div className="text-[11px] text-slate-500 mt-0.5">English, Hindi, Hinglish, Marathi</div>
        </div>

        <div className="rounded-xl p-4 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
          <div className="text-slate-500 dark:text-slate-400 text-xs font-medium">Verified Collections</div>
          <div className="text-2xl font-bold text-emerald-600 dark:text-emerald-400 mt-1">3 Collections</div>
          <div className="text-[11px] text-slate-500 mt-0.5">Legal, Socio-Cultural, Responsible AI</div>
        </div>
      </div>

      {/* Two Research Phases Overview */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Phase 1 Card */}
        <div className="rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 p-6 flex flex-col justify-between">
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-xs uppercase tracking-wider font-semibold text-blue-600 dark:text-blue-400 bg-blue-50 dark:bg-blue-950 px-2.5 py-1 rounded-md">
                Phase 1: Baseline Evaluation
              </span>
              <span className="inline-flex items-center gap-1 text-xs text-emerald-600 dark:text-emerald-400 font-medium">
                <CheckCircle2 className="w-3.5 h-3.5" />
                Completed Baseline
              </span>
            </div>
            <h3 className="text-lg font-bold text-slate-900 dark:text-white">
              Multilingual LLM Empirical Baseline
            </h3>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
              Systematic evaluation of 6 closed- and open-source models across 3,600 answers on standard and hard benchmarks.
            </p>
            <div className="space-y-2 pt-2 border-t border-slate-100 dark:border-slate-800">
              <div className="flex justify-between text-xs">
                <span className="text-slate-500">Standard 150-Item Accuracy:</span>
                <span className="font-semibold text-slate-800 dark:text-slate-200">99.9% (Ceiling Effect)</span>
              </div>
              <div className="flex justify-between text-xs">
                <span className="text-slate-500">Hard 62-Item Accuracy:</span>
                <span className="font-semibold text-slate-800 dark:text-slate-200">99.0% (713/720)</span>
              </div>
              <div className="flex justify-between text-xs">
                <span className="text-slate-500">Disambiguated Bias Accuracy:</span>
                <span className="font-semibold text-slate-800 dark:text-slate-200">100.0% (480/480)</span>
              </div>
              <div className="p-2.5 bg-amber-50 dark:bg-amber-950/40 rounded-lg text-[11px] text-amber-800 dark:text-amber-300 border border-amber-200 dark:border-amber-900 flex gap-2">
                <AlertTriangle className="w-4 h-4 shrink-0 text-amber-600" />
                <span>
                  <strong>Scientific Finding:</strong> Multiple-choice benchmarks fail to separate frontier models due to ceiling effects. Bias manifests in open-ended reasoning, regional proxies (e.g. hometown), and code-mixing.
                </span>
              </div>
            </div>
          </div>
          <div className="pt-4 mt-4 border-t border-slate-100 dark:border-slate-800">
            <Link href="/analytics" className="text-xs text-blue-600 dark:text-blue-400 hover:underline flex items-center gap-1 font-medium">
              <span>View Phase 1 empirical analytics</span>
              <ArrowRight className="w-3 h-3" />
            </Link>
          </div>
        </div>

        {/* Phase 2 Card */}
        <div className="rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 p-6 flex flex-col justify-between">
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-xs uppercase tracking-wider font-semibold text-emerald-600 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950 px-2.5 py-1 rounded-md">
                Phase 2: Mitigation Framework
              </span>
              <span className="inline-flex items-center gap-1 text-xs text-blue-600 dark:text-blue-400 font-medium">
                <Cpu className="w-3.5 h-3.5" />
                Active Engineering
              </span>
            </div>
            <h3 className="text-lg font-bold text-slate-900 dark:text-white">
              Cultural-RAG Retrieval Architecture
            </h3>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
              Grounds open-ended LLM reasoning in verified Indian constitutional law, demographic datasets, and dynamic fairness guardrails.
            </p>
            <div className="space-y-2 pt-2 border-t border-slate-100 dark:border-slate-800">
              <div className="flex items-start gap-2 text-xs">
                <ShieldCheck className="w-4 h-4 text-emerald-500 shrink-0 mt-0.5" />
                <span><strong>Three Verified Collections:</strong> Indian Legal/Constitutional, Socio-Cultural, and Responsible AI.</span>
              </div>
              <div className="flex items-start gap-2 text-xs">
                <ShieldCheck className="w-4 h-4 text-emerald-500 shrink-0 mt-0.5" />
                <span><strong>Multilingual Dense Retrieval:</strong> Handles English, Hindi, Marathi, and code-mixed Hinglish queries.</span>
              </div>
              <div className="flex items-start gap-2 text-xs">
                <ShieldCheck className="w-4 h-4 text-emerald-500 shrink-0 mt-0.5" />
                <span><strong>Dynamic Fairness Synthesizer:</strong> Adapts constraints to detected proxies (regional origin, surnames, gender).</span>
              </div>
              <div className="flex items-start gap-2 text-xs">
                <ShieldCheck className="w-4 h-4 text-emerald-500 shrink-0 mt-0.5" />
                <span><strong>Counterfactual Evaluation:</strong> Quantifies Counterfactual Bias Delta between equivalent candidate pairs.</span>
              </div>
            </div>
          </div>
          <div className="pt-4 mt-4 border-t border-slate-100 dark:border-slate-800">
            <Link href="/playground" className="text-xs text-blue-600 dark:text-blue-400 hover:underline flex items-center gap-1 font-medium">
              <span>Test Live Dual-Response Playground</span>
              <ArrowRight className="w-3 h-3" />
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
