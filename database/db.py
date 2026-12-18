"""SQLite persistence layer for projects, mix designs, material library, and comparisons."""

from __future__ import annotations

import json
import sqlite3
import uuid
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from engine.models import MixDesignInput, MixDesignResult


DB_PATH = Path(__file__).resolve().parent / "mixdesign_pro.db"
DEFAULT_MATERIALS_PATH = Path(__file__).resolve().parent.parent / "data" / "materials_default.json"


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def _ensure_column(conn: sqlite3.Connection, table: str, column: str, definition: str) -> None:
    cols = {r[1] for r in conn.execute(f"PRAGMA table_info({table})").fetchall()}
    if column not in cols:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")


def init_db(db_path: Path = DB_PATH) -> None:
    """Create schema tables, apply session-isolation column migrations, and seed defaults."""
    conn = get_connection(db_path)
    try:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS mixes (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL DEFAULT 'default',
                project_name TEXT NOT NULL,
                mix_name TEXT NOT NULL,
                grade TEXT NOT NULL,
                methodology TEXT NOT NULL,
                exposure TEXT NOT NULL,
                total_cost_inr REAL NOT NULL,
                total_carbon_kgco2e REAL NOT NULL,
                compliance_status TEXT NOT NULL,
                inputs_json TEXT NOT NULL,
                results_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS materials (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL DEFAULT 'global',
                category TEXT NOT NULL,
                name TEXT NOT NULL,
                subtype TEXT NOT NULL,
                specific_gravity REAL NOT NULL,
                water_absorption_pct REAL NOT NULL,
                moisture_content_pct REAL NOT NULL,
                unit_price_inr_per_kg REAL NOT NULL,
                carbon_factor_kgco2e_per_kg REAL NOT NULL,
                data_provenance TEXT NOT NULL,
                is_user_defined INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT NOT NULL
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS comparisons (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL DEFAULT 'default',
                title TEXT NOT NULL,
                mix_ids_json TEXT NOT NULL,
                summary_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        _ensure_column(conn, "mixes", "session_id", "TEXT NOT NULL DEFAULT 'default'")
        _ensure_column(conn, "materials", "session_id", "TEXT NOT NULL DEFAULT 'global'")
        _ensure_column(conn, "comparisons", "session_id", "TEXT NOT NULL DEFAULT 'default'")
        conn.commit()

        count = cur.execute("SELECT COUNT(*) FROM materials WHERE is_user_defined = 0").fetchone()[0]
        if count == 0 and DEFAULT_MATERIALS_PATH.exists():
            with DEFAULT_MATERIALS_PATH.open("r", encoding="utf-8") as fh:
                payload = json.load(fh)
            now = _utc_now()
            for m in payload.get("materials", []):
                cur.execute(
                    """
                    INSERT OR IGNORE INTO materials (
                        id, session_id, category, name, subtype, specific_gravity,
                        water_absorption_pct, moisture_content_pct,
                        unit_price_inr_per_kg, carbon_factor_kgco2e_per_kg,
                        data_provenance, is_user_defined, updated_at
                    ) VALUES (?, 'global', ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
                    """,
                    (
                        m["id"],
                        m["category"],
                        m["name"],
                        m["subtype"],
                        float(m["specific_gravity"]),
                        float(m["water_absorption_pct"]),
                        float(m["moisture_content_pct"]),
                        float(m["unit_price_inr_per_kg"]),
                        float(m["carbon_factor_kgco2e_per_kg"]),
                        m["data_provenance"],
                        now,
                    ),
                )
            conn.commit()
    finally:
        conn.close()


def _serialize_result(result: MixDesignResult) -> str:
    data = asdict(result)
    return json.dumps(data, indent=2)


def save_mix(
    result: MixDesignResult,
    mix_id: Optional[str] = None,
    db_path: Path = DB_PATH,
    session_id: str = "default",
) -> str:
    """Insert or update a session-scoped mix design in SQLite."""
    init_db(db_path)
    mid = mix_id or str(uuid.uuid4())[:8]
    now = _utc_now()
    comp_status = result.durability.overall_status if result.durability else "Fail"
    conn = get_connection(db_path)
    try:
        existing = conn.execute(
            "SELECT session_id, created_at FROM mixes WHERE id = ?",
            (mid,),
        ).fetchone()
        if existing and existing["session_id"] != session_id:
            # Never overwrite another session's mix ID; allocate a new session-owned ID
            mid = str(uuid.uuid4())[:8]
            created = now
        else:
            created = existing["created_at"] if existing else now
        conn.execute(
            """
            INSERT OR REPLACE INTO mixes (
                id, session_id, project_name, mix_name, grade, methodology, exposure,
                total_cost_inr, total_carbon_kgco2e, compliance_status,
                inputs_json, results_json, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                mid,
                session_id,
                result.inputs.project_name,
                result.inputs.mix_name,
                result.inputs.grade,
                result.inputs.methodology,
                result.inputs.exposure,
                float(result.total_cost_inr_per_m3),
                float(result.total_carbon_kgco2e_per_m3),
                comp_status,
                json.dumps(result.inputs.to_dict()),
                _serialize_result(result),
                created,
                now,
            ),
        )
        conn.commit()
        return mid
    finally:
        conn.close()


def list_mixes(db_path: Path = DB_PATH, session_id: str = "default") -> list[dict[str, Any]]:
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            "SELECT * FROM mixes WHERE session_id = ? ORDER BY updated_at DESC",
            (session_id,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_mix(
    mix_id: str,
    db_path: Path = DB_PATH,
    session_id: str = "default",
) -> Optional[dict[str, Any]]:
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        row = conn.execute(
            "SELECT * FROM mixes WHERE id = ? AND session_id = ?",
            (mix_id, session_id),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def rename_mix(
    mix_id: str,
    new_project_name: str,
    new_mix_name: str,
    db_path: Path = DB_PATH,
    session_id: str = "default",
) -> None:
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        row = conn.execute(
            "SELECT inputs_json, results_json FROM mixes WHERE id = ? AND session_id = ?",
            (mix_id, session_id),
        ).fetchone()
        if not row:
            return
        inp = json.loads(row["inputs_json"])
        res = json.loads(row["results_json"])
        inp["project_name"] = new_project_name
        inp["mix_name"] = new_mix_name
        res["inputs"]["project_name"] = new_project_name
        res["inputs"]["mix_name"] = new_mix_name
        conn.execute(
            """
            UPDATE mixes
            SET project_name = ?, mix_name = ?, inputs_json = ?, results_json = ?, updated_at = ?
            WHERE id = ? AND session_id = ?
            """,
            (new_project_name, new_mix_name, json.dumps(inp), json.dumps(res), _utc_now(), mix_id, session_id),
        )
        conn.commit()
    finally:
        conn.close()


def duplicate_mix(
    mix_id: str,
    db_path: Path = DB_PATH,
    session_id: str = "default",
) -> Optional[str]:
    row = get_mix(mix_id, db_path, session_id=session_id)
    if not row:
        return None
    new_id = str(uuid.uuid4())[:8]
    now = _utc_now()
    inp = json.loads(row["inputs_json"])
    res = json.loads(row["results_json"])
    inp["mix_name"] = f"{inp['mix_name']} (Copy)"
    res["inputs"]["mix_name"] = inp["mix_name"]
    conn = get_connection(db_path)
    try:
        conn.execute(
            """
            INSERT INTO mixes (
                id, session_id, project_name, mix_name, grade, methodology, exposure,
                total_cost_inr, total_carbon_kgco2e, compliance_status,
                inputs_json, results_json, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                new_id,
                session_id,
                row["project_name"],
                inp["mix_name"],
                row["grade"],
                row["methodology"],
                row["exposure"],
                row["total_cost_inr"],
                row["total_carbon_kgco2e"],
                row["compliance_status"],
                json.dumps(inp),
                json.dumps(res),
                now,
                now,
            ),
        )
        conn.commit()
        return new_id
    finally:
        conn.close()


def delete_mix(mix_id: str, db_path: Path = DB_PATH, session_id: str = "default") -> None:
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        conn.execute(
            "DELETE FROM mixes WHERE id = ? AND session_id = ?",
            (mix_id, session_id),
        )
        conn.commit()
    finally:
        conn.close()


def list_materials(
    category: Optional[str] = None,
    db_path: Path = DB_PATH,
    session_id: str = "default",
) -> list[dict[str, Any]]:
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        if category:
            rows = conn.execute(
                """
                SELECT * FROM materials
                WHERE category = ? AND (is_user_defined = 0 OR session_id = ?)
                ORDER BY is_user_defined DESC, name ASC
                """,
                (category, session_id),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT * FROM materials
                WHERE is_user_defined = 0 OR session_id = ?
                ORDER BY category ASC, name ASC
                """,
                (session_id,),
            ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def save_material(
    material: dict[str, Any],
    db_path: Path = DB_PATH,
    session_id: str = "default",
) -> str:
    sg = float(material["specific_gravity"])
    abs_pct = float(material.get("water_absorption_pct", 0.0))
    moist_pct = float(material.get("moisture_content_pct", 0.0))
    price = float(material["unit_price_inr_per_kg"])
    carbon = float(material["carbon_factor_kgco2e_per_kg"])
    if sg <= 0.0 or price < 0.0 or carbon < 0.0 or abs_pct < 0.0 or moist_pct < 0.0:
        raise ValueError("Invalid material physical, cost, or carbon parameter.")

    init_db(db_path)
    mat_id = material.get("id") or f"usr_{str(uuid.uuid4())[:8]}"
    now = _utc_now()
    conn = get_connection(db_path)
    try:
        existing = conn.execute("SELECT session_id, is_user_defined FROM materials WHERE id = ?", (mat_id,)).fetchone()
        if existing and (existing["is_user_defined"] == 0 or existing["session_id"] != session_id):
            mat_id = f"usr_{str(uuid.uuid4())[:8]}"
        conn.execute(
            """
            INSERT OR REPLACE INTO materials (
                id, session_id, category, name, subtype, specific_gravity,
                water_absorption_pct, moisture_content_pct,
                unit_price_inr_per_kg, carbon_factor_kgco2e_per_kg,
                data_provenance, is_user_defined, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                mat_id,
                session_id,
                material["category"],
                material["name"],
                material.get("subtype", ""),
                sg,
                abs_pct,
                moist_pct,
                price,
                carbon,
                material.get("data_provenance", "User-provided"),
                int(material.get("is_user_defined", 1)),
                now,
            ),
        )
        conn.commit()
        return mat_id
    finally:
        conn.close()


def delete_material(
    material_id: str,
    db_path: Path = DB_PATH,
    session_id: str = "default",
) -> None:
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        conn.execute(
            "DELETE FROM materials WHERE id = ? AND is_user_defined = 1 AND session_id = ?",
            (material_id, session_id),
        )
        conn.commit()
    finally:
        conn.close()


def save_comparison(
    title: str,
    mix_ids: list[str],
    summary: dict[str, Any],
    db_path: Path = DB_PATH,
    session_id: str = "default",
) -> str:
    init_db(db_path)
    comp_id = f"cmp_{str(uuid.uuid4())[:8]}"
    conn = get_connection(db_path)
    try:
        conn.execute(
            "INSERT INTO comparisons (id, session_id, title, mix_ids_json, summary_json, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (comp_id, session_id, title, json.dumps(mix_ids), json.dumps(summary), _utc_now()),
        )
        conn.commit()
        return comp_id
    finally:
        conn.close()


def list_comparisons(db_path: Path = DB_PATH, session_id: str = "default") -> list[dict[str, Any]]:
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            "SELECT * FROM comparisons WHERE session_id = ? ORDER BY created_at DESC",
            (session_id,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def input_from_saved_row(row: dict[str, Any]) -> MixDesignInput:
    """Reconstruct a MixDesignInput from a saved database row."""
    raw = json.loads(row["inputs_json"])
    return MixDesignInput(**raw)
