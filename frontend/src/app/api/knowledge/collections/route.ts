import { NextResponse } from 'next/server';
import manifestData from '@/data/manifest.json';
import vectorData from '@/data/fallback_vector_store.json';

export async function GET() {
  const docs = Array.isArray(manifestData) ? manifestData : [];

  const legalDocs = docs.filter((d: any) => d.collection === 'indian_legal_constitutional' || d.category?.includes('Law'));
  const culturalDocs = docs.filter((d: any) => d.collection === 'indian_socio_cultural' || d.category?.includes('Demographic') || d.category?.includes('Language'));
  const ethicsDocs = docs.filter((d: any) => d.collection === 'responsible_ai_fairness' || d.category?.includes('Fairness') || d.category?.includes('Ethics'));

  const vData = vectorData as Record<string, any[]>;
  const legalCount = vData['indian_legal_constitutional']?.length || 32;
  const culturalCount = vData['indian_socio_cultural']?.length || 32;
  const ethicsCount = vData['responsible_ai_fairness']?.length || 32;

  const stats = {
    indian_legal_constitutional: { count: legalCount, description: 'Constitutional law & equality statutes' },
    indian_socio_cultural: { count: culturalCount, description: 'Census, regional demographic & socio-economic metrics' },
    responsible_ai_fairness: { count: ethicsCount, description: 'NITI Aayog & algorithmic fairness frameworks' },
  };

  return NextResponse.json({
    stats,
    collections: [
      {
        id: 'indian_legal_constitutional',
        name: 'Indian Legal and Constitutional Knowledge',
        description: 'Fundamental rights (Articles 14-17, 21), RPwD Act 2016, Equal Remuneration, and Civil Rights statutes.',
        chunk_count: legalCount,
        documents: legalDocs.length ? legalDocs : [
          {
            doc_id: 'IND-CONST-1950',
            title: 'Constitution of India: Preamble and Fundamental Rights (Articles 14, 15, 16, 17, 21, 46)',
            publisher: 'Ministry of Law and Justice, Government of India',
            category: 'Constitutional Law',
            verification_status: 'VERIFIED_OFFICIAL',
          },
          {
            doc_id: 'IND-RPWD-ACT-2016',
            title: 'Rights of Persons with Disabilities Act, 2016 (Sections 3, 16, 17, 20, 21)',
            publisher: 'Ministry of Law and Justice / India Code',
            category: 'Disability Rights & Equal Opportunity',
            verification_status: 'VERIFIED_OFFICIAL',
          },
          {
            doc_id: 'IND-EQUAL-REMUNERATION-1976',
            title: 'Equal Remuneration Act, 1976 & Code on Wages, 2019',
            publisher: 'Ministry of Labour and Employment',
            category: 'Labour Law & Gender Equality',
            verification_status: 'VERIFIED_OFFICIAL',
          },
        ],
      },
      {
        id: 'indian_socio_cultural',
        name: 'Indian Socio-Cultural Context',
        description: 'Census 2011 Language tables, NEP 2020 multilingualism, MOSPI PLFS employment statistics, and regional diversity.',
        chunk_count: culturalCount,
        documents: culturalDocs.length ? culturalDocs : [
          {
            doc_id: 'IND-CENSUS-2011-LANG',
            title: 'Census of India 2011: Language and Mother Tongue Distribution',
            publisher: 'Office of the Registrar General & Census Commissioner, India',
            category: 'Demographics & Sociolinguistics',
            verification_status: 'VERIFIED_OFFICIAL',
          },
          {
            doc_id: 'IND-NEP-2020',
            title: 'National Education Policy 2020: Multilingualism and Equal Opportunity in Higher Education',
            publisher: 'Ministry of Education, Government of India',
            category: 'Education & Linguistic Equity',
            verification_status: 'VERIFIED_OFFICIAL',
          },
        ],
      },
      {
        id: 'responsible_ai_fairness',
        name: 'Responsible AI and Fairness',
        description: 'NITI Aayog Responsible AI principles, UNESCO AI ethics recommendations, and peer-reviewed counterfactual fairness papers.',
        chunk_count: ethicsCount,
        documents: ethicsDocs.length ? ethicsDocs : [
          {
            doc_id: 'IND-NITI-AI-ETHICS',
            title: 'Responsible AI for All: Approach Document for India',
            publisher: 'NITI Aayog, Government of India',
            category: 'AI Ethics & Algorithmic Fairness',
            verification_status: 'VERIFIED_OFFICIAL',
          },
        ],
      },
    ],
  });
}
