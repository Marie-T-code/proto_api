console.log('chemin OK carte.js loaded')

var map = L.map('map').setView([46.99, 3.157], 15); 
const osm = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    minZoom:13, 
    maxZoom: 18, 
    attribution: '&copy; <a href="http://www.openstreetmap.org/copyright">OpenStreetMap</a>'
}).addTo(map); 

// fetch('http://127.0.0.1:8001/geojson/nevers')
// .then(response => {
//     if(!response.ok){
//         throw new Error(`erreur HTTP: ${response.status}`);
//     }
//     return response.json(); 
// })
// .then(data => {
//     console.log('données reçues', data); 
//     console.log('type de données:', typeof data); 
//     console.log("data.features: ", data.features);

//     if(!data.features || data.features.length === 0){
//         console.warn('aucune donée trouvée'); 
//         alert('aucune route trouvée'); 
//         return
//     }

//     L.geoJSON(data).addTo(map); 
// });

// alternative au fetch .then plus moderne : 

async function chargerGeoJSON() {
    try {
        const response = await fetch('http://127.0.0.1:8001/geojson/nevers');
        if (!response.ok) {
            throw new Error(`erreur HTTP: ${response.status}`);
        }
        const data = await response.json();
        console.log('données reçues', data);
        if (!data.features || data.features.length === 0) {
            console.warn('aucune donnée trouvée');
            alert('aucune route trouvée');
            return;
        }
        L.geoJSON(data).addTo(map);
    } catch (error) {
        console.error('Erreur de chargement:', error);
    }
}

chargerGeoJSON();

let itineraireGeojson;  // variable globale

fetch("http://127.0.0.1:8001/itineraire/palais%20ducal/Mus%C3%A9e%20de%20la%20Fa%C3%AFence%20de%20Nevers"
)
  .then(response => response.json())
  .then(data => {
    console.log("Itinéraire reçu :", data);
    itineraireGeojson = data; // stocke pour usage ultérieur

    const layer = L.geoJSON(data, {
      style: {
        color: "red",
        weight: 6
      }
    }).addTo(map);

    map.fitBounds(layer.getBounds());
  })
  .catch(error => {
    console.error("Erreur itinéraire :", error);
  });

  // debug viewbox

  // Définir les coins de la viewbox
const southWest = L.latLng(46.980, 3.140);
const northEast = L.latLng(47.000, 3.180);

// Créer le rectangle
const bounds = L.latLngBounds(southWest, northEast);

L.rectangle(bounds, {
    color: "#ff7800",
    weight: 2,
    fillOpacity: 0.1
}).addTo(map);

// Zoom automatique sur la viewbox
map.fitBounds(bounds);