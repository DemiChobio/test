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
up: build
	docker compose up -d

.PHONY: down
down:
	docker compose stop tes
	docker compose rm -f tes

.PHONY: shell
shell:
	docker compose exec tes bash

.PHONY: root-shell
root-shell:
	docker compose exec -u 0 tes bash

push: build
	docker compose push tes

.PHONY: test
test: dev-down
	docker compose exec pytest tests
