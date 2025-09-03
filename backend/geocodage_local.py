
# géocodage controlé => 'viewbox' qui passe pas dans osmnx donc on prend nominatim)
from geopy.geocoders import Nominatim #transforme adresses en coord lat long et inversement

# Initialisation du géocodeur + viewbox limitée à Nevers
# note : but utiliser la viewbox de Nominatim pour restrindre la recherche geographiquement, rappel : ox.geocode() existe en osmnx mais sans viewbox
geolocator = Nominatim(user_agent="nevers_routing_app")
viewbox = ((3.140, 46.980), (3.180, 47.000))  #<= à retenir, format en tulpe, différent des 4 coordonnées une après l'autre

# Lieux fixes connus manuellement si Nominatim échoue
POI_FIXES = {
    "gare de nevers": (46.98981, 3.14979),
    "gare": (46.98981, 3.14979),
    "sncf": (46.98981, 3.14979),
    "gare sncf": (46.98981, 3.14979),
    "nevers": (46.9900, 3.1500)  # point central approximatif
}



def geocode_local(lieu):
    try:
        lieu_normalise = lieu.lower()

        # Fallback manuel si le lieu est dans les POI fixes
        if lieu_normalise in POI_FIXES:
            print(f"[DEBUG] Lieu fixe utilisé pour : {lieu}")
            return POI_FIXES[lieu_normalise]

        # Sinon on interroge Nominatim
        location = geolocator.geocode(lieu, viewbox=viewbox, bounded=True)

        if location is None:
            raise ValueError(f"Aucun résultat dans la zone pour : {lieu}")

        print(f"[DEBUG] Géocodé : {lieu} → ({location.latitude}, {location.longitude})")
        return location.latitude, location.longitude

    except Exception as e:
        print(f"Erreur geocode pour {lieu} : {e}")
        raise


