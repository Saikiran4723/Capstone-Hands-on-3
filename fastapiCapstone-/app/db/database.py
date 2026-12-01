from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

DATABASE_URL = "sqlite:///./netpulse.db"

engine = create_engine(
	DATABASE_URL,
	connect_args={"check_same_thread": False},
	echo=False,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_session() -> Session:
	"""
	Dependency for FastAPI request handlers.
	Yields a database session that is automatically committed on success,
	rolled back on exception, and always closed in the finally block.
	
	Use with Depends(get_session, scope="function") in route handlers
	to ensure transaction completion before HTTP response is sent.
	"""
	session = SessionLocal()
	try:
		yield session
		session.commit()
	except Exception:
		session.rollback()
		raise
	finally:
		session.close()
