problème de viewbox VS nom de gare. Reprendre de là pour l'itinéraire au 06/08

résumé d'une fonction d'itinéraire OSMnx : 



Entrée : /itineraire/<origine>/<destination> → strings

Géocodage : geocode_fallback → (lat, lon) pour O et D

Centre : moyenne lat/lon → construction du graphe (rayon)

Ancrage : nearest_nodes(G, x=lon, y=lat, return_dist=…)

Garde-fous : vérifier que les nœuds ∈ G.nodes

Chemin : ox.shortest_path(..., weight="length")

Sortie : route_to_gdf → GeoJSON → jsonify

Erreurs : except Exception as e → log + {"error": "..."}