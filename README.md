## Begin

npm install

# Start UV Server =>

uv run uvicorn app.main:app --reload

## Start SQL Server

docker compose up -d

## End SQL Server

docker-compose down -v

## Auto-generate from models:

alembic revision --autogenerate -m "description"

## Apply all pending migrations:

alembic upgrade head

## See which revision the database is on

alembic current
