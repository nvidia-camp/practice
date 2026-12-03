"""Day33 PostgreSQL Connection의 read/write 트랜잭션 재사용."""
from contextlib import contextmanager
from sqlalchemy import create_engine,text
from sqlalchemy.exc import SQLAlchemyError
from app.services.errors import ServiceError
class Database:
    def __init__(self,settings):
        self.engine=create_engine(settings.database_url,pool_pre_ping=True,
            connect_args={'connect_timeout':5,'options':f'-c default_transaction_read_only=on -c statement_timeout={settings.db_timeout_ms}'},hide_parameters=True)
    @contextmanager
    def read(self):
        try:
            with self.engine.connect() as conn,conn.begin():
                conn.execute(text('SET TRANSACTION READ ONLY'))
                yield conn
        except SQLAlchemyError:
            raise ServiceError('DB_UNAVAILABLE') from None
    @contextmanager
    def write(self):
        try:
            with self.engine.connect() as conn,conn.begin():
                conn.execute(text('SET TRANSACTION READ WRITE'))
                yield conn  # 정상 종료 commit, 예외 rollback
        except SQLAlchemyError as exc:
            state=getattr(getattr(exc,'orig',None),'sqlstate',None)
            info={'db_error_type':type(exc).__name__}
            if isinstance(state,str) and len(state)==5 and state.isalnum():info['sqlstate']=state
            raise ServiceError('DB_UNAVAILABLE','report_write_failed',diagnostic=info) from None
    def close(self):
        self.engine.dispose()
