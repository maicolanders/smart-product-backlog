.PHONY: setup-env up down restart logs

# Genera el .env con secretos válidos si falta alguno (idempotente).
setup-env:
	@sh scripts/setup-env.sh

# Punto de entrada recomendado para levantar el stack completo.
up: setup-env
	docker compose up -d --build

down:
	docker compose down

restart: setup-env
	docker compose up -d --force-recreate api

logs:
	docker compose logs -f api
