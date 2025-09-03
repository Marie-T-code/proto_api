from flask import Flask, jsonify
import osmnx as ox
app = Flask(__name__)

@app.route("/rues/<lieu>")


def get_graph(lieu): 
        try:
                point = ox.geocode(lieu)
                G = ox.graph_from_point(point, dist=1000, network_type="walk")
                return jsonify({
                        "lieu": lieu, 
                        "nodes": len(G.nodes), 
                        "edges": len(G.edges)
                })
        except Exception as e: 
                return jsonify({"error": str(e)})

if __name__ == "__main__":
        app.run(host="0.0.0.0", port=8000, debug=True)