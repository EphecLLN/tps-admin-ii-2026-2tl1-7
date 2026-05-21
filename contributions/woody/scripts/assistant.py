import requests
import json
import datetime
import chromadb

# Configuration
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:1.5b"

# Connexion à la base vectorielle ChromaDB
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_collection("clients")

# Message système avec les actions possibles
messages = [
    {"role": "system", "content": """\
Tu es un assistant CRM avec capacité d'action.
Pour chaque demande, réponds UNIQUEMENT en JSON valide avec l'une de ces actions :
- {"action": "GET_TIME"}
- {"action": "SEARCH_CLIENT", "nom": "prénom nom exact"}
- {"action": "RESPOND", "message": "ta réponse finale"}

IMPORTANT : Ne mets rien d'autre que le JSON."""}
]

print("=== Agent ReAct + HITL (recherche vectorielle ChromaDB) ===")

while True:
    user_input = input("\nVous: ")
    if user_input.lower() in ['quit', 'exit']:
        break

    messages.append({"role": "user", "content": user_input})

    max_iterations = 5
    iteration = 0
    tache_terminee = False

    # Boucle ReAct : tant qu'on n'a pas dépassé max_iterations ET que la tâche n'est pas terminée
    while iteration < max_iterations and not tache_terminee:
        iteration += 1
        print(f"\n  [Réflexion {iteration}/{max_iterations}]")

        payload = {"model": MODEL, "messages": messages, "stream": False, "format": "json"}
        raw = requests.post(OLLAMA_URL, json=payload).json()["message"]["content"]
        messages.append({"role": "assistant", "content": raw})

        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            print(f"  [⚠️ ERREUR JSON] {raw}")
            break

        action = data.get("action", "RESPOND")

        if action == "GET_TIME":
            print("  [HITL] L'agent veut lire l'heure système.")
            confirmation = input("  Autoriser ? (o/n) : ")
            if confirmation.lower() != 'o':
                messages.append({"role": "user", "content": "[SYSTÈME] Action refusée. Adapte ta réponse."})
                continue
            heure = datetime.datetime.now().strftime("%H:%M:%S")
            print(f"  [OUTIL] Heure → {heure}")
            messages.append({"role": "user", "content": f"[SYSTÈME] Heure : {heure}. Continue."})

        elif action == "SEARCH_CLIENT":
            nom = data.get("nom", "")
            print(f"  [HITL] L'agent veut chercher '{nom}' dans la base clients (recherche vectorielle).")
            confirmation = input("  Autoriser ? (o/n) : ")
            if confirmation.lower() != 'o':
                messages.append({"role": "user", "content": "[SYSTÈME] Action refusée. Adapte ta réponse."})
                continue

            # Recherche vectorielle ChromaDB
            results = collection.query(query_texts=[nom], n_results=1)
            if results['documents'] and results['documents'][0]:
                resultat = results['documents'][0][0]
                meta = results['metadatas'][0][0]
                distance = results['distances'][0][0] if 'distances' in results else 'N/A'
                print(f"  [OUTIL] Résultat vectoriel : {resultat} (similarité: {distance})")
            else:
                resultat = "Client non trouvé."
                print(f"  [OUTIL] Aucun client trouvé.")

            messages.append({"role": "user", "content": f"[SYSTÈME] Résultat : {resultat}. Continue."})

        elif action == "RESPOND":
            print(f"\nAgent: {data.get('message', '')}")
            tache_terminee = True   # Fin normale

    if not tache_terminee:
        print(f"\n[⚠️ TIMEOUT] L'agent n'a pas conclu en {max_iterations} itérations.")
