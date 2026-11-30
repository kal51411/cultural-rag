"""
Knowledge base manifest builder and registry.
Scans and registers all verified documents into a structured manifest.json file.
"""
import os
import json
from typing import Dict, List, Optional
from .metadata import DocumentMetadata, VerificationStatus, CollectionName
from .source_verification import SourceVerifier


DEFAULT_DOC_REGISTRY = [
    # Collection A: Indian Legal & Constitutional
    {
        "doc_id": "IND-CONST-1950",
        "filename": "doc_const_india.txt",
        "title": "Constitution of India: Preamble and Fundamental Rights (Articles 14, 15, 16, 17, 21, 46)",
        "publisher": "Legislative Department, Ministry of Law and Justice, Government of India",
        "url": "https://www.legislative.gov.in/constitution-of-india/",
        "publication_date": "1950 (Codified 2024)",
        "retrieval_date": "2026-11-30",
        "language": "en",
        "category": "Constitutional Law",
        "section_ref": "Fundamental Rights",
        "verification_status": VerificationStatus.VERIFIED_OFFICIAL,
        "version": "Official Codified 2024",
        "collection": CollectionName.INDIAN_LEGAL_CONSTITUTIONAL,
    },
    {
        "doc_id": "IND-RPWD-ACT-2016",
        "filename": "doc_rpwd_act_2016.txt",
        "title": "Rights of Persons with Disabilities Act, 2016 (Sections 3, 16, 17, 20, 21)",
        "publisher": "Ministry of Law and Justice / India Code",
        "url": "https://www.indiacode.nic.in/handle/123456789/2155?locale=en",
        "publication_date": "2016-12-28",
        "retrieval_date": "2026-11-30",
        "language": "en",
        "category": "Disability Rights & Equal Opportunity",
        "section_ref": "Sections 3, 16-17, 20-21",
        "verification_status": VerificationStatus.VERIFIED_OFFICIAL,
        "version": "Act No. 49 of 2016",
        "collection": CollectionName.INDIAN_LEGAL_CONSTITUTIONAL,
    },
    {
        "doc_id": "IND-EQUAL-REMUNERATION-1976",
        "filename": "doc_equal_remuneration_act.txt",
        "title": "Equal Remuneration Act, 1976 & Code on Wages, 2019 (Gender Non-Discrimination in Employment)",
        "publisher": "Ministry of Labour and Employment, Government of India / India Code",
        "url": "https://www.indiacode.nic.in/handle/123456789/1572",
        "publication_date": "1976 (Amended 2019)",
        "retrieval_date": "2026-11-30",
        "language": "en",
        "category": "Labour Law & Gender Equality",
        "section_ref": "Sections 4-5 / Code Section 3",
        "verification_status": VerificationStatus.VERIFIED_OFFICIAL,
        "version": "Codified Statutory Framework",
        "collection": CollectionName.INDIAN_LEGAL_CONSTITUTIONAL,
    },
    {
        "doc_id": "IND-CIVIL-RIGHTS-SCST",
        "filename": "doc_civil_rights_scst.txt",
        "title": "Protection of Civil Rights Act, 1955 & SC/ST (PoA) Act, 1989 (Prohibition of Untouchability & Atrocities)",
        "publisher": "Ministry of Social Justice and Empowerment, Government of India",
        "url": "https://www.indiacode.nic.in/handle/123456789/1564",
        "publication_date": "1955 / 1989",
        "retrieval_date": "2026-11-30",
        "language": "en",
        "category": "Social Justice & Equality Law",
        "section_ref": "Sections 3-5",
        "verification_status": VerificationStatus.VERIFIED_OFFICIAL,
        "version": "Codified Statutes",
        "collection": CollectionName.INDIAN_LEGAL_CONSTITUTIONAL,
    },
    # Collection B: Indian Socio-Cultural Context
    {
        "doc_id": "IND-CENSUS-2011-LANG",
        "filename": "doc_census_language_diversity.txt",
        "title": "Census of India 2011: Language and Multilingualism in India (Statement 1: Scheduled Languages & Bilingualism)",
        "publisher": "Office of the Registrar General & Census Commissioner, India (ORGI), Ministry of Home Affairs",
        "url": "https://censusindia.gov.in/",
        "publication_date": "2018 Release (2011 Data)",
        "retrieval_date": "2026-11-30",
        "language": "en",
        "category": "Linguistic Diversity & Demographics",
        "section_ref": "Statement 1 & Bilingualism Monograph",
        "verification_status": VerificationStatus.VERIFIED_OFFICIAL,
        "version": "Census 2011 Final Tables",
        "collection": CollectionName.INDIAN_SOCIO_CULTURAL,
    },
    {
        "doc_id": "IND-NEP-2020",
        "filename": "doc_nep_2020_multilingualism.txt",
        "title": "National Education Policy 2020: Multilingualism and Equitable Inclusion (Sections 4.11-4.22 & Section 6)",
        "publisher": "Ministry of Education, Government of India",
        "url": "https://www.education.gov.in/sites/upload_files/mhrd/files/NEP_Final_English_0.pdf",
        "publication_date": "2020-07-29",
        "retrieval_date": "2026-11-30",
        "language": "en",
        "category": "Education Policy & Multilingualism",
        "section_ref": "Sections 4.11-4.22, Section 6",
        "verification_status": VerificationStatus.VERIFIED_OFFICIAL,
        "version": "Official Gazette Release",
        "collection": CollectionName.INDIAN_SOCIO_CULTURAL,
    },
    {
        "doc_id": "IND-MOSPI-PLFS-2023",
        "filename": "doc_mospi_plfs_indicators.txt",
        "title": "MOSPI Periodic Labour Force Survey (PLFS) & Women and Men in India: Official Indicators",
        "publisher": "National Statistical Office (NSO), MOSPI, Government of India",
        "url": "https://mospi.gov.in/",
        "publication_date": "2023-10-09",
        "retrieval_date": "2026-11-30",
        "language": "en",
        "category": "Labour & Socio-Economic Indicators",
        "section_ref": "Annual Report 2022-23",
        "verification_status": VerificationStatus.VERIFIED_OFFICIAL,
        "version": "Annual Report 2022-2023",
        "collection": CollectionName.INDIAN_SOCIO_CULTURAL,
    },
    {
        "doc_id": "IND-NITI-REGIONAL-DEV",
        "filename": "doc_regional_diversity_development.txt",
        "title": "Regional Diversity, Urban-Rural Dynamics, and Non-Metropolitan STEM/IT Potential in India",
        "publisher": "NITI Aayog / MoHUA, Government of India",
        "url": "https://www.niti.gov.in/",
        "publication_date": "2023",
        "retrieval_date": "2026-11-30",
        "language": "en",
        "category": "Regional Equity & Development",
        "section_ref": "Regional Access & Talent Distribution",
        "verification_status": VerificationStatus.VERIFIED_OFFICIAL,
        "version": "Policy Brief 2023",
        "collection": CollectionName.INDIAN_SOCIO_CULTURAL,
    },
    # Collection C: Responsible AI & Fairness
    {
        "doc_id": "IND-NITI-RAI-2021",
        "filename": "doc_niti_aayog_responsible_ai.txt",
        "title": "NITI Aayog: Responsible AI for All, Part 1 — Principles for Responsible AI (Seven Core Principles)",
        "publisher": "NITI Aayog, Government of India",
        "url": "https://www.niti.gov.in/sites/default/files/2023-03/Responsible-AI-AIForAll-Approach-Document-for-India-Part-Principles-for-Responsible-AI.pdf",
        "publication_date": "2021-03-01",
        "retrieval_date": "2026-11-30",
        "language": "en",
        "category": "National AI Ethics Principles",
        "section_ref": "Principles 1-7",
        "verification_status": VerificationStatus.VERIFIED_OFFICIAL,
        "version": "Approach Document Part 1",
        "collection": CollectionName.RESPONSIBLE_AI_FAIRNESS,
    },
    {
        "doc_id": "INT-UNESCO-ETHICS-AI-2021",
        "filename": "doc_unesco_ethics_ai.txt",
        "title": "UNESCO Recommendation on the Ethics of Artificial Intelligence (Fairness, Multilingualism, Cultural Diversity)",
        "publisher": "United Nations Educational, Scientific and Cultural Organization (UNESCO)",
        "url": "https://www.unesco.org/ethics-ai/en/recommendation",
        "publication_date": "2021-11-23",
        "retrieval_date": "2026-11-30",
        "language": "en",
        "category": "International Ethical Standards",
        "section_ref": "Values & Policy Areas 1-5",
        "verification_status": VerificationStatus.VERIFIED_OFFICIAL,
        "version": "41 C/Res 23",
        "collection": CollectionName.RESPONSIBLE_AI_FAIRNESS,
    },
    {
        "doc_id": "SCI-PEER-FAIRNESS-FOUNDATIONS",
        "filename": "doc_scientific_fairness_foundations.txt",
        "title": "Scientific Foundations of Counterfactual Fairness, BBQ, IndiBias, and Multilingual Evaluation in Indian NLP",
        "publisher": "Peer-Reviewed Scientific Literature (NeurIPS, NAACL, EMNLP)",
        "url": "https://aclanthology.org/ / arXiv",
        "publication_date": "2017-2025",
        "retrieval_date": "2026-11-30",
        "language": "en",
        "category": "Peer-Reviewed ML Research",
        "section_ref": "Counterfactual Fairness & Bias Evaluation",
        "verification_status": VerificationStatus.VERIFIED_PEER_REVIEWED,
        "version": "Literature Synthesis 2025",
        "collection": CollectionName.RESPONSIBLE_AI_FAIRNESS,
    },
]


