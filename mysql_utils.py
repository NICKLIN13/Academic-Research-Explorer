import pymysql
from flask import jsonify, request

# ------------------------ MySQL CONFIG ------------------------
MYSQL_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "12345678",
    "database": "academicworld",
}

# ------------------------ WIDGET 1 & 2 FUNCTIONS ------------------------
def most_researches_university():
    connection = pymysql.connect(**MYSQL_CONFIG)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT sub_query.university_name, SUM(sub_query.nums_of_publication) AS nums
                FROM (
                    SELECT u.name AS university_name, COUNT(fp.publication_Id) AS nums_of_publication
                    FROM faculty f, university u, faculty_publication fp
                    WHERE f.university_Id = u.id AND f.id = fp.faculty_Id
                    GROUP BY fp.faculty_Id
                    ORDER BY COUNT(fp.publication_Id) DESC
                ) AS sub_query
                GROUP BY sub_query.university_name
                ORDER BY SUM(sub_query.nums_of_publication) DESC
                LIMIT 10;
            """
            )
            result = cursor.fetchall()
            return jsonify([{"university_name": row[0], "nums": int(row[1])} for row in result]), 200
    finally:
        connection.close()

def top_publications(university_name):
    if not university_name:
        return jsonify({"error": "Missing university name"}), 400
    
    connection = pymysql.connect(**MYSQL_CONFIG)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT DISTINCT u.name AS university, p.title, p.num_citations
                FROM faculty f, university u, faculty_publication fp, publication p
                WHERE f.university_Id = u.id AND f.id = fp.faculty_Id AND p.ID = fp.publication_Id
                    AND u.name = %s
                ORDER BY p.num_citations DESC
                LIMIT 10;
            """,
                (university_name,),
            )
            result = cursor.fetchall()
            data = [
                {"university": row[0], "title": row[1], "num_citations": row[2]}
                for row in result
            ]
            return jsonify(data), 200
    finally:
        connection.close()

# ------------------------ WIDGET 5 & 6 FUNCTIONS ------------------------
searched_faculty = []
favorite_faculty = []

def search_faculty():
    try:
        name_query = request.args.get("name")
        if not name_query:
            return jsonify({"error": "Name query is required"}), 400

        connection = pymysql.connect(**MYSQL_CONFIG)
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT 
                        f.name AS faculty_name,
                        u.name AS university_name,
                        GROUP_CONCAT(k.name ORDER BY fk.score DESC SEPARATOR ', ') AS top_keywords
                    FROM faculty f
                    JOIN university u ON f.university_id = u.id
                    JOIN faculty_keyword fk ON f.id = fk.faculty_id
                    JOIN keyword k ON fk.keyword_id = k.id
                    WHERE f.name LIKE %s
                    AND (
                        SELECT COUNT(*) 
                        FROM faculty_keyword fk2 
                        WHERE fk2.faculty_id = fk.faculty_id AND fk2.score > fk.score
                    ) < 3
                    GROUP BY f.id, u.name
                    LIMIT 3;
                    """,
                    (f"%{name_query}%",),
                )
                result = cursor.fetchall()
                searched_faculty.clear()
                searched_faculty.extend(
                    [
                        {
                            "faculty_name": row[0],
                            "university_name": row[1],
                            "keyword": row[2],
                        }
                        for row in result
                    ]
                )
                return jsonify(searched_faculty), 200
        finally:
            connection.close()
    except Exception as e:
        print(f"Error in search_faculty: {e}")
        return jsonify({"error": "Internal server error"}), 500

def get_favorites():
    try:
        connection = pymysql.connect(**MYSQL_CONFIG)
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT faculty_name, university_name, related_keyword
                    FROM favorite_faculty;
                    """
                )
                result = cursor.fetchall()
                data = [
                    {
                        "faculty_name": row[0],
                        "university_name": row[1],
                        "related_keyword": row[2],
                    }
                    for row in result
                ]
                return jsonify(data)
                
        finally:
            connection.close()
    except Exception as e:
        print(f"Error in get_favorites: {e}")
        return jsonify({"error": "Internal server error"}), 500

def clear_favorites():
    try:
        connection = pymysql.connect(**MYSQL_CONFIG)
        try:
            with connection.cursor() as cursor:
                cursor.execute("TRUNCATE TABLE favorite_faculty;")
                connection.commit()
                return jsonify({"message": "Favorites cleared successfully"}), 200
        finally:
            connection.close()
    except Exception as e:
        print(f"Error in clear_favorites: {e}")
        return jsonify({"error": "Internal server error"}), 500

def add_to_favorites():
    try:
        faculty = request.json
        if (
            not faculty
            or "faculty_name" not in faculty
            or "university_name" not in faculty
        ):
            return jsonify({"error": "Invalid faculty data"}), 400

        # Connect to MySQL
        connection = pymysql.connect(**MYSQL_CONFIG)
        try:
            with connection.cursor() as cursor:
                # Add to favorites
                cursor.execute(
                    """
                    INSERT INTO favorite_faculty (faculty_name, university_name, related_keyword)
                    VALUES (%s, %s, %s)
                    """,
                    (
                        faculty["faculty_name"],
                        faculty["university_name"],
                        faculty["keyword"],
                    ),
                )
                connection.commit()

                return jsonify({"message": "Faculty added to favorites"}), 201
        finally:
            connection.close()
    except Exception as e:
        print(f"Error in add_to_favorites: {e}")
        return jsonify({"error": "Internal server error"}), 500

