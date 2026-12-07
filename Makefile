.PHONY: dev build check test content-check docker

dev: content-check
	zola serve --interface 127.0.0.1 --port 3077
build: content-check
	zola build
content-check:
	python3 scripts/check-content.py
test:
	python3 -m unittest discover -s tests -v
check: build test
	python3 scripts/check-site.py
docker:
	docker build -t dry-run:local .
