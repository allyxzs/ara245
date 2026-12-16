.PHONY: build test demo grafico serve assets check clean
build:
	./bin/ara245 --version
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara245 demo
grafico:
	./bin/ara245 grafico assets/grafico.svg
serve:
	./bin/ara245 serve
assets:
	python3 tools/make_assets.py
check: test
	./bin/ara245 grafico /tmp/grafico-245.svg
	diff assets/grafico.svg /tmp/grafico-245.svg
	./bin/ara245 demo > /dev/null
	./bin/ara245 analisar exemplo/avisos-exemplo.json > /dev/null
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
