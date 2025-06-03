# define variables
DOCKER_COMPOSE=docker compose
BASE=-f docker-compose.yml
PEEL=$(BASE) -f docker-compose-peel.yml
export COMPOSE_BAKE true

.PHONY: gpr
gpr:
	git pull --rebase

.PHONY: git-pull-rebase
git-pull-rebase: gpr

# update the requirements file
requirements.txt:
	pip freeze > $@

.PHONY: build
build .built: .bumpversion.cfg Makefile docs
	$(DOCKER_COMPOSE) build
	touch .built

.PHONY: up
up:
	$(DOCKER_COMPOSE) up -d

.PHONY: selenium-up
selenium-up:
	$(DOCKER_COMPOSE) up -d selenium

.PHONY: selenium-down
selenium-down:
	$(DOCKER_COMPOSE) selenium down

.PHONY: test
test .tested: .built
	for flavour in "$(BASE)" "$(PEEL)"; do \
		$(DOCKER_COMPOSE) $$flavour down; \
		$(DOCKER_COMPOSE) $$flavour up -d; \
		sleep 1; \
		$(DOCKER_COMPOSE) $$flavour exec tes uv run pytest --remote-url \
			http://selenium:4444; \
	done
	$(DOCKER_COMPOSE) down
	touch .tested

.PHONY: push
push .pushed: .tested
	$(DOCKER_COMPOSE) push tes
	touch .pushed

.PHONY: prod
prod:
	$(DOCKER_COMPOSE) -f docker-compose-prod.yml up -d

.PHONY: down
down:
	$(DOCKER_COMPOSE) stop
	$(DOCKER_COMPOSE) rm -f

.PHONY: shell
shell:
	$(DOCKER_COMPOSE) exec tes bash

.PHONY: root-shell
root-shell:
	$(DOCKER_COMPOSE) exec -u 0 tes bash

.PHONY: logs
logs:
	$(DOCKER_COMPOSE) logs -f

# deploy to kubernetes. Note that this requires kubectl to be configured.
.PHONY: deploy
deploy .dev_deployed: .pushed
	kubectl apply -k kubernetes/base
	touch .dev_deployed

.PHONY: deploy-test
deploy-test .test_deployed: .dev_deployed
	kubectl apply -k kubernetes/overlays/test
	touch .test_deployed

.PHONY: deploy-prod
deploy-prod: .test_deployed
	kubectl apply -k kubernetes/overlays/prod

.PHONY: deploy-peel
deploy-peel: .test_deployed
	kubectl apply -k kubernetes/overlays/tes-peel

docs: Doxyfile
	doxygen $<
	chmod -R a+rX docs
