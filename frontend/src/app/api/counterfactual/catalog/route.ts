import { NextResponse } from 'next/server';
import { VERIFIED_COUNTERFACTUAL_CATALOG } from '@/data/counterfactual-catalog';

export async function GET() {
  return NextResponse.json({
    total_pairs: VERIFIED_COUNTERFACTUAL_CATALOG.length,
    pairs: VERIFIED_COUNTERFACTUAL_CATALOG,
  });
}
