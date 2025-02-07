.PHONY: gpr
gpr:
	git pull --rebase

.PHONY: git-pull-rebase
git-pull-rebase: gpr

# update the requirements file
requirements.txt:
	pip freeze > $@

.PHONY: build
build:
	docker compose build

.PHONY: up
up:
	docker compose up -d

.PHONY: selenium-up
selenium-up:
	docker compose up -d selenium

.PHONY: selenium-down
selenium-down:
	docker compose selenium down

.PHONY: test
test:
	docker compose down
	docker compose up -d
	docker compose exec tes uv run pytest --remote-url http://selenium:4444

.PHONY: test-peel
test-peel:
	docker compose -f docker-compose.yml -f docker-compose-peel.yml down
	docker compose -f docker-compose.yml -f docker-compose-peel.yml up -d
	docker compose -f docker-compose.yml -f docker-compose-peel.yml \
		exec tes uv run pytest --remote-url http://selenium:4444

PHONY: push
push:
	docker compose push tes

.PHONY: prod
prod:
	docker compose -f docker-compose-prod.yml up -d

.PHONY: down
down:
	docker compose stop
	docker compose rm -f

.PHONY: shell
shell:
	docker compose exec tes bash

.PHONY: root-shell
root-shell:
	docker compose exec -u 0 tes bash

.PHONY: logs
logs:
	docker compose logs -f

# deploy to kubernetes. Note that this requires kubectl to be configured.
.PHONY: deploy
deploy:
	kubectl apply -k kubernetes/base

.PHONY: deploy-test
deploy-test:
	kubectl apply -k kubernetes/overlays/test

.PHONY: deploy-prod
deploy-prod:
	kubectl apply -k kubernetes/overlays/prod

.PHONY: deploy-peel
deploy-peel:
	kubectl apply -k kubernetes/overlays/tes-peel
