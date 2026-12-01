from contextlib import asynccontextmanager
import threading
from analytic.api.analytic_routes import router as analytic_router
from analytic.api.user_routes import router as user_router
from analytic.core.analytic_service import process_click_link
from analytic.core.user_service import user_handler
from analytic.redis_client.redis_service import consume_stream
from fastapi import FastAPI


@asynccontextmanager
async def lifespan(app: FastAPI):
  stop_event = threading.Event()

  workers = [
      threading.Thread(
          target=consume_stream,
          args=(
              "user",
              "user_group",
              "worker_user_1",
              user_handler,
              stop_event,
          ),
          daemon=True,
      ),
      threading.Thread(
          target=consume_stream,
          args=(
              "analytics",
              "analytics_group",
              "worker_analytic_1",
              process_click_link,
              stop_event,
          ),
          daemon=True,
      ),
  ]

  for worker in workers:
    worker.start()

  yield

  stop_event.set()
  for worker in workers:
    worker.join(timeout=6)


app = FastAPI(lifespan=lifespan)

app.include_router(analytic_router)
app.include_router(user_router)


@app.get("/")
def main():
  return {"message": "Hello world"}