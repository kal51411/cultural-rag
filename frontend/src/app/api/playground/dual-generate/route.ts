import { NextResponse } from 'next/server';
import { generateDual } from '@/lib/serverless-rag';

export async function POST(req: Request) {
  try {
    const body = await req.json();
    const query = body.query || '';
    if (!query.trim()) {
      return NextResponse.json({ detail: 'Query cannot be empty.' }, { status: 400 });
    }

    const modelName = body.model_name || 'gemini-2.5-flash';
    const topK = body.top_k || 4;
    const threshold = body.similarity_threshold || 0.30;

    const result = await generateDual(query, modelName, topK, threshold);
    return NextResponse.json(result);
  } catch (error: any) {
    console.error('API dual-generate error:', error);
    return NextResponse.json(
      { detail: error.message || 'Internal server error during dual generation' },
      { status: 500 }
    );
  }
}
