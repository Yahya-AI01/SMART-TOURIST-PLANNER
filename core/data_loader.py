
from pathlib import Path
import pandas as pd


def safe_read_csv(file_path):
    """
    Lit un fichier CSV sans faire planter l'application
    si le fichier n'existe pas ou s'il est vide.
    """

    path = Path(file_path)

    # Vérifier que le fichier existe
    if not path.exists():
        return None

    # Vérifier qu'il contient quelque chose
    if path.stat().st_size == 0:
        return None

    try:
        return pd.read_csv(path)

    except pd.errors.EmptyDataError:
        return None

    except Exception as error:
        print(f"Erreur de lecture {path}: {error}")
        return None
