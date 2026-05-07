# HUONG DAN SU DUNG CHI TIET - ToolTubeKey

Tai lieu nay la **tai lieu chi tiet duy nhat** cho viec su dung he thong, tong hop tu toan bo cac file `.md` chuyen de truoc day.

---

## 1) Muc tieu he thong

ToolTubeKey giup tim niche YouTube co:

- nhu cau on dinh, lap lai
- kha nang vao thi truong thuc te (entry-ease)
- muc do canh tranh duoc dinh luong
- kha nang mo rong noi dung va monetization

He thong uu tien **co hoi ben vung** hon la spike ngan han.

---

## 2) Kien truc tong quan (runtime)

Kien truc da tach frontend/backend:

- `Streamlit` = giao dien nguoi dung
- `FastAPI` = business API layer
- `Celery` = background jobs + retry queue
- `Redis` = cache + broker/result backend
- `PostgreSQL/SQLite` = persistence

Luong runtime:

1. User thao tac tren Streamlit.
2. Streamlit goi HTTP den FastAPI (`/v1/*`, `/health/*`).
3. FastAPI xu ly use cases, doc/ghi DB, cache Redis.
4. Tac vu async dua vao Celery queue, worker xu ly nen.

---

## 3) Luong pipeline nghiep vu

Pipeline discovery:

1. Mine seed keywords
2. Semantic expansion bang embeddings
3. Fetch video metadata YouTube
4. Score keyword + score niche
5. Cluster thanh niche
6. Semantic enrichment:
   - audience intent
   - lifecycle/trend persistence
   - competition intelligence
   - monetization signals
   - explainability
7. Persist vao DB
8. Recommendation engine xep hang co hoi

---

## 4) Thanh phan chinh va nhiem vu

### Domain

- Quy tac tinh diem va logic nghiep vu thuần.
- Khong phu thuoc framework/API client.

### Application

- Use cases, DTO validation, ports/contracts.
- Dieu phoi discovery/query/recommendation.

### Infrastructure

- Adapters YouTube/OpenAI
- SQLAlchemy repositories + Alembic migrations
- Redis cache abstraction
- Logging/metrics/tracing/health
- Celery jobs

### Presentation

- `src/presentation/api`: FastAPI endpoints
- `src/presentation/streamlit`: UI chi goi API

---

## 5) API endpoints quan trong

### Health & observability

- `GET /health/live`
- `GET /health/ready`
- `GET /metrics`
- `GET /v1/quota`

### Discovery

- `POST /v1/discovery/run`
- `POST /v1/discovery/run-async`
- `GET /v1/jobs/{job_id}`

### Query

- `GET /v1/topics`
- `GET /v1/niches`
- `GET /v1/niches/{niche_id}/keywords`
- `GET /v1/keywords/{keyword_id}/videos`
- `GET /v1/niches/{niche_id}/explanation`
- `POST /v1/niches/{niche_id}/status`
- `POST /v1/videos/{video_row_id}/selected`

### Recommendation

- `GET /v1/recommendations`

---

## 6) Database va migration

Schema chinh:

- `keywords`
- `videos`
- `niches`
- `keyword_niche_map`
- `discovery_runs`
- `trend_snapshots`
- semantic insight tables:
  - `intent_signals`
  - `competition_snapshots`
  - `monetization_snapshots`
  - `niche_explanations`

Migration:

- `alembic upgrade head`
- Tao migration moi: `alembic revision --autogenerate -m "message"`

---

## 7) Caching strategy

- `CachePort` abstraction
- Local/dev: `InMemoryTTLCache`
- Production: `RedisCache`
- Query-level caching: `QueryCache`
- Embedding caching: `EmbeddingCacheGateway`

---

## 8) Quota, retry, reliability

- YouTube retry exponential backoff + jitter
- Celery task autoretry
- Quota guardrail:
  - `AUTOKEY_YOUTUBE_DAILY_QUOTA`
  - `AUTOKEY_YOUTUBE_QUOTA_WARN_RATIO`
- Streamlit fail-fast:
  - neu API down/degraded -> dung trang (`st.stop()`), khong fallback local

---

## 9) Giao dien Streamlit (cach dung)

### Discovery Run

1. Nhap topic
2. Chon country
3. Chon months window, min/max keywords, videos per strategy
4. Bam run

### Smart Filters

- topic
- lifecycle
- intents
- min ease-to-enter
- min score
- search niche

### Deep dive

- chon niche
- xem keyword network
- click keyword de loc videos
- xem explainability:
  - why_high
  - competition_reason
  - opportunities

### API Runtime badge (sidebar)

- Liveness: OK/DOWN
- Readiness: READY/DEGRADED
- Last check
- Refresh API health

---

## 10) Cai dat local

```powershell
cd G:\DEV\ToolTubeKey
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.dev.example .env
```

Chinh bien quan trong:

- `YOUTUBE_API_KEY`
- `OPENAI_API_KEY` (khuyen nghi)
- `AUTOKEY_API_BASE_URL=http://localhost:8080`

Chay FastAPI:

```powershell
.\.venv\Scripts\python -m uvicorn src.presentation.api.main:app --host 0.0.0.0 --port 8080
```

Chay Streamlit:

```powershell
.\.venv\Scripts\python -m streamlit run src/presentation/streamlit/main.py
```

---

## 11) Chay bang Docker Compose

```powershell
docker compose up --build
```

Services:

- API: `http://localhost:8080`
- API docs: `http://localhost:8080/docs`
- Streamlit: `http://localhost:8501`
- Metrics: `http://localhost:8080/metrics`

---

## 12) Testing strategy

- Unit tests: domain rules, caching, quota manager
- Integration tests: repositories + DB adapters
- Smoke tests: health/metrics/api flow

Chay nhanh:

```powershell
.\.venv\Scripts\python -m pytest tests -q
```

---

## 13) Loi thuong gap

- API down:
  - kiem tra API process/port `8080`
  - kiem tra `AUTOKEY_API_BASE_URL`
- Quota exceeded:
  - giam max keywords/videos per strategy
  - doi quota key/du an YouTube
- DB connection fail:
  - kiem tra `AUTOKEY_DATABASE_URL`
  - kiem tra service postgres khi dung docker

---

## 14) Khuyen nghi production

- Dung PostgreSQL + Redis
- Scale rieng API va worker
- Bat metrics + tracing
- Them paging cho list APIs lon
- Theo doi slow queries va tune pool settings
