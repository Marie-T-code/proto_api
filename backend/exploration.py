# 1. imports et config

from flask import Flask, jsonify
from flask_cors import CORS # permet de lire depuis plusieurs URL (8001 et localhost)
import osmnx as ox
import json
# géocodage controlé => 'viewbox' qui passe pas dans osmnx donc on prend nominatim)
from geopy.geocoders import Nominatim #transforme adresses en coord lat long et inversement
import requests # la recherche par mot clef dans la barre de recherche http foire alors que les lieux existent dans nomatim.openstreetmaps, au lieu de passer par POI en dictionnaires, on devra faire une requête en GET dans geocode_direct


app = Flask(__name__)
CORS(app) # autorise toutes les origines, à faire en phase de test uniquement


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
        if isinstance(lieu_ou_coord, str): # isinstance(objet, type) renvoie un booléen TRUe si objet est de type type, false sinon. 
                point = geocode_fallback(lieu_ou_coord)
        
        else:
                point = lieu_ou_coord
        G = ox.graph_from_point(point, dist=distance, network_type=mode)
        return G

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

# Géocodage direct via requête HTTP Nominatim (plus fiable que geopy sur accents/espaces)
def geocode_direct(lieu):
    try:
        params = { #respecter les param nominatim (cf doc officielle)
            "q": lieu, #(string)
            "format": "json", # (json ou xml)
            "bounded": 1, #(int 1 = oui bounded à la vb)
            "viewbox": "3.140,47.000,3.180,46.980",  # ou 3.180,47.000,3.140,46.980 (ordre inversé Ou No / Es Su - [minlon, minlat, maxlon, maxlat] pour nominatim, contrairement à l'ordre "habituel" : Ou, Su, Es, No)
            "limit": 1 #(prendre qu'une seule réponse)
        }
        response = requests.get("https://nominatim.openstreetmap.org/search", params=params, headers={"User-Agent": "nevers_app"}, timeout=5) #requête en get à l'API nominatim lieu en param de recherche
        data = response.json() #attente reponse geocodage json (strings et liste de dictionnaires, liste d'un dictionnaire si limit=1) et stockage ds data
        if data: #vérifié que la liste est pas vide
            lat = float(data[0]["lat"]) #transforme la valeur en string associé à la clef lat en float
            lon = float(data[0]["lon"])
            print(f"[DEBUG] Géocodé via requête HTTP : {lat}, {lon}") #affiche les cordonnées pour debug
            return (lat, lon) #renvoie le tulpe de coordonnées géographiques
        else:
            raise ValueError("Aucun résultat trouvé") #erreur qui s'active uniquement si data est vide. Sera atrappée par "except"
    except Exception as e: #couvre toutes les exceptions standard et ratrappe ValueError du try
        print(f"[ERREUR] geocode_direct : {e}") #l'erreur stockée dans e est affichée
        raise #l'erreur est renvoyée vers l'appelant (try/except plus haut s'il existe) ou s'arrête


def geocode_fallback(lieu):
    """
    Tente de géocoder via Nominatim (requête HTTP directe),
    puis fallback vers POI_FIXES si nécessaire.
    """ #documentation, doncultable dans n'importe quel IDE ou terminal avec print ou help(geocode_fallback.__doc__)
    try: #appeler geocode_direct avec param lieu
        return geocode_direct(lieu) #si ok, retourner le tulpe des coordonnées
    except Exception as e: #on trouve pas de lieu, on revient dans fallback
        lieu_normalise = lieu.lower().strip() #nettoyage (minuscules et pas d'espaces en début et fin de string)
        if lieu_normalise in POI_FIXES: #on regarde si le nom de lieu est dans POI_FIXES
            print(f"[DEBUG] Fallback POI fixe pour : {lieu}") #on s'en assure en print
            return POI_FIXES[lieu_normalise] #on retourne les coordonnées du lieu
        else: #sinon, on lance une nouvelle erreur et on imprime e dans le terminal pour savoir d'où ça vient
            raise ValueError(f"[ERREUR] Aucun résultat trouvé pour : {lieu}") from e




#routes Flask

# route 1 : infos graphe /rues/<lieu>
@app.route("/rues/<lieu>")

def get_graph(lieu): 
        try:
                G = construire_graphe(lieu)
                #(2)
                # choisir arbitrairement l'un des premiers noeuds
                node_id = list(G.nodes)[0]

                # récupérer les données du noeud
                node_data = G.nodes[node_id]
                # affichage console
                print(f" ID du noeud : {node_id}")
                print("données du noeud :", node_data)

                #(3)
                node_lat = node_data['y']
                node_long = node_data['x']
                print(f"les coordonnées latitudinales de {node_id} sont : {node_lat}")
                print (f"les coordonnées longitudinales de {node_id} sont : {node_long}")

                #(1)
                print(f"ici {lieu} : {len(G.nodes)} noeuds, {len(G.edges)} arrêtes")
                #(1) tjrs print avant le return; 
                # f" est l'équivalent des templates litterals, 
                # {lieu} dans un f string litteral ou f-string, les expressions entre {} sont automatiquement remplacées par leurs valeur
                return jsonify({
                        "lieu": lieu, 
                        "nodes": len(G.nodes), 
                        "edges": len(G.edges)
                })
        
        except Exception as e: 
                print(f"erreur pour le {lieu} : {e}")
                #prévoir un print d'exception si bug du print
                return jsonify({"error": str(e)})
        
        
