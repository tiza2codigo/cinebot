"""Carga del catálogo de películas de CineBot."""
from pathlib import Path

import pandas as pd

from cinebot.config import settings

DATA = settings.data_dir


def load_catalog(path: Path = DATA / "movies.csv") -> pd.DataFrame:
    """Carga el catálogo y añade la década y el beneficio."""
    df = pd.read_csv(path, parse_dates=["release_date"])
    df["decade"] = df["year"] // 10 * 10
    df["profit"] = df["revenue_musd"] - df["budget_musd"]
    return df
