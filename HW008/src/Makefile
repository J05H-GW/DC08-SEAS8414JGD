# Docker Compose commands
build:
	docker compose build

start:
	docker compose up -d

stop:
	docker compose down

logs:
	docker compose logs -f

clean:
	docker system prune -a

restart: stop start

reset:
	docker compose down -v
	docker compose build
	docker compose up -d