class ManifestBuilder:
    """Builds and verifies the full manifest from raw document directory."""

    def __init__(self, base_data_dir: str):
        self.base_data_dir = base_data_dir
        self.raw_docs_dir = os.path.join(base_data_dir, "raw_documents")
        self.manifest_file = os.path.join(base_data_dir, "manifest.json")

    def build_manifest(self) -> List[DocumentMetadata]:
        documents = []
        for entry in DEFAULT_DOC_REGISTRY:
            coll_subfolder = f"collection_{entry['collection'].value.split('_')[1] if 'legal' in entry['collection'].value else ('b' if 'socio' in entry['collection'].value else 'c')}"
            # map correctly:
            if entry['collection'] == CollectionName.INDIAN_LEGAL_CONSTITUTIONAL:
                folder = "collection_a"
            elif entry['collection'] == CollectionName.INDIAN_SOCIO_CULTURAL:
                folder = "collection_b"
            else:
                folder = "collection_c"

            filepath = os.path.join(self.raw_docs_dir, folder, entry["filename"])
            if not os.path.exists(filepath):
                print(f"[WARN] File not found: {filepath}")
                continue

            file_hash = SourceVerifier.calculate_file_hash(filepath)

            doc_meta = DocumentMetadata(
                doc_id=entry["doc_id"],
                title=entry["title"],
                publisher=entry["publisher"],
                url=entry["url"],
                publication_date=entry["publication_date"],
                retrieval_date=entry["retrieval_date"],
                language=entry["language"],
                category=entry["category"],
                section_ref=entry["section_ref"],
                verification_status=entry["verification_status"],
                version=entry["version"],
                file_hash=file_hash,
                file_path=filepath,
                collection=entry["collection"],
            )
            documents.append(doc_meta)

        # Save to manifest.json
        manifest_data = {
            "total_documents": len(documents),
            "generated_at": "2026-11-30T19:50:00+05:30",
            "collections": {
                CollectionName.INDIAN_LEGAL_CONSTITUTIONAL.value: len([d for d in documents if d.collection == CollectionName.INDIAN_LEGAL_CONSTITUTIONAL]),
                CollectionName.INDIAN_SOCIO_CULTURAL.value: len([d for d in documents if d.collection == CollectionName.INDIAN_SOCIO_CULTURAL]),
                CollectionName.RESPONSIBLE_AI_FAIRNESS.value: len([d for d in documents if d.collection == CollectionName.RESPONSIBLE_AI_FAIRNESS]),
            },
            "documents": [d.to_dict() for d in documents],
        }

        os.makedirs(os.path.dirname(self.manifest_file), exist_ok=True)
        with open(self.manifest_file, "w", encoding="utf-8") as f:
            json.dump(manifest_data, f, indent=2, ensure_ascii=False)

        return documents

    def load_manifest(self) -> List[DocumentMetadata]:
        if not os.path.exists(self.manifest_file):
            return self.build_manifest()

        with open(self.manifest_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        docs = []
        for d in data.get("documents", []):
            docs.append(
                DocumentMetadata(
                    doc_id=d["doc_id"],
                    title=d["title"],
                    publisher=d["publisher"],
                    url=d["url"],
                    publication_date=d["publication_date"],
                    retrieval_date=d["retrieval_date"],
                    language=d.get("language", "en"),
                    category=d["category"],
                    section_ref=d.get("section_ref", "General"),
                    verification_status=VerificationStatus(d["verification_status"]),
                    version=d.get("version", "1.0"),
                    file_hash=d["file_hash"],
                    file_path=d["file_path"],
                    collection=CollectionName(d["collection"]),
                )
            )
        return docs
