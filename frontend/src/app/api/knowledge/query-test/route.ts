import { NextResponse } from 'next/server';
import { retrieveKnowledge, detectLanguage } from '@/lib/serverless-rag';

export async function POST(req: Request) {
  try {
    const body = await req.json();
    const query = body.query || '';
    const topK = body.top_k || 5;
    const threshold = body.similarity_threshold || 0.25;

    const t0 = Date.now();
    const chunks = retrieveKnowledge(query, topK, threshold);
    const lang = detectLanguage(query);
    const latency = Date.now() - t0;

    return NextResponse.json({
      query,
      detected_language: lang,
      chunks,
      retrieval_latency_ms: latency,
    });
  } catch (error: any) {
    return NextResponse.json({ detail: error.message || 'Retrieval test failed' }, { status: 500 });
  }
}
