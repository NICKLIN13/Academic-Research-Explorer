import logging
from flask import Flask, jsonify, request
from flask_cors import CORS
from mysql_utils import add_to_favorites, clear_favorites, get_favorites, most_researches_university, search_faculty, top_publications  
from mongodb_utils import get_mongo_db, get_top_keywords
from neo4j_utils import get_professors_and_papers_by_keyword


# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


# ------------------------ WIDGET 1 & 2 API ENDPOINTS ------------------------

# MySQL: Widget 1
@app.route("/most_researches_university", methods=["GET"])
def get_most_researches_university_data():
    data = most_researches_university()
    return data

# MySQL: Widget 2
@app.route("/top_publications", methods=["GET"])
def get_top_publications_data():
    university_name = request.args.get("university")
    data = top_publications(university_name)
    return data


# ------------------------ WIDGET 3 & 4 API ENDPOINTS ------------------------

# MongoDB: Widget 3
@app.route('/get_popular_keywords', methods=['GET'])
def get_popular_keywords():
    db = get_mongo_db()
    if db is None:
        logger.warning("MongoDB connection failed.")
        return jsonify([])

    try:
        years_param = request.args.get("years")
        if years_param is None:
            logger.error("Missing 'years' query parameter.")
            return jsonify({"error": "Missing 'years' query parameter"}), 400

        years = int(years_param)
        result = get_top_keywords(db, years)
        logger.debug(f"Top keywords: {result}")
        return jsonify(result)
    except ValueError:
        logger.error("'years' parameter must be an integer.")
        return jsonify({"error": "'years' must be an integer"}), 400
    except Exception as e:
        logger.error(f"Error in get_popular_keywords route: {e}")
        return jsonify([])

# Neo4j: Widget 4
@app.route('/get_professors_by_keyword', methods=['GET'])
def get_professors_by_keyword():
    keyword_name = request.args.get('keyword')
    if not keyword_name:
        logger.warning("Missing 'keyword' query parameter.")
        return jsonify([])

    try:
        logger.debug(f"Fetching professors and papers by keyword: {keyword_name}")
        records = get_professors_and_papers_by_keyword(keyword_name)
        seen = set()
        unique_records = []
        
        for record in records:
            professor = record['professor'].strip()
            paper = record['paper'].strip()

            import re
            normalized_paper = re.sub(r'[^\w\s]', '', paper.lower())
            key = (professor.lower(), normalized_paper)
            
            if key not in seen:
                seen.add(key)
                unique_records.append({'professor': professor, 'paper': paper})
        
        logger.debug(f"Professors and papers data (after duplicate removal): {len(unique_records)} unique records from {len(records)} total")
        return jsonify(unique_records)
    except Exception as e:
        logger.error(f"Error in /get_professors_by_keyword: {e}")
        return jsonify([])


# ------------------------ WIDGET 5 & 6 API ENDPOINTS ------------------------

# MySQL: Widget 5
@app.route("/search_faculty", methods=["GET"])
def get_search_faculty_data():
    data = search_faculty()
    return data

@app.route("/add_to_favorites", methods=["POST"])
def add_to_favorites_data():
    data = add_to_favorites()
    return data

# MySQL: Widget 6
@app.route("/get_favorites", methods=["GET"])
def get_favorites_data():
    data = get_favorites()
    return data

@app.route("/clear_favorites", methods=["POST"])
def clear_favorites_data():
    data = clear_favorites()
    return data


# ------------------------ MAIN ------------------------

if __name__ == "__main__":
    app.run(debug=True)
