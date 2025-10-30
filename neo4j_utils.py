from neo4j import GraphDatabase

NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "test_root"
NEO4J_DB = "academicworld"

# Executes a query
def run_neo4j_query(query, params=None):
    """
    Executes a query against the Neo4j database and returns the results.

    Args:
        query (str): The  query to execute.
        params (dict, optional): Dictionary of query parameters.

    Returns:
        list[dict]: List of result records as dictionaries.
    """
    driver = None
    try:
        driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
        with driver.session(database=NEO4J_DB) as session:
            result = session.run(query, params or {})
            return [record.data() for record in result]
    except Exception as e:
        print(f"[Neo4j Error] {e}")
        return []
    finally:
        if driver:
            driver.close()

# Creates indexes for properties that are frequently queries
def create_indexes():
    query_1 = """
    CREATE INDEX IF NOT EXISTS FOR (k:KEYWORD) ON (k.name)
    """
    query_2 = """
    CREATE INDEX IF NOT EXISTS FOR (f:FACULTY) ON (f.name)
    """
    run_neo4j_query(query_1)
    run_neo4j_query(query_2)

# Returns all keyword names
def get_all_keywords():
    query = """
    MATCH (k:KEYWORD)
    RETURN k.name AS name
    ORDER BY k.name
    """
    return run_neo4j_query(query)

# Returns all the names of professors and papers for the selected keyword
def get_professors_and_papers_by_keyword(keyword):
    query = """
    MATCH (f:FACULTY)-[:PUBLISH]->(p:PUBLICATION)-[:LABEL_BY]->(k:KEYWORD)
    WHERE toLower(k.name) = toLower($keyword)
    RETURN DISTINCT f.name AS professor, p.title AS paper
    ORDER BY f.name, p.title
    LIMIT 100
    """
    return run_neo4j_query(query, {"keyword": keyword})

create_indexes()