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

def setup_indexes():
    with driver.session() as session:
        print("⏳ Creating Indexes...")
        
        session.run("""
        CREATE VECTOR INDEX document_vector IF NOT EXISTS
        FOR (n:StudyMaterial) ON (n.embedding)
        OPTIONS {indexConfig: {
          `vector.dimensions`: 384,
          `vector.similarity_function`: 'cosine'
        }}
        """)
        
        session.run("""
        CREATE FULLTEXT INDEX document_keyword IF NOT EXISTS
        FOR (n:StudyMaterial) ON EACH [n.title, n.content]
        """)
        print(" Indexes Created Successfully!")

def ingest_data():
    # EdTech study materials
    materials = [
        {"id": 1, "title": "Real-time Communication", "content": "WebRTC allows peer-to-peer video and audio streaming directly in the browser without plugins."},
        {"id": 2, "title": "Event-Driven Servers", "content": "Socket.io enables real-time, bidirectional, and event-based communication between the browser and the server."},
        {"id": 3, "title": "Advanced Data Structures", "content": "Trees and Graphs are essential for competitive programming. A Huffman tree is used for data compression, while a Binary Search Tree keeps data sorted."},
        {"id": 4, "title": "Deep Learning Models", "content": "CNN architectures like VGG16 and LeNet are primarily used for image processing and feature extraction tasks."}
    ]

    print("⏳ Generating Embeddings and Uploading to Neo4j...")
    
    with driver.session() as session:
        for item in materials:
            
            embedding = model.encode(item["content"]).tolist()
            
            
            query = """
            MERGE (s:StudyMaterial {id: $id})
            SET s.title = $title, 
                s.content = $content, 
                s.embedding = $embedding
            """
            session.run(query, id=item["id"], title=item["title"], content=item["content"], embedding=embedding)
            print(f"Added: {item['title']}")
            
    print(" All study materials ingested successfully!")

if __name__ == "__main__":
    setup_indexes()
    ingest_data()
    driver.close()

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