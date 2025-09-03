import osmnx as ox

lieux = [
    "Gare de Nevers, Nevers, France",
    "Musée de la Faïence de Nevers, Nevers, France"
]

for lieu in lieux:
    try:
        point = ox.geocode(lieu)
        print(f"{lieu} → {point}")
    except Exception as e:
        print(f"Échec géocodage pour {lieu} : {e}")