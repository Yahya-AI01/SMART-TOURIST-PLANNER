from pathlib import Path
import pandas as pd
DATA=Path("data/processed")
def clean():
    """Supprime les doublons et lignes incomplètes sans fabriquer de données."""
    for filename,keys in [("cities.csv",["city_id"]),("routes.csv",["origin","destination"]),
                          ("attractions.csv",["attraction_id"])]:
        p=DATA/filename
        if p.exists():
            df=pd.read_csv(p).drop_duplicates(keys).dropna()
            df.to_csv(p,index=False)
if __name__=="__main__":
    clean(); print("Nettoyage terminé.")
