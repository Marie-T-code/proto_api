# 1. imports et config

from flask import Flask, jsonify
from flask_cors import CORS 
import osmnx as ox
import json
import requests 
import logging
from osmnx.routing import route_to_gdf


app = Flask(__name__)
CORS(app) 


# 1. configuration logging

logging.basicConfig(
     level = logging.INFO, 
     format = "%(asctime)s - %(levelname)s - %(message)s"
)

# 2. fonctions utilitaires


def construire_graphe(lieu_ou_coord, distance=1000, mode="walk"):
        """
        Construit un graphe OSMnx centré :
        - soit sur un lieu nommé (str), géocodé via geocode_fallback()
        - soit sur un tuple de coordonnées (lat, lon)
    
        Paramètres :
        - lieu_ou_coord : str ou tuple
        - distance : rayon en mètres autour du point central
        - mode : 'walk', 'bike', 'drive', etc.
        """
        if isinstance(lieu_ou_coord, str): 
                point = geocode_fallback(lieu_ou_coord)
        
        else:
                point = lieu_ou_coord
        G = ox.graph_from_point(point, dist=distance, network_type=mode)
        return G



# Lieux fixes connus manuellement si Nominatim échoue
POI_FIXES = {
    "gare de nevers": (46.98981, 3.14979),
    "gare": (46.98981, 3.14979),
    "sncf": (46.98981, 3.14979),
    "gare sncf": (46.98981, 3.14979),
    "nevers": (46.9900, 3.1500)  
}

# Géocodage direct via requête HTTP Nominatim (plus fiable que geopy sur accents/espaces)
def geocode_direct(lieu):
    try:
        params = { 
            "q": lieu, 
            "format": "json", 
            "bounded": 1, 
            "viewbox": "3.140,47.000,3.180,46.980",  
            "limit": 1 
        }
        response = requests.get("https://nominatim.openstreetmap.org/search", params=params, headers={"User-Agent": "nevers_app"}, timeout=5) 
        data = response.json() 
        if data: 
            lat = float(data[0]["lat"]) 
            lon = float(data[0]["lon"])
            logging.debug(f" Géocodé via requête HTTP : {lat}, {lon}") 
            return (lat, lon) 
        else:
            raise ValueError("Aucun résultat trouvé") 
    except Exception as e: 
        logging.error(f"[ERREUR] geocode_direct : {e}") 
        raise 


def geocode_fallback(lieu):
    """
    Tente de géocoder via Nominatim (requête HTTP directe),
    puis fallback vers POI_FIXES si nécessaire.
    """ 
    try:
        return geocode_direct(lieu) 
    except Exception as e: 
        lieu_normalise = lieu.lower().strip() 
        if lieu_normalise in POI_FIXES: 
            logging.debug(f"Fallback POI fixe pour : {lieu}") 
            return POI_FIXES[lieu_normalise]
        else: 
            raise ValueError(f"[ERREUR] Aucun résultat trouvé pour : {lieu}") from e



#routes Flask

        
# itinéraire entre deux lieux /itineraire/<origine>/<destination>
@app.route("/itineraire/<origine>/<destination>")
def get_itineraire(origine, destination): 
    try: 
        point_o = geocode_fallback(origine)
        point_d = geocode_fallback(destination)
        logging.debug(f" Coord origine : {point_o}")
        logging.debug(f" Coord destination : {point_d}")

        center = ((point_o[0] + point_d[0]) / 2, (point_o[1] + point_d[1]) / 2)
        G = construire_graphe(center, distance=1500)
        
        logging.info(f"Graphe construit : {len(G.nodes)} noeuds, {len(G.edges)} arêtes")

        node_o_id, dist_o = ox.distance.nearest_nodes(G, point_o[1], point_o[0], return_dist=True)
        node_d_id, dist_d = ox.distance.nearest_nodes(G, point_d[1], point_d[0], return_dist=True)
        
        logging.debug(f"Nearest origine: {node_o_id} (dist={dist_o:.1f} m) | "
                      f"destination: {node_d_id} (dist={dist_d:.1f} m)")

        # replacement "if node not in G (node sera toujours ds G)"
        MAX_DIST = 1000  # mètres (à ajuster selon le rayon)
        if dist_o > MAX_DIST or dist_d > MAX_DIST:
            raise ValueError("Les points sont trop éloignés du réseau")

        route = ox.shortest_path(G, node_o_id, node_d_id, weight="length")

        if route is None or len(route) == 0:
            raise ValueError("Aucun itinéraire trouvé")

        
        gdf_route = route_to_gdf(G, route)
        geojson_dict = json.loads(gdf_route.to_json())

        return jsonify(geojson_dict)
    
    except Exception as e: 
        logging.error(f"[ERREUR] Itinéraire : {e}")
        return jsonify({"error": str(e)}), 400


# 4. lancer serveur 

if __name__ == "__main__":
        app.run(host="0.0.0.0", port=8001, debug=True)

