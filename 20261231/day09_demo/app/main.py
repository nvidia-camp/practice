"""FastAPI 진입점. day09_demo에서 python -m app.main 실행."""
from threading import Lock
from fastapi import FastAPI

from app.api.agent import router
from app.core.runtime import Runtime
from app.core.settings import Settings


def create_app(runtime_factory=Runtime) -> FastAPI:
    # 첫 요청에만 그래프를 만든다. 테스트에서는 runtime_factory로 모의 객체를 주입한다.
    runtime = None
    lock = Lock()

    def get_runtime():
        nonlocal runtime
        with lock:
            if runtime is None:
                runtime = runtime_factory()
            return runtime

    app = FastAPI(title="Day09 Graph")
    app.state.get_runtime = get_runtime

    @app.get("/health")
    def health():
        return get_runtime().health()

    app.include_router(router)
    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn
    settings = Settings.load()
    uvicorn.run(app, host="127.0.0.1", port=settings.port)
