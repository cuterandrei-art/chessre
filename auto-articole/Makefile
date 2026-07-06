.PHONY: install dev test generate batch dashboard clean

install:  ## Instaleaza dependintele de baza
	pip install -r requirements.txt

dev:  ## Instaleaza pachetul editabil, cu extras de dev + web
	pip install -e ".[dev,web]"

test:  ## Ruleaza testele
	PYTHONPATH=src python -m pytest -q

generate:  ## Genereaza un draft
	PYTHONPATH=src python -m autoart.cli generate

batch:  ## Genereaza in lot (conform config.batch)
	PYTHONPATH=src python -m autoart.cli batch

dashboard:  ## Porneste panoul web de aprobare
	PYTHONPATH=src python -m autoart.web

clean:  ## Sterge datele generate local
	rm -rf data out
