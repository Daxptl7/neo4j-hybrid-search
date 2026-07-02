import os
from dotenv import load_dotenv
from neo4j import GraphDatabase
from sentence_transformers import SentenceTransformer

load_dotenv()

URI = os.getenv("NEO4J_URI")
USERNAME = os.getenv("NEO4J_USERNAME")
PASSWORD = os.getenv("NEO4J_PASSWORD")


driver = GraphDatabase.driver(URI, auth=(USERNAME, PASSWORD))
model = SentenceTransformer('all-MiniLM-L6-v2')

def hybrid_search(user_query, k=60, limit=3):
    print(f"\n Searching for: '{user_query}'...")
    
    
    query_vector = model.encode(user_query).tolist()
    
    
    keyword_query = " OR ".join(user_query.split())

    
    cypher_query = """
    
    CALL db.index.vector.queryNodes('document_vector', $limit, $query_vector) 
    YIELD node, score AS vectorScore
    WITH node, vectorScore
    ORDER BY vectorScore DESC
    WITH collect(node) AS vectorNodes
    
    
    CALL db.index.fulltext.queryNodes('document_keyword', $keyword_query) 
    YIELD node, score AS keywordScore
    WITH vectorNodes, collect(node) AS keywordNodes
    
    
    UNWIND apoc.coll.union(vectorNodes, keywordNodes) AS doc
    
    
    WITH doc, 
         apoc.coll.indexOf(vectorNodes, doc) AS vRank,
         apoc.coll.indexOf(keywordNodes, doc) AS kRank,
         $k AS k_val
         
    WITH doc,
         CASE WHEN vRank = -1 THEN 0.0 ELSE 1.0 / (k_val + vRank + 1) END AS vectorRRF,
         CASE WHEN kRank = -1 THEN 0.0 ELSE 1.0 / (k_val + kRank + 1) END AS keywordRRF
         
    WITH doc, (vectorRRF + keywordRRF) AS totalRRFScore
    RETURN doc.title AS title, doc.content AS content, totalRRFScore
    ORDER BY totalRRFScore DESC
    LIMIT $limit
    """
    
    # Execute the query
    with driver.session() as session:
        results = session.run(cypher_query, 
                              query_vector=query_vector, 
                              keyword_query=keyword_query, 
                              limit=limit, 
                              k=k)
        
        print("\n Top Results:\n" + "-"*50)
        for i, record in enumerate(results):
            print(f"[{i+1}] Title: {record['title']}")
            print(f"    Content: {record['content']}")
            print(f"    RRF Score: {record['totalRRFScore']:.4f}\n")

if __name__ == "__main__":
    # Test Case 1: Semantic Search (Vectors will catch the meaning even without exact words)
    hybrid_search("how to compress data or keep arrays sorted")
    
    # Test Case 2: Exact Keyword Search (Full-text index will shine here)
    hybrid_search("WebRTC video streaming")
    
    driver.close()
