from flask import Flask, Response, jsonify
import requests
import xml.etree.ElementTree as ET
import os

app = Flask(__name__)

def obtener_capas_gibs():
    print("Consultando capas disponibles en GIBS...")
    url = "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/1.0.0/WMTSCapabilities.xml"
    r = requests.get(url)
    capas = {}
    if r.status_code == 200:
        xml = ET.fromstring(r.text)
        for layer in xml.findall(".//{http://www.opengis.net/wmts/1.0}Layer"):
            nombre = layer.find("{http://www.opengis.net/ows/1.1}Identifier").text
            formato = layer.find("{http://www.opengis.net/wmts/1.0}Format")
            formatos = formato.text if formato is not None else "image/jpeg"

            tile_matrix = layer.find("{http://www.opengis.net/wmts/1.0}TileMatrixSetLink/{http://www.opengis.net/wmts/1.0}TileMatrixSet")
            resolucion = tile_matrix.text if tile_matrix is not None else "GoogleMapsCompatible_Level9"
            capas[nombre] = resolucion
        print(f"Se encontraron {len(capas)} capas disponibles en GIBS.")
    else:
        print(f"Error al consultar capas: {r.status_code}")
    return capas

CAPAS_GIBS = obtener_capas_gibs()

@app.route('/')
def index():
    html = "<h2>Servidor Público GIBS</h2>"
    html += f"<p>Capas disponibles: {len(CAPAS_GIBS)}</p><ul>"
    for nombre, resolucion in sorted(CAPAS_GIBS.items()):
        ejemplo = f"/tiles/{nombre}/2025-10-04/4/7/6.png"
        html += f"<li><b>{nombre}</b> → {resolucion} <br><a href='{ejemplo}' target='_blank'>🔗 Ver ejemplo</a></li>"
    html += "</ul>"
    return html

@app.route('/tiles/<layer>/<date>/<int:z>/<int:x>/<int:y>.png')
def get_tile(layer, date, z, x, y):
    level = CAPAS_GIBS.get(layer, "GoogleMapsCompatible_Level9")
    url = f"https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/{layer}/default/{date}/{level}/{z}/{y}/{x}.jpg"
    print(f"Reenviando: {url}")
    r = requests.get(url)
    if r.status_code == 200:
        return Response(r.content, content_type="image/jpeg")
    else:
        return Response(f"Error al descargar {layer}: {r.status_code}", status=r.status_code)

@app.route('/capas')
def listar_capas():
    return jsonify(CAPAS_GIBS)

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
