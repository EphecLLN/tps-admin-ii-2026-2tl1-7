import chromadb
from sentence_transformers import SentenceTransformer
import csv

print("Chargement du modèle d'embeddings (all-MiniLM-L6-v2)...")
model = SentenceTransformer('all-MiniLM-L6-v2')

# Client Chroma persistant
client = chromadb.PersistentClient(path="./chroma_db")
# Supprimer l'ancienne collection si elle existe
try:
    client.delete_collection("clients")
except:
    pass
collection = client.create_collection(name="clients")

# Lire le CSV et ajouter les documents
with open("clients.csv", "r") as f:
    reader = csv.reader(f)
    for i, row in enumerate(reader):
        id_client, nom, statut, ville = row
        texte = f"Client {nom}, statut {statut}, ville {ville}"
        collection.add(
            documents=[texte],
            metadatas=[{"id": id_client, "nom": nom, "statut": statut, "ville": ville}],
            ids=[str(i)]
        )
        print(f"Ajouté : {texte}")

print(f"Base vectorielle créée avec {collection.count()} documents.")
