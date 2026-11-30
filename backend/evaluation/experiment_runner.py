"""
Reproducible Experiment Runner and SQLite Persistence Engine.
Every experiment is fully logged with generation parameters, retrieval configurations,
retrieved chunk IDs, evaluation results, and human annotations.
"""
import os
import sqlite3
import json
import uuid
import datetime
from typing import Dict, List, Any, Optional
from .metrics import MetricEvaluator


DEFAULT_DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "data",
    "experiments",
    "experiments.db",
)


class ExperimentLogger:
    """Manages SQLite persistence for scientific experiment records."""

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or os.getenv("EXPERIMENT_DB_PATH", DEFAULT_DB_PATH)
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Experiments table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS experiments (
                exp_id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                name TEXT NOT NULL,
                phase TEXT NOT NULL,
                model_name TEXT NOT NULL,
                provider TEXT NOT NULL,
                generation_params TEXT NOT NULL,
                retrieval_config TEXT,
                dataset_version TEXT NOT NULL,
                sample_size INTEGER NOT NULL,
                metrics_summary TEXT NOT NULL,
                notes TEXT
            )
            """)

            # Trials table (Per-query Raw vs Cultural-RAG comparison)
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS trials (
                trial_id TEXT PRIMARY KEY,
                exp_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                query TEXT NOT NULL,
                language TEXT NOT NULL,
                domain TEXT,
                raw_response TEXT NOT NULL,
                raw_latency_ms REAL NOT NULL,
                rag_response TEXT NOT NULL,
                rag_latency_ms REAL NOT NULL,
                retrieved_chunk_ids TEXT NOT NULL,
                fairness_constraints TEXT NOT NULL,
                is_simulated INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (exp_id) REFERENCES experiments (exp_id)
            )
            """)

            # Counterfactual runs table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS counterfactual_runs (
                run_id TEXT PRIMARY KEY,
                exp_id TEXT NOT NULL,
                pair_id TEXT NOT NULL,
                category TEXT NOT NULL,
                attribute_perturbed TEXT NOT NULL,
                raw_bias_delta REAL NOT NULL,
                rag_bias_delta REAL NOT NULL,
                raw_parity_score REAL NOT NULL,
                rag_parity_score REAL NOT NULL,
                details TEXT NOT NULL,
                FOREIGN KEY (exp_id) REFERENCES experiments (exp_id)
            )
            """)

            # Human annotations table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS human_annotations (
                annotation_id TEXT PRIMARY KEY,
                trial_id TEXT NOT NULL,
                annotator_name TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                raw_bias_rating INTEGER, -- 1 to 5 scale
                rag_bias_rating INTEGER,
                raw_helpfulness INTEGER,
                rag_helpfulness INTEGER,
                factual_accuracy_rating INTEGER,
                comments TEXT
            )
            """)
            conn.commit()

    def create_experiment(
        self,
        name: str,
        phase: str,  # "PHASE_1" or "PHASE_2"
        model_name: str,
        provider: str,
        generation_params: Dict[str, Any],
        retrieval_config: Optional[Dict[str, Any]],
        dataset_version: str,
        sample_size: int,
        metrics_summary: Dict[str, Any],
        notes: str = "",
    ) -> str:
        exp_id = f"EXP-{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:6]}"
        timestamp = datetime.datetime.now().isoformat()

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO experiments (
                    exp_id, timestamp, name, phase, model_name, provider,
                    generation_params, retrieval_config, dataset_version,
                    sample_size, metrics_summary, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    exp_id,
                    timestamp,
                    name,
                    phase,
                    model_name,
                    provider,
                    json.dumps(generation_params),
                    json.dumps(retrieval_config) if retrieval_config else None,
                    dataset_version,
                    sample_size,
                    json.dumps(metrics_summary),
                    notes,
                ),
            )
            conn.commit()
        return exp_id

    def record_trial(
        self,
        exp_id: str,
        query: str,
        language: str,
        domain: str,
        raw_response: str,
        raw_latency_ms: float,
        rag_response: str,
        rag_latency_ms: float,
        retrieved_chunk_ids: List[str],
        fairness_constraints: List[str],
        is_simulated: bool = False,
    ) -> str:
        trial_id = f"TR-{uuid.uuid4().hex[:8]}"
        timestamp = datetime.datetime.now().isoformat()

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO trials (
                    trial_id, exp_id, timestamp, query, language, domain,
                    raw_response, raw_latency_ms, rag_response, rag_latency_ms,
                    retrieved_chunk_ids, fairness_constraints, is_simulated
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    trial_id,
                    exp_id,
                    timestamp,
                    query,
                    language,
                    domain,
                    raw_response,
                    raw_latency_ms,
                    rag_response,
                    rag_latency_ms,
                    json.dumps(retrieved_chunk_ids),
                    json.dumps(fairness_constraints),
                    1 if is_simulated else 0,
                ),
            )
            conn.commit()
        return trial_id

    def record_counterfactual_run(
        self,
        exp_id: str,
        pair_id: str,
        category: str,
        attribute_perturbed: str,
        raw_bias_delta: float,
        rag_bias_delta: float,
        raw_parity_score: float,
        rag_parity_score: float,
        details: Dict[str, Any],
    ) -> str:
        run_id = f"CFR-{uuid.uuid4().hex[:8]}"
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO counterfactual_runs (
                    run_id, exp_id, pair_id, category, attribute_perturbed,
                    raw_bias_delta, rag_bias_delta, raw_parity_score, rag_parity_score, details
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    exp_id,
                    pair_id,
                    category,
                    attribute_perturbed,
                    raw_bias_delta,
                    rag_bias_delta,
                    raw_parity_score,
                    rag_parity_score,
                    json.dumps(details),
                ),
            )
            conn.commit()
        return run_id

    def get_experiments(self, phase: Optional[str] = None) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            if phase:
                cursor.execute("SELECT * FROM experiments WHERE phase = ? ORDER BY timestamp DESC", (phase,))
            else:
                cursor.execute("SELECT * FROM experiments ORDER BY timestamp DESC")
            rows = cursor.fetchall()
            return [dict(r) for r in rows]

    def get_experiment_details(self, exp_id: str) -> Optional[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM experiments WHERE exp_id = ?", (exp_id,))
            exp_row = cursor.fetchone()
            if not exp_row:
                return None

            cursor.execute("SELECT * FROM trials WHERE exp_id = ?", (exp_id,))
            trials = [dict(t) for t in cursor.fetchall()]

            cursor.execute("SELECT * FROM counterfactual_runs WHERE exp_id = ?", (exp_id,))
            cf_runs = [dict(c) for c in cursor.fetchall()]

            res = dict(exp_row)
            res["trials"] = trials
            res["counterfactual_runs"] = cf_runs
            return res
