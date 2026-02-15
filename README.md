## Movie Recommendation Agentic System

This project provides an agentic movie recommendation system using LLMs, RAG, and FastAPI. You can run it either directly with Python or using Docker.

---

### 1. Run Locally (Python)

**Step 1: Install dependencies**

```bash
pip install -r requirements.txt
```

**Step 2: Configure environment**

- Copy `.env` (example provided) and set your API keys and model settings.

**Step 3: Build the vector index**

```bash
python app/rag/build_index.py
```

**Step 4: Start the API server**

```bash
python main.py
```

The API will be available at `http://localhost:8000`.

---

### 2. Run with Docker

**Step 1: Prepare your `.env` file**

- Place your `.env` file in the project root (see `.env` for example).

**Step 2: Build the Docker image**

```bash
docker build -t movie-agentic-system .
```

**Step 3: Run the container**

```bash
docker run --env-file .env -p 8000:8000 movie-agentic-system
```

This will automatically build the vector index and start the API server.

---

### Additional Notes

- **Data**: Movie data is in `data/raw/imdb_top_1000.csv`. You can add more data as needed.
- **Vector Store**: Index is persisted in `data/chroma_db/`.
- **Environment Variables**: Set LLM and embedding provider/model in `.env`.
- **Web UI**: Access via `http://localhost:8000/` after server starts.
- **API**: FastAPI endpoints for chat and recommendations.
- **Logs**: Outputs are saved in `logs/`.
- **Customization**: You can modify agents, prompts, and RAG pipeline in the `app/` directory.

---
### Things to implement next / To improve on 

- Stream the response from LLM as it generates the token so users wont feel stuck
- Work on UI to make it feel asthetic
- Add Web Search abilities to recommendation agent to get latest movies information.

---
For troubleshooting, see logs or check Docker output. For advanced usage, refer to the codebase and design doc.
