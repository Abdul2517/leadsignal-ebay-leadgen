"""Generates downloadable CSV / Excel exports of lead data."""
from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Sequence

import pandas as pd

from app.core.config import settings
from app.models.lead import Lead

EXPORT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)

COLUMNS = [
    "ebay_username",
    "store_name",
    "ebay_store_url",
    "category",
    "feedback_score",
    "positive_feedback_percent",
    "location",
    "website_url",
    "public_email",
    "public_phone",
    "linkedin_url",
    "enrichment_status",
    "created_at",
]


def _leads_to_dataframe(leads: Sequence[Lead]) -> pd.DataFrame:
    rows = []
    for lead in leads:
        latest_score = max(lead.scores, key=lambda s: s.created_at) if lead.scores else None
        row = {col: getattr(lead, col, None) for col in COLUMNS}
        row["ai_score"] = latest_score.score if latest_score else None
        row["ai_grade"] = latest_score.grade if latest_score else None
        rows.append(row)
    columns = COLUMNS + ["ai_score", "ai_grade"]
    return pd.DataFrame(rows, columns=columns)


class ExportService:
    def export_csv(self, leads: Sequence[Lead], filename_prefix: str = "leads") -> tuple[str, int]:
        df = _leads_to_dataframe(leads)
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        filename = f"{filename_prefix}_{timestamp}.csv"
        path = os.path.join(EXPORT_DIR, filename)
        df.to_csv(path, index=False)
        return path, len(df)

    def export_xlsx(self, leads: Sequence[Lead], filename_prefix: str = "leads") -> tuple[str, int]:
        df = _leads_to_dataframe(leads)
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        filename = f"{filename_prefix}_{timestamp}.xlsx"
        path = os.path.join(EXPORT_DIR, filename)
        with pd.ExcelWriter(path, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Leads")
            worksheet = writer.sheets["Leads"]
            for i, col in enumerate(df.columns, start=1):
                max_len = max(df[col].astype(str).map(len).max() if not df.empty else 0, len(col)) + 2
                worksheet.column_dimensions[worksheet.cell(row=1, column=i).column_letter].width = min(max_len, 50)
        return path, len(df)


export_service = ExportService()
