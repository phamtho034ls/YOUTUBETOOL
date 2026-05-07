# ToolTubeKey

Nen tang phan tich co hoi niche YouTube theo huong semantic + recommendation, voi kien truc tach frontend/backend de van hanh production.

## 1) Cau truc he thong

```text
ToolTubeKey/
  src/
    domain/                 # business rules
    application/            # use cases, DTOs, ports
    infrastructure/         # db/cache/jobs/clients/observability/di
    presentation/
      api/                  # FastAPI backend
      streamlit/            # Streamlit frontend (HTTP client to API)
  tests/                    # unit/integration/smoke
  alembic/                  # migrations
  docker-compose.yml
```

## 2) Van hanh he thong

He thong chay theo mo hinh:

- Streamlit frontend -> goi FastAPI qua `AUTOKEY_API_BASE_URL`
- FastAPI -> SQLAlchemy repositories + Redis cache
- FastAPI -> Celery queue (async jobs)
- Worker Celery -> xu ly tac vu nen

Health va observability:

- `GET /health/live`
- `GET /health/ready`
- `GET /metrics`

## 3) Pipeline nghiep vu

Pipeline discovery/recommendation:

1. Keyword mining
2. Semantic expansion (embeddings)
3. YouTube metadata retrieval
4. Keyword scoring + niche clustering
5. Niche scoring + semantic enrichment
6. Persist DB + semantic snapshots
7. Recommendation ranking + explainability
8. Trinh bay tren Streamlit dashboard

## 4) Quick start

### 4.1 Chay local (khuyen nghi cho dev)

> Tren Windows PowerShell, ban co the gap loi execution policy khi chay `Activate.ps1`.  
> Cach on dinh nhat la **khong can activate**, goi truc tiep `python.exe` trong `.venv`.

```powershell
cd G:\DEV\ToolTubeKey
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.dev.example .env
```

Cap nhat `.env` toi thieu:

- `YOUTUBE_API_KEY=...` (bat buoc)
- `OPENAI_API_KEY=...` (khuyen nghi)
- `AUTOKEY_API_BASE_URL=http://localhost:8080`

Chay backend API (terminal 1):

```powershell
.\.venv\Scripts\python.exe -m uvicorn src.presentation.api.main:app --host 0.0.0.0 --port 8080
```

Chay frontend Streamlit (terminal 2):

```powershell
.\.venv\Scripts\python.exe -m streamlit run src/presentation/streamlit/main.py
```

### 4.2 Chay bang Docker Compose (production-like)

```powershell
cd G:\DEV\ToolTubeKey
docker compose up --build
```

Neu muon chay nen:

```powershell
docker compose up -d --build
```

Dung he thong:

```powershell
docker compose down
```

## 5) Truy cap sau khi chay

- Streamlit UI: <http://localhost:8501>
- FastAPI root: <http://localhost:8080>
- Swagger docs: <http://localhost:8080/docs>
- Health live: <http://localhost:8080/health/live>
- Health ready: <http://localhost:8080/health/ready>
- Metrics: <http://localhost:8080/metrics>

## 6) Pipeline van hanh (end-to-end)

1. User thao tac tren Streamlit.
2. Streamlit goi FastAPI qua `AUTOKEY_API_BASE_URL`.
3. FastAPI xu ly discovery/query/recommendation.
4. FastAPI doc/ghi DB qua SQLAlchemy repositories.
5. Cache va queue su dung Redis; tac vu nen xu ly boi Celery worker.
6. Ket qua va explainability duoc tra ve Streamlit de hien thi.

## 7) Kiem tra nhanh he thong

Kiem tra trang thai container:

```powershell
docker compose ps
```

Theo doi log service:

```powershell
docker compose logs -f api
docker compose logs -f streamlit
docker compose logs -f worker
```

Kiem tra health endpoint:

```powershell
curl http://localhost:8080/health/live
curl http://localhost:8080/health/ready
```

## 8) Loi thuong gap va cach xu ly

- `RuntimeError: Missing YOUTUBE_API_KEY`
  - them `YOUTUBE_API_KEY` vao `.env`
  - neu dung Docker, khoi dong lai compose sau khi sua env
- PowerShell chay `Activate.ps1` bi chan
  - bo qua buoc activate va goi truc tiep `.\.venv\Scripts\python.exe ...`
- Streamlit bao API down
  - kiem tra API dang chay port `8080`
  - kiem tra `AUTOKEY_API_BASE_URL` trong `.env`
- Readiness bi degraded
  - kiem tra DB/Redis service va logs cua `api`

## 9) Tai lieu chi tiet

Doc chi tiet su dung, API, deployment, va troubleshooting tai:

- `HUONG_DAN_SU_DUNG_CHI_TIET.md`

