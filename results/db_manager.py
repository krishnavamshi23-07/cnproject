"""
SQLite Database Manager for Federated Learning Experiments
Stores benchmark runs, round-by-round convergence telemetry,
confusion matrices, and subnet evaluations for academic reproducibility.
"""

import sqlite3
import json
import os
import time

DB_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB_PATH = os.path.join(DB_DIR, "fl_experiments.db")

def init_database(db_path=DEFAULT_DB_PATH):
    """Initializes the SQLite schema."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Table 1: Experiments summary
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS experiments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        experiment_name TEXT NOT NULL,
        model_type TEXT NOT NULL,
        accuracy REAL,
        precision REAL,
        recall REAL,
        f1_score REAL,
        fpr REAL,
        training_time_sec REAL,
        total_rounds INTEGER,
        privacy_enabled BOOLEAN,
        noise_multiplier REAL,
        straggler_enabled BOOLEAN,
        communication_kb REAL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        details_json TEXT
    )
    """)

    # Table 2: Round Convergence Telemetry
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS round_metrics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        experiment_id INTEGER,
        round_number INTEGER,
        accuracy REAL,
        precision REAL,
        recall REAL,
        f1_score REAL,
        fpr REAL,
        participating_clients INTEGER,
        duration_sec REAL,
        FOREIGN KEY (experiment_id) REFERENCES experiments (id)
    )
    """)

    # Table 3: Subnet Specific Performance
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS subnet_evaluations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        experiment_id INTEGER,
        subnet_id TEXT,
        subnet_name TEXT,
        local_accuracy REAL,
        personalized_accuracy REAL,
        dominant_attacks TEXT,
        FOREIGN KEY (experiment_id) REFERENCES experiments (id)
    )
    """)

    conn.commit()
    conn.close()
    return db_path

def log_experiment_run(experiment_data, db_path=DEFAULT_DB_PATH):
    """Inserts a completed experimental benchmark into SQLite."""
    init_database(db_path)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO experiments (
        experiment_name, model_type, accuracy, precision, recall, f1_score, fpr,
        training_time_sec, total_rounds, privacy_enabled, noise_multiplier,
        straggler_enabled, communication_kb, details_json
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        experiment_data.get("experiment_name", "FL Run"),
        experiment_data.get("model_type", "FedAvg"),
        experiment_data.get("accuracy", 0.0),
        experiment_data.get("precision", 0.0),
        experiment_data.get("recall", 0.0),
        experiment_data.get("f1_score", 0.0),
        experiment_data.get("fpr", 0.0),
        experiment_data.get("training_time_sec", 0.0),
        experiment_data.get("total_rounds", 10),
        experiment_data.get("privacy_enabled", False),
        experiment_data.get("noise_multiplier", 0.0),
        experiment_data.get("straggler_enabled", False),
        experiment_data.get("communication_kb", 0.0),
        json.dumps(experiment_data)
    ))

    exp_id = cursor.lastrowid

    # Insert round telemetry
    history = experiment_data.get("history", [])
    for h in history:
        cursor.execute("""
        INSERT INTO round_metrics (
            experiment_id, round_number, accuracy, precision, recall, f1_score, fpr,
            participating_clients, duration_sec
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            exp_id,
            h.get("round", h.get("epoch", 0)),
            h.get("accuracy", h.get("test_acc", 0.0)),
            h.get("precision", 0.0),
            h.get("recall", 0.0),
            h.get("f1_score", 0.0),
            h.get("fpr", 0.0),
            h.get("participating_clients", 4),
            h.get("duration_sec", 0.0)
        ))

    # Insert subnet evaluations if provided
    subnets = experiment_data.get("subnets", [])
    for sub in subnets:
        cursor.execute("""
        INSERT INTO subnet_evaluations (
            experiment_id, subnet_id, subnet_name, local_accuracy, personalized_accuracy, dominant_attacks
        ) VALUES (?, ?, ?, ?, ?, ?)
        """, (
            exp_id,
            sub.get("client_id", ""),
            sub.get("name", ""),
            sub.get("local_accuracy", 0.0),
            sub.get("personalized_accuracy", 0.0),
            json.dumps(sub.get("dominant_attacks", []))
        ))

    conn.commit()
    conn.close()
    return exp_id

def get_all_experiments(db_path=DEFAULT_DB_PATH):
    """Retrieves all historical experiment summaries from SQLite."""
    init_database(db_path)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id, experiment_name, model_type, accuracy, precision, recall, f1_score, fpr,
           training_time_sec, total_rounds, privacy_enabled, noise_multiplier,
           straggler_enabled, communication_kb, timestamp, details_json
    FROM experiments ORDER BY id DESC
    """)
    rows = cursor.fetchall()
    conn.close()

    results = []
    for r in rows:
        results.append({
            "id": r[0],
            "name": r[1],
            "model_type": r[2],
            "accuracy": r[3],
            "precision": r[4],
            "recall": r[5],
            "f1_score": r[6],
            "fpr": r[7],
            "training_time_sec": r[8],
            "total_rounds": r[9],
            "privacy_enabled": bool(r[10]),
            "noise_multiplier": r[11],
            "straggler_enabled": bool(r[12]),
            "communication_kb": r[13],
            "timestamp": r[14],
            "details": json.loads(r[15]) if r[15] else {}
        })
    return results
