from flask import Flask, request, jsonify, render_template, Response
import requests
import json
import csv
import io
import os

app = Flask(__name__)

SERPAPI_KEY = os.environ.get("SERPAPI_KEY", "6a4cc4610cdd81028d3a69e39b1fbb3f53c75c0ca2999611bb0a5f5a11cdd40c")
SERPAPI_URL = "https://serpapi.com/search"


def fetch_google_results(query: str, num: int = 10) -> list:
    params = {
        "q": query,
        "api_key": SERPAPI_KEY,
        "engine": "google",
        "num": num,
        "hl": "cs",
        "gl": "cz",
    }
    response = requests.get(SERPAPI_URL, params=params, timeout=15)
    response.raise_for_status()
    data = response.json()
    organic = data.get("organic_results", [])
    results = []
    for i, item in enumerate(organic, start=1):
        results.append({
            "position": i,
            "title": item.get("title", ""),
            "url": item.get("link", ""),
            "displayed_url": item.get("displayed_link", ""),
            "snippet": item.get("snippet", ""),
        })
    return results


def results_to_csv(results: list) -> str:
    if not results:
        return ""
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)
    return output.getvalue()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/search")
def search():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"error": "Zadejte klíčové slovo"}), 400
    try:
        results = fetch_google_results(query)
        return jsonify({"query": query, "count": len(results), "results": results})
    except requests.HTTPError as e:
        return jsonify({"error": f"SerpAPI chyba: {e}"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/export")
def export():
    query = request.args.get("q", "").strip()
    fmt = request.args.get("format", "json").lower()
    if not query:
        return jsonify({"error": "Zadejte klíčové slovo"}), 400
    try:
        results = fetch_google_results(query)
        if fmt == "csv":
            csv_data = results_to_csv(results)
            return Response(
                csv_data,
                mimetype="text/csv",
                headers={"Content-Disposition": 'attachment; filename="results.csv"'}
            )
        else:
            json_data = json.dumps({"query": query, "results": results}, ensure_ascii=False, indent=2)
            return Response(
                json_data,
                mimetype="application/json",
                headers={"Content-Disposition": 'attachment; filename="results.json"'}
            )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
