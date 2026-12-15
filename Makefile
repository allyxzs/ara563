.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara563 demo

grafico:
	./bin/ara563 grafico assets/grafico.svg

serve:
	./bin/ara563 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara563 demo > /dev/null
	./bin/ara563 grafico /tmp/grafico-563.svg
	diff assets/grafico.svg /tmp/grafico-563.svg
	./bin/ara563 analisar exemplo/ong.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
