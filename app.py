import os
from dotenv import load_dotenv
from neo4j import GraphDatabase
from sentence_transformers import SentenceTransformer

# Load environment variables
load_dotenv()

URI = os.getenv("NEO4J_URI")
USERNAME = os.getenv("NEO4J_USERNAME")
PASSWORD = os.getenv("NEO4J_PASSWORD")

print(" Connecting to Neo4j AuraDB...")

try:
    driver = GraphDatabase.driver(URI, auth=(USERNAME, PASSWORD))
    driver.verify_connectivity()
    print(" Successfully connected to Neo4j AuraDB!")
except Exception as e:
    print(f" Connection error: {e}")
    exit()

# 2. Load the Embedding Model
print(" Loading AI Embedding Model... (isme thode seconds lagenge first time)")
model = SentenceTransformer('all-MiniLM-L6-v2')
print("AI Model Loaded Successfully!")
