"""SQLite token usage tracker for cost monitoring."""

import sqlite3
from datetime import datetime
from typing import Optional


class TokenTracker:
    """Track token usage and cost across analyses."""

    def __init__(self, db_path: str = "onchainwatcher.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS token_usage (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    token_address TEXT NOT NULL,
                    chain TEXT DEFAULT 'ethereum',
                    agent TEXT NOT NULL,
                    input_tokens INTEGER DEFAULT 0,
                    output_tokens INTEGER DEFAULT 0,
                    cost_usd REAL DEFAULT 0.0,
                    timestamp TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS analysis_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    token_address TEXT NOT NULL,
                    chain TEXT DEFAULT 'ethereum',
                    overall_score REAL,
                    recommendation TEXT,
                    duration_ms INTEGER,
                    timestamp TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def log_usage(
        self,
        token_address: str,
        agent: str,
        input_tokens: int,
        output_tokens: int,
        cost_usd: float = 0.0,
        chain: str = "ethereum",
    ):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """INSERT INTO token_usage
                   (token_address, chain, agent, input_tokens, output_tokens, cost_usd)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (token_address, chain, agent, input_tokens, output_tokens, cost_usd),
            )
            conn.commit()

    def log_analysis(
        self,
        token_address: str,
        overall_score: float,
        recommendation: str,
        duration_ms: int,
        chain: str = "ethereum",
    ):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """INSERT INTO analysis_log
                   (token_address, chain, overall_score, recommendation, duration_ms)
                   VALUES (?, ?, ?, ?, ?)""",
                (token_address, chain, overall_score, recommendation, duration_ms),
            )
            conn.commit()

    def get_total_usage(self, days: Optional[int] = None) -> dict:
        query = "SELECT SUM(input_tokens), SUM(output_tokens), SUM(cost_usd), COUNT(*) FROM token_usage"
        params = ()
        if days:
            query += " WHERE timestamp >= datetime('now', ?)"
            params = (f"-{days} days",)
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(query, params).fetchone()
            return {
                "input_tokens": row[0] or 0,
                "output_tokens": row[1] or 0,
                "total_cost_usd": row[2] or 0.0,
                "total_calls": row[3] or 0,
            }

    def get_daily_summary(self, days: int = 7) -> list:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                """SELECT DATE(timestamp) as day,
                          SUM(input_tokens) as input_tok,
                          SUM(output_tokens) as output_tok,
                          SUM(cost_usd) as cost,
                          COUNT(*) as calls
                   FROM token_usage
                   WHERE timestamp >= datetime('now', ?)
                   GROUP BY DATE(timestamp)
                   ORDER BY day DESC""",
                (f"-{days} days",),
            ).fetchall()
            return [
                {
                    "date": r[0],
                    "input_tokens": r[1],
                    "output_tokens": r[2],
                    "cost_usd": r[3],
                    "calls": r[4],
                }
                for r in rows
            ]

    def get_agent_breakdown(self) -> list:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                """SELECT agent,
                          SUM(input_tokens) as input_tok,
                          SUM(output_tokens) as output_tok,
                          SUM(cost_usd) as cost,
                          COUNT(*) as calls
                   FROM token_usage
                   GROUP BY agent
                   ORDER BY cost DESC"""
            ).fetchall()
            return [
                {
                    "agent": r[0],
                    "input_tokens": r[1],
                    "output_tokens": r[2],
                    "cost_usd": r[3],
                    "calls": r[4],
                }
                for r in rows
            ]
