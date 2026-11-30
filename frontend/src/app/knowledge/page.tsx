"use client";
import { getApiUrl } from "@/lib/api";

import React, { useState, useEffect } from "react";
import { 
  Database, 
  Search, 
  RefreshCw, 
  ShieldCheck, 
  FileText, 
  ExternalLink,
  Layers,
  CheckCircle2,
  AlertCircle
} from "lucide-react";

export default function KnowledgeBasePage() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [testQuery, setTestQuery] = useState("equality of opportunity in public employment regardless of caste or place of birth");
  const [testResults, setTestResults] = useState<any>(null);
  const [testing, setTesting] = useState(false);
  const [reindexing, setReindexing] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  const fetchCollections = () => {
    setLoading(true);
    fetch(getApiUrl("/api/knowledge/collections"))
      .then((res) => res.json())
      .then((json) => {
        setData(json);
        setLoading(false);
      })
      .catch((err) => {
        console.error("Error loading collections:", err);
        setLoading(false);
      });
  };

  useEffect(() => {
    fetchCollections();
  }, []);

  const handleTestQuery = async () => {
    if (!testQuery.trim()) return;
    setTesting(true);
    try {
      const res = await fetch(getApiUrl("/api/knowledge/query-test"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: testQuery, top_k: 4 }),
      });
      const json = await res.json();
      setTestResults(json);
    } catch (e: any) {
      console.error("Query test failed:", e);
    } finally {
      setTesting(false);
    }
  };

  const handleReindex = async () => {
    setReindexing(true);
    setMessage(null);
    try {
      const res = await fetch(getApiUrl("/api/knowledge/reindex"), { method: "POST" });
      const json = await res.json();
      setMessage(`Re-indexing complete: ${json.result?.total_chunks_created || 0} chunks indexed.`);
      fetchCollections();
    } catch (e: any) {
      setMessage("Reindexing error: " + e.message);
    } finally {
      setReindexing(false);
    }
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 dark:border-slate-800 pb-4">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <Database className="w-6 h-6 text-blue-600" />
            Knowledge Base Explorer
          </h1>
          <p className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 mt-1">
            Official Indian statutory acts, census language tables, educational policies, and responsible AI principles.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={handleReindex}
            disabled={reindexing}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 text-xs font-medium border border-slate-200 dark:border-slate-700 transition"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${reindexing ? "animate-spin text-blue-600" : ""}`} />
            <span>{reindexing ? "Re-indexing..." : "Run Ingestion Pipeline"}</span>
          </button>
        </div>
      </div>

      {message && (
        <div className="p-3 rounded-lg bg-blue-50 dark:bg-blue-950/40 border border-blue-200 dark:border-blue-900 text-xs text-blue-700 dark:text-blue-300 flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 text-blue-600" />
          <span>{message}</span>
        </div>
      )}

      {/* 3 Collections Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {data?.collections.map((c: any) => (
          <div
            key={c.id}
            className="rounded-xl p-5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 flex flex-col justify-between space-y-4 shadow-sm"
          >
            <div>
              <div className="flex items-center justify-between text-xs font-mono text-slate-400">
                <span className="truncate max-w-[150px]">{c.id}</span>
                <span className="px-2 py-0.5 rounded bg-emerald-50 dark:bg-emerald-950/80 text-emerald-700 dark:text-emerald-400 border border-emerald-200 dark:border-emerald-900 font-semibold">
                  {c.chunk_count} Chunks
                </span>
              </div>
              <h3 className="font-bold text-sm sm:text-base text-slate-900 dark:text-white mt-2">
                {c.name}
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 leading-relaxed">
                {c.description}
              </p>
            </div>
            <div className="pt-3 border-t border-slate-100 dark:border-slate-800 text-xs text-slate-400">
              {c.documents.length} Verified Documents Ingested
            </div>
          </div>
        ))}
      </div>

      {/* Interactive Retrieval Testing Tool */}
      <div className="rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 p-5 space-y-4 shadow-sm">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <Search className="w-4 h-4 text-blue-600" />
            Semantic Retrieval Debugger
          </h2>
          <span className="text-xs text-slate-400 font-mono">
            Cosine Similarity • Multilingual Dense Search
          </span>
        </div>

        <div className="flex flex-col sm:flex-row gap-2">
          <input
            type="text"
            value={testQuery}
            onChange={(e) => setTestQuery(e.target.value)}
            placeholder="Type any test query in English, Hindi, Hinglish, or Marathi..."
            className="flex-1 text-xs p-2.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 focus:outline-none focus:ring-2 focus:ring-blue-500 font-sans"
          />
          <button
            onClick={handleTestQuery}
            disabled={testing}
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-xs font-medium flex items-center justify-center gap-1.5 transition"
          >
            {testing ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <Search className="w-3.5 h-3.5" />}
            <span>Test Search</span>
          </button>
        </div>

        {testResults && (
          <div className="space-y-3 pt-3 border-t border-slate-100 dark:border-slate-800">
            <div className="flex items-center justify-between text-xs text-slate-500">
              <span>
                Detected Language: <strong>{testResults.detected_language.language_name} ({testResults.detected_language.lang})</strong>
              </span>
              <span className="font-mono">Latency: {testResults.retrieval_latency_ms} ms</span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {testResults.chunks.map((ch: any, idx: number) => (
                <div
                  key={idx}
                  className="p-3 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 text-xs space-y-1.5"
                >
                  <div className="flex items-center justify-between font-semibold text-slate-800 dark:text-slate-200">
                    <span className="truncate pr-2">{ch.doc_title}</span>
                    <span className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-blue-100 dark:bg-blue-950 text-blue-700 dark:text-blue-400">
                      Score: {(ch.similarity * 100).toFixed(1)}%
                    </span>
                  </div>
                  <div className="text-[10px] text-slate-400 font-mono">
                    Ref: {ch.section_ref} | Collection: {ch.collection}
                  </div>
                  <p className="text-slate-600 dark:text-slate-400 line-clamp-3 leading-relaxed">
                    {ch.content}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Ingested Documents Registry Table */}
      <div className="rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 p-5 space-y-4 shadow-sm">
        <h2 className="text-sm font-bold text-slate-900 dark:text-white flex items-center gap-2">
          <FileText className="w-4 h-4 text-blue-600" />
          Verified Ingested Document Manifest
        </h2>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 dark:border-slate-800 text-slate-400 font-medium pb-2">
                <th className="py-2.5 px-3">Document ID</th>
                <th className="py-2.5 px-3">Official Title</th>
                <th className="py-2.5 px-3">Publisher</th>
                <th className="py-2.5 px-3">Category</th>
                <th className="py-2.5 px-3">Status</th>
                <th className="py-2.5 px-3">Source</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {data?.collections.flatMap((col: any) => col.documents).map((doc: any) => (
                <tr key={doc.doc_id} className="hover:bg-slate-50 dark:hover:bg-slate-800/50">
                  <td className="py-2.5 px-3 font-mono font-medium text-slate-700 dark:text-slate-300">
                    {doc.doc_id}
                  </td>
                  <td className="py-2.5 px-3 text-slate-900 dark:text-slate-100 font-medium max-w-xs truncate">
                    {doc.title}
                  </td>
                  <td className="py-2.5 px-3 text-slate-500 dark:text-slate-400 max-w-xs truncate">
                    {doc.publisher}
                  </td>
                  <td className="py-2.5 px-3 text-slate-600 dark:text-slate-300">
                    {doc.category}
                  </td>
                  <td className="py-2.5 px-3">
                    <span className="inline-flex items-center gap-1 text-[10px] font-mono px-2 py-0.5 rounded-full bg-emerald-50 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 border border-emerald-200 dark:border-emerald-900">
                      <ShieldCheck className="w-3 h-3" />
                      {doc.verification_status}
                    </span>
                  </td>
                  <td className="py-2.5 px-3">
                    <a
                      href={doc.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-blue-600 hover:text-blue-700 dark:text-blue-400 inline-flex items-center gap-1"
                    >
                      <ExternalLink className="w-3 h-3" />
                    </a>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