# route 2 : geoJSON des rues /geojson/<lieu>

@app.route("/geojson/<lieu>")
def geojson_rues(lieu):
        try:
                G= construire_graphe(lieu)
                edges = ox.graph_to_gdfs(G, nodes=False, edges=True)
                #tranforme le graphe G en geodataframe (objet Pandas avec géométrie). nodes=False => evite de récupérer deux geodataframe, on ne garde que edges. 
                #ce geodataframe contiendra une ligne par tronçon avec la géom (linestring), es attributes osm, les identifiants de début (u) et fin(v)
                geojson_dict = json.loads(edges.to_json())
                # convertit le gdf edges en une chaîne JSON (edges.to_json)
                # interprete cette chaine pour produire un dictionnaire python (json.loads(...)) lisible par jsonify ensuite
                # jsonify a besoin soit d'un dictionnaire soit d'une liste pour fonctionner, pas d'une chaine
                return jsonify(geojson_dict)
        except Exception as e: 
                print(f"Erreur Geojson : {e}")
                return jsonify({"error": str(e)})
        
# route 3 itinéraire entre deux lieux /itineraire/<origine>/<destination>
@app.route("/itineraire/<origine>/<destination>")
def get_itineraire(origine, destination): #passer en param ce qui aura été entré dans origine et desintation dans la route http
    try: 
        point_o = geocode_fallback(origine)
        point_d = geocode_fallback(destination)
        print(f"[DEBUG] Coord origine : {point_o}")
        print(f"[DEBUG] Coord destination : {point_d}")

        center = ((point_o[0] + point_d[0]) / 2, (point_o[1] + point_d[1]) / 2)
        # calculer la moyenne de la lat et long (point origine, point destionation le tout /2 ) et trouver le milieu géographique  
        G = construire_graphe(center, distance=1500)
        #  construire un graphe de 1500m de diamètre à partir de ce centre

        print(f"[DEBUG] Graphe construit : {len(G.nodes)} noeuds, {len(G.edges)} arrêtes")

        #  rattacher l'utilisateur au graphe : 
        node_o = ox.distance.nearest_nodes(G, point_o[1], point_o[0], return_dist=True)
        node_d = ox.distance.nearest_nodes(G, point_d[1], point_d[0], return_dist=True)
        
        #  on print les nodes_o, grâce à return_dist=True, on vérifie que les points GPS sont pas trop loin des noeuds, contrôle de la qualité du rattachement
        print(f"[DEBUG] Nearest node origine : {node_o}")
        print(f"[DEBUG] Nearest node destination : {node_d}")

        # prevoir une erreur si les noeuds d'ancrage ne se retrouvent pas dans le graphe
        if node_o[0] not in G.nodes:
            raise ValueError(f"Le noeud origine {node_o[0]} n'est pas dans le graphe.")
        if node_d[0] not in G.nodes:
            raise ValueError(f"Le noeud destination {node_d[0]} n'est pas dans le graphe.")

        # création de l'itinéraire
        route = ox.shortest_path(G, node_o[0], node_d[0], weight="length")

        # prévoir le cas où l'itinéraire ne contient aucun id)
        if route is None or len(route) == 0:
            raise ValueError("Aucun itinéraire trouvé")

        #rennvoyer le résultat sous une version exploitable par leaflet (geojson) Confère fichier tests_routes.py pour plus de détails
        from osmnx.routing import route_to_gdf
        gdf_route = route_to_gdf(G, route)
        geojson_dict = json.loads(gdf_route.to_json())

        return jsonify(geojson_dict)
    
    # attraper toutes les erreurs possible dans le try, le return jsonify les affiche côté client car Flask doit toujours afficher quelque chose côté client. 
    except Exception as e: 
        print(f"[ERREUR] Itinéraire : {e}")
        return jsonify({"error": str(e)})





# 4. lancer serveur 

if __name__ == "__main__":
        app.run(host="0.0.0.0", port=8001, debug=True)


# exploration.py : afficher le nombre de noeuds et d'arrêtes (1)
# inspecter un noeud au hasard (2)
# afficher les données geigraohiques d'un lieu (3)
# mutualiser du code pour ne pas avoir à recréer un graphe dans deux fonctions différentes (json et geosjon) (4)