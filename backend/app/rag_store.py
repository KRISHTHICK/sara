# # # from typing import List
# # # import os
# # # import pickle
# # # import numpy as np
# # # from pathlib import Path
# # # from dotenv import load_dotenv
# # # import requests
# # # import pandas as pd

# # # try:
# # #     import faiss
# # # except Exception:
# # #     faiss = None

# # # # Load environment
# # # load_dotenv()


# # # MODEL_PROVIDER = os.getenv("MODEL_PROVIDER", "ollama")
# # # AZURE_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
# # # AZURE_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
# # # AZURE_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")


# # # class RAGStore:
# # #     def __init__(self, index_path: str = "./faiss_index", embedding_model: str = "local:gte-large"):
# # #         self.index_path = Path(index_path)
# # #         self.embedding_model = embedding_model
# # #         self.index = None
# # #         self.metadata = []
# # #         self.emb_dim = 1536
# # #         if not self.index_path.exists():
# # #             self._create_index()
# # #         else:
# # #             self._load()

# # #     def _create_index(self):
# # #         if faiss is None:
# # #             raise RuntimeError("faiss not available. Install faiss-cpu")
# # #         self.index_path.mkdir(parents=True, exist_ok=True)
# # #         self.index = faiss.IndexFlatL2(self.emb_dim)
# # #         self._save()

# # #     def _save(self):
# # #         faiss.write_index(self.index, str(self.index_path / "index.faiss"))
# # #         with open(self.index_path / "meta.pkl", "wb") as f:
# # #             pickle.dump(self.metadata, f)

# # #     def _load(self):
# # #         if faiss is None:
# # #             raise RuntimeError("faiss not available")
# # #         self.index = faiss.read_index(str(self.index_path / "index.faiss"))
# # #         with open(self.index_path / "meta.pkl", "rb") as f:
# # #             self.metadata = pickle.load(f)

# # #     def add(self, embeddings: List[List[float]], metadatas: List[dict]):
# # #         vecs = np.array(embeddings).astype('float32')
# # #         self.index.add(vecs)
# # #         self.metadata.extend(metadatas)
# # #         self._save()

# # #     def query(self, q_emb, top_k=5):
# # #         q = np.array([q_emb]).astype('float32')
# # #         D, I = self.index.search(q, top_k)
# # #         results = []
# # #         for idx in I[0]:
# # #             if idx < len(self.metadata):
# # #                 results.append(self.metadata[idx])
# # #         return results


# # # def get_embeddings(texts: List[str], model: str = "text-embedding-3-small") -> List[List[float]]:
# # #     """
# # #     Generate embeddings via Azure OpenAI if provider=azure, else fallback to Ollama/local.
# # #     """
# # #     if MODEL_PROVIDER.lower() == "azure":
# # #         from openai import AzureOpenAI
# # #         client = AzureOpenAI(
# # #             api_key=AZURE_API_KEY,
# # #             api_version="2024-05-01-preview",
# # #             azure_endpoint=AZURE_ENDPOINT,
# # #         )
# # #         try:
# # #             resp = client.embeddings.create(
# # #                 model=model,
# # #                 input=texts
# # #             )
# # #             return [d.embedding for d in resp.data]
# # #         except Exception as e:
# # #             print("Azure Embedding error:", str(e))

# # #     # Fallback to Ollama
# # #     try:
# # #         r = requests.post("http://localhost:11434/embed", json={"model": model, "input": texts}, timeout=10)
# # #         r.raise_for_status()
# # #         return r.json()
# # #     except Exception:
# # #         # Fake embeddings if all fails
# # #         out = []
# # #         for t in texts:
# # #             vec = [float((ord(c) % 255)) for c in t[:256]]
# # #             v = vec + [0.0] * (1536 - len(vec))
# # #             out.append(v)
# # #         return out


# # # def ingest_files(store: RAGStore, paths: List[str]):
# # #     docs = []
# # #     metas = []
# # #     texts = []
# # #     for p in paths:
# # #         ext = os.path.splitext(p)[1].lower()
# # #         if ext in ['.csv', '.txt']:
# # #             df = pd.read_csv(p)
# # #             text = df.to_csv(index=False)
# # #             texts.append(text)
# # #             metas.append({"source": p, "type": "csv", "text": text[:10000]})
# # #         else:
# # #             with open(p, 'r', encoding='utf-8', errors='ignore') as f:
# # #                 txt = f.read()
# # #                 texts.append(txt)
# # #                 metas.append({"source": p, "type": ext, "text": txt[:10000]})
# # #     emb = get_embeddings(texts, model=store.embedding_model)
# # #     store.add(emb, metas)


# # # # def query_rag(store: RAGStore, question: str, top_k: int = 5) -> dict:
# # # #     qemb = get_embeddings([question], model=store.embedding_model)[0]
# # # #     hits = store.query(qemb, top_k=top_k)
# # # #     context = "\n---\n".join([f"source: {m['source']}\n{m.get('text','(csv)')[:2000]}" for m in hits])
# # # #     prompt = f"You are an energy-grid fault diagnosis assistant. Using the following context: {context}\nAnswer the question: {question}\nGive: probable cause, steps to verify, corrective actions, confidence score 0-100."

# # # #     if MODEL_PROVIDER.lower() == "azure":
# # # #         from openai import AzureOpenAI
# # # #         client = AzureOpenAI(
# # # #             api_key=AZURE_API_KEY,
# # # #             api_version="2024-05-01-preview",
# # # #             azure_endpoint=AZURE_ENDPOINT,
# # # #         )
# # # #         try:
# # # #             resp = client.chat.completions.create(
# # # #                 model=AZURE_DEPLOYMENT,
# # # #                 messages=[
# # # #                     {"role": "system", "content": "You are an Energy Grid Fault Diagnosis Assistant."},
# # # #                     {"role": "user", "content": prompt}
# # # #                 ],
# # # #                 temperature=0.2,
# # # #                 max_tokens=500
# # # #             )
# # # #             return {"answer": resp.choices[0].message.content}
# # # #         except Exception as e:
# # # #             return {"answer": "Azure API error", "error": str(e)}

# # # #     # fallback to Ollama
# # # #     try:
# # # #         resp = requests.post("http://localhost:11434/complete", json={
# # # #             "model": "gemma-3-4b-it",
# # # #             "prompt": prompt,
# # # #             "max_tokens": 800
# # # #         }, timeout=20)
# # # #         resp.raise_for_status()
# # # #         return resp.json()
# # # #     except Exception as e:
# # # #         return {
# # # #             "answer": "Fallback: could not reach local model. Provide basic checks: check breaker, check sensor values, review SCADA logs.",
# # # #             "error": str(e)
# # # #         }
# # # def query_rag(store: RAGStore, question: str, top_k: int = 5) -> dict:
# # #     qemb = get_embeddings([question], model=store.embedding_model)[0]
# # #     hits = store.query(qemb, top_k=top_k)
# # #     context = "\n---\n".join([f"source: {m['source']}\n{m.get('text','(csv)')[:2000]}" for m in hits])
# # #     prompt = f"You are an energy-grid fault diagnosis assistant. Using the following context: {context}\nAnswer the question: {question}\nGive: probable cause, steps to verify, corrective actions, confidence score 0-100."

# # #     if MODEL_PROVIDER.lower() == "azure":
# # #         from openai import AzureOpenAI
# # #         client = AzureOpenAI(
# # #             api_key=AZURE_API_KEY,
# # #             api_version="2024-05-01-preview",
# # #             azure_endpoint=AZURE_ENDPOINT,
# # #         )
# # #         try:
# # #             resp = client.chat.completions.create(
# # #                 model=AZURE_DEPLOYMENT,
# # #                 messages=[
# # #                     {"role": "system", "content": "You are an Energy Grid Fault Diagnosis Assistant."},
# # #                     {"role": "user", "content": prompt}
# # #                 ],
# # #                 temperature=0.2,
# # #                 max_tokens=500
# # #             )
# # #             return {"answer": resp.choices[0].message.content}
# # #         except Exception as e:
# # #             return {"answer": "Azure API error", "error": str(e)}

# # #     return {
# # #         "answer": "Provider not supported. Set MODEL_PROVIDER=azure in your .env file."
# # #     }
# # import os
# # import json
# # import faiss
# # import numpy as np
# # from dotenv import load_dotenv
# # import openai

# # # -----------------------------
# # # Load environment variables
# # # -----------------------------
# # dotenv_path = os.path.join(os.path.dirname(__file__), "..", ".env")
# # load_dotenv(dotenv_path=dotenv_path)

# # MODEL_PROVIDER = os.getenv("MODEL_PROVIDER", "ollama")
# # EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-large")

# # # Azure-specific keys
# # AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
# # AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
# # AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")

# # print("DEBUG >>> MODEL_PROVIDER:", MODEL_PROVIDER)
# # print("DEBUG >>> EMBEDDING_MODEL:", EMBEDDING_MODEL)

# # # -----------------------------
# # # FAISS index setup
# # # -----------------------------
# # INDEX_DIR = os.path.join(os.path.dirname(__file__), "..", "faiss_index")
# # os.makedirs(INDEX_DIR, exist_ok=True)
# # INDEX_FILE = os.path.join(INDEX_DIR, "knowledge.index")

# # if os.path.exists(INDEX_FILE):
# #     index = faiss.read_index(INDEX_FILE)
# # else:
# #     index = faiss.IndexFlatL2(1536)  # embedding dim for text-embedding-3-large


# # # -----------------------------
# # # Get embedding function
# # # -----------------------------
# # def get_embedding(text: str) -> np.ndarray:
# #     if MODEL_PROVIDER.lower() == "azure":
# #         # Azure OpenAI embedding call
# #         client = openai.AzureOpenAI(
# #             api_key=AZURE_OPENAI_API_KEY,
# #             azure_endpoint=AZURE_OPENAI_ENDPOINT,
# #             api_version="2024-05-01-preview",
# #         )
# #         resp = client.embeddings.create(
# #             input=text,
# #             model=EMBEDDING_MODEL
# #         )
# #         return np.array(resp.data[0].embedding, dtype=np.float32)

# #     elif MODEL_PROVIDER.lower() == "ollama":
# #         # (keeping this for fallback if you switch later)
# #         import requests
# #         r = requests.post(
# #             "http://localhost:11434/api/embeddings",
# #             json={"model": EMBEDDING_MODEL, "prompt": text},
# #         )
# #         emb = r.json()["embedding"]
# #         return np.array(emb, dtype=np.float32)

# #     else:
# #         raise ValueError(f"Unsupported MODEL_PROVIDER: {MODEL_PROVIDER}")


# # # -----------------------------
# # # Add document to FAISS
# # # -----------------------------
# # def add_document(doc_text: str, metadata: dict = None):
# #     emb = get_embedding(doc_text)
# #     index.add(np.array([emb]))
# #     faiss.write_index(index, INDEX_FILE)

# #     # Store metadata
# #     meta_file = os.path.join(INDEX_DIR, "metadata.json")
# #     existing_meta = []
# #     if os.path.exists(meta_file):
# #         with open(meta_file, "r") as f:
# #             existing_meta = json.load(f)
# #     existing_meta.append({"text": doc_text, "metadata": metadata or {}})
# #     with open(meta_file, "w") as f:
# #         json.dump(existing_meta, f, indent=2)


# # # -----------------------------
# # # Query FAISS index
# # # -----------------------------
# # def query_documents(query: str, top_k: int = 3):
# #     emb = get_embedding(query)
# #     D, I = index.search(np.array([emb]), top_k)

# #     meta_file = os.path.join(INDEX_DIR, "metadata.json")
# #     if not os.path.exists(meta_file):
# #         return []

# #     with open(meta_file, "r") as f:
# #         all_meta = json.load(f)

# #     results = []
# #     for idx in I[0]:
# #         if idx < len(all_meta):
# #             results.append(all_meta[idx])
# #     return results


# # # -----------------------------
# # # Run diagnosis
# # # -----------------------------
# # def run_diagnosis(query: str) -> dict:
# #     try:
# #         docs = query_documents(query, top_k=3)
# #         context = "\n".join([d["text"] for d in docs])

# #         if MODEL_PROVIDER.lower() == "azure":
# #             client = openai.AzureOpenAI(
# #                 api_key=AZURE_OPENAI_API_KEY,
# #                 azure_endpoint=AZURE_OPENAI_ENDPOINT,
# #                 api_version="2024-05-01-preview",
# #             )
# #             response = client.chat.completions.create(
# #                 model=AZURE_OPENAI_DEPLOYMENT,
# #                 messages=[
# #                     {"role": "system", "content": "You are an energy grid fault diagnosis assistant."},
# #                     {"role": "user", "content": f"Query: {query}\n\nContext:\n{context}"}
# #                 ]
# #             )
# #             answer = response.choices[0].message.content
# #             return {"answer": answer}

# #         elif MODEL_PROVIDER.lower() == "ollama":
# #             import requests
# #             r = requests.post(
# #                 "http://localhost:11434/api/chat",
# #                 json={
# #                     "model": EMBEDDING_MODEL,
# #                     "messages": [
# #                         {"role": "system", "content": "You are an energy grid fault diagnosis assistant."},
# #                         {"role": "user", "content": f"Query: {query}\n\nContext:\n{context}"}
# #                     ]
# #                 },
# #                 stream=False,
# #             )
# #             if r.status_code == 200:
# #                 data = r.json()
# #                 return {"answer": data.get("message", {}).get("content", "No answer.")}
# #             else:
# #                 return {"answer": "Error from Ollama", "error": r.text}

# #         else:
# #             return {"answer": f"Provider not supported. Set MODEL_PROVIDER=azure or ollama in your .env file."}

# #     except Exception as e:
# #         return {"answer": "Fallback: error occurred.", "error": str(e)}

# from typing import List
# import os
# import pickle
# import numpy as np
# from pathlib import Path
# from dotenv import load_dotenv
# import requests
# import pandas as pd

# try:
#     import faiss
# except Exception:
#     faiss = None

# # Load environment
# load_dotenv()

# MODEL_PROVIDER = os.getenv("MODEL_PROVIDER", "azure")
# AZURE_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
# AZURE_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
# AZURE_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")
# EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-large")

# print("DEBUG >>> MODEL_PROVIDER:", MODEL_PROVIDER)
# print("DEBUG >>> EMBEDDING_MODEL:", EMBEDDING_MODEL)


# class RAGStore:
#     """Compatibility wrapper to match main.py expectations."""

#     def __init__(self, index_path: str = "./faiss_index"):
#         self.index_path = Path(index_path)
#         self.emb_dim = 1536
#         self.metadata = []
#         if not self.index_path.exists():
#             self._create_index()
#         else:
#             self._load()

#     def _create_index(self):
#         if faiss is None:
#             raise RuntimeError("faiss not available. Install faiss-cpu")
#         self.index_path.mkdir(parents=True, exist_ok=True)
#         self.index = faiss.IndexFlatL2(self.emb_dim)
#         self._save()

#     def _save(self):
#         faiss.write_index(self.index, str(self.index_path / "index.faiss"))
#         with open(self.index_path / "meta.pkl", "wb") as f:
#             pickle.dump(self.metadata, f)

#     def _load(self):
#         if faiss is None:
#             raise RuntimeError("faiss not available")
#         self.index = faiss.read_index(str(self.index_path / "index.faiss"))
#         with open(self.index_path / "meta.pkl", "rb") as f:
#             self.metadata = pickle.load(f)

#     def add(self, embeddings: List[List[float]], metadatas: List[dict]):
#         vecs = np.array(embeddings).astype('float32')
#         self.index.add(vecs)
#         self.metadata.extend(metadatas)
#         self._save()

#     def query(self, q_emb, top_k=5):
#         q = np.array([q_emb]).astype('float32')
#         D, I = self.index.search(q, top_k)
#         results = []
#         for idx in I[0]:
#             if idx < len(self.metadata):
#                 results.append(self.metadata[idx])
#         return results


# # --- Embedding generation ---
# def get_embeddings(texts: List[str], model: str = EMBEDDING_MODEL) -> List[List[float]]:
#     if MODEL_PROVIDER.lower() == "azure":
#         from openai import AzureOpenAI
#         client = AzureOpenAI(
#             api_key=AZURE_API_KEY,
#             api_version="2024-05-01-preview",
#             azure_endpoint=AZURE_ENDPOINT,
#         )
#         try:
#             resp = client.embeddings.create(model=model, input=texts)
#             return [d.embedding for d in resp.data]
#         except Exception as e:
#             print("Azure Embedding error:", str(e))

#     # fallback: Ollama
#     try:
#         r = requests.post("http://localhost:11434/embed",
#                           json={"model": model, "input": texts}, timeout=10)
#         r.raise_for_status()
#         return r.json()
#     except Exception:
#         # Fake embeddings fallback
#         out = []
#         for t in texts:
#             vec = [float((ord(c) % 255)) for c in t[:256]]
#             v = vec + [0.0] * (1536 - len(vec))
#             out.append(v)
#         return out


# # --- File ingestion ---
# def ingest_files(store: RAGStore, paths: List[str]):
#     docs, metas, texts = [], [], []
#     for p in paths:
#         ext = os.path.splitext(p)[1].lower()
#         if ext in ['.csv', '.txt']:
#             df = pd.read_csv(p)
#             text = df.to_csv(index=False)
#             texts.append(text)
#             metas.append({"source": p, "type": "csv", "text": text[:10000]})
#         else:
#             with open(p, 'r', encoding='utf-8', errors='ignore') as f:
#                 txt = f.read()
#                 texts.append(txt)
#                 metas.append({"source": p, "type": ext, "text": txt[:10000]})
#     emb = get_embeddings(texts, model=store.emb_dim)
#     store.add(emb, metas)


# # --- Query RAG ---
# def query_rag(store: RAGStore, question: str, top_k: int = 5) -> dict:
#     qemb = get_embeddings([question])[0]
#     hits = store.query(qemb, top_k=top_k)
#     context = "\n---\n".join(
#         [f"source: {m['source']}\n{m.get('text','(csv)')[:2000]}" for m in hits]
#     )
#     prompt = (
#         f"You are an energy-grid fault diagnosis assistant. "
#         f"Using the following context: {context}\n"
#         f"Answer the question: {question}\n"
#         f"Give: probable cause, steps to verify, corrective actions, confidence score 0-100."
#     )

#     if MODEL_PROVIDER.lower() == "azure":
#         from openai import AzureOpenAI
#         client = AzureOpenAI(
#             api_key=AZURE_API_KEY,
#             api_version="2024-05-01-preview",
#             azure_endpoint=AZURE_ENDPOINT,
#         )
#         try:
#             resp = client.chat.completions.create(
#                 model=AZURE_DEPLOYMENT,
#                 messages=[
#                     {"role": "system", "content": "You are an Energy Grid Fault Diagnosis Assistant."},
#                     {"role": "user", "content": prompt}
#                 ],
#                 temperature=0.2,
#                 max_tokens=500
#             )
#             return {"answer": resp.choices[0].message.content}
#         except Exception as e:
#             return {"answer": "Azure API error", "error": str(e)}

#     return {"answer": "Provider not supported. Set MODEL_PROVIDER=azure in your .env file."}

from typing import List
import os
import pickle
import numpy as np
from pathlib import Path
from dotenv import load_dotenv
import requests
import pandas as pd

try:
    import faiss
except Exception:
    faiss = None

# Load environment
load_dotenv()

MODEL_PROVIDER = os.getenv("MODEL_PROVIDER", "azure")
AZURE_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-large")

print("DEBUG >>> MODEL_PROVIDER:", MODEL_PROVIDER)
print("DEBUG >>> EMBEDDING_MODEL:", EMBEDDING_MODEL)


class RAGStore:
    """Vector store for embeddings + metadata."""

    def __init__(self, index_path: str = "./faiss_index", embedding_model: str = EMBEDDING_MODEL):
        self.index_path = Path(index_path)
        self.embedding_model = embedding_model
        self.emb_dim = 1536
        self.metadata = []
        if not self.index_path.exists():
            self._create_index()
        else:
            self._load()

    def _create_index(self):
        if faiss is None:
            raise RuntimeError("faiss not available. Install faiss-cpu")
        self.index_path.mkdir(parents=True, exist_ok=True)
        self.index = faiss.IndexFlatL2(self.emb_dim)
        self._save()

    def _save(self):
        faiss.write_index(self.index, str(self.index_path / "index.faiss"))
        with open(self.index_path / "meta.pkl", "wb") as f:
            pickle.dump(self.metadata, f)

    def _load(self):
        if faiss is None:
            raise RuntimeError("faiss not available")
        self.index = faiss.read_index(str(self.index_path / "index.faiss"))
        with open(self.index_path / "meta.pkl", "rb") as f:
            self.metadata = pickle.load(f)

    def add(self, embeddings: List[List[float]], metadatas: List[dict]):
        vecs = np.array(embeddings).astype('float32')
        self.index.add(vecs)
        self.metadata.extend(metadatas)
        self._save()

    def query(self, q_emb, top_k=5):
        q = np.array([q_emb]).astype('float32')
        D, I = self.index.search(q, top_k)
        results = []
        for idx in I[0]:
            if idx < len(self.metadata):
                results.append(self.metadata[idx])
        return results


# --- Embedding generation ---
def get_embeddings(texts: List[str], model: str = EMBEDDING_MODEL) -> List[List[float]]:
    if MODEL_PROVIDER.lower() == "azure":
        from openai import AzureOpenAI
        client = AzureOpenAI(
            api_key=AZURE_API_KEY,
            api_version="2024-05-01-preview",
            azure_endpoint=AZURE_ENDPOINT,
        )
        try:
            resp = client.embeddings.create(model=model, input=texts)
            return [d.embedding for d in resp.data]
        except Exception as e:
            print("Azure Embedding error:", str(e))

    # fallback: Ollama
    try:
        r = requests.post("http://localhost:11434/embed",
                          json={"model": model, "input": texts}, timeout=10)
        r.raise_for_status()
        return r.json()
    except Exception:
        # Fake embeddings fallback
        out = []
        for t in texts:
            vec = [float((ord(c) % 255)) for c in t[:256]]
            v = vec + [0.0] * (1536 - len(vec))
            out.append(v)
        return out


# --- File ingestion ---
def ingest_files(store: RAGStore, paths: List[str]):
    metas, texts = [], []
    for p in paths:
        ext = os.path.splitext(p)[1].lower()
        if ext in ['.csv', '.txt']:
            df = pd.read_csv(p)
            text = df.to_csv(index=False)
            texts.append(text)
            metas.append({"source": p, "type": "csv", "text": text[:10000]})
        else:
            with open(p, 'r', encoding='utf-8', errors='ignore') as f:
                txt = f.read()
                texts.append(txt)
                metas.append({"source": p, "type": ext, "text": txt[:10000]})
    emb = get_embeddings(texts, model=store.embedding_model)
    store.add(emb, metas)


# --- Query RAG ---
def query_rag(store: RAGStore, question: str, top_k: int = 5) -> dict:
    qemb = get_embeddings([question], model=store.embedding_model)[0]
    hits = store.query(qemb, top_k=top_k)
    context = "\n---\n".join(
        [f"source: {m['source']}\n{m.get('text','(csv)')[:2000]}" for m in hits]
    )
    prompt = (
        f"You are an energy-grid fault diagnosis assistant. "
        f"Using the following context: {context}\n"
        f"Answer the question: {question}\n"
        f"Give: probable cause, steps to verify, corrective actions, confidence score 0-100."
    )

    if MODEL_PROVIDER.lower() == "azure":
        from openai import AzureOpenAI
        client = AzureOpenAI(
            api_key=AZURE_API_KEY,
            api_version="2024-05-01-preview",
            azure_endpoint=AZURE_ENDPOINT,
        )
        try:
            resp = client.chat.completions.create(
                model=AZURE_DEPLOYMENT,
                messages=[
                    {"role": "system", "content": "You are an Energy Grid Fault Diagnosis Assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=500
            )
            return {"answer": resp.choices[0].message.content}
        except Exception as e:
            return {"answer": "Azure API error", "error": str(e)}

    return {"answer": "Provider not supported. Set MODEL_PROVIDER=azure in your .env file."}
