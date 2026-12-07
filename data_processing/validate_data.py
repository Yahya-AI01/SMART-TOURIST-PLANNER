from pathlib import Path
import pandas as pd
def validate():
    """Vérifie la présence des colonnes minimales des trois CSV."""
    specs={"cities.csv":["city_id","name","latitude","longitude"],
           "routes.csv":["origin","destination","distance_km","duration_min"],
           "attractions.csv":["attraction_id","city_id","name","latitude","longitude"]}
    for name,cols in specs.items():
        p=Path("data/processed")/name
        if not p.exists(): print(name,"ABSENT"); continue
        df=pd.read_csv(p); missing=set(cols)-set(df.columns)
        print(name,len(df),"lignes; colonnes manquantes:",missing)
if __name__=="__main__": validate()
