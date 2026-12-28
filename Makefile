.PHONY: all install run debug clean test lint lint-strict build

VENV    := .venv
PYTHON  := $(VENV)/bin/python
PACKAGE := dist/pac-man
ZIP     := dist/pac-man-linux

all: install run

$(PYTHON):
	python3 -m venv $(VENV)

install: $(PYTHON)
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r requirements.txt

run:
	$(PYTHON) pac-man.py config.json

debug:
	$(PYTHON) -m pdb pac-man.py config.json

clean:
	find . -type d -name "__pycache__" -not -path "./.venv/*" -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache build dist .venv

# Package for itch.io: a folder and the same folder as a zip to upload.
build: $(PYTHON)
	$(PYTHON) -m PyInstaller --noconfirm --clean pac-man.spec
	cp config.json INSTRUCTIONS.txt .itch.toml $(PACKAGE)/
	$(PYTHON) -c "import shutil; shutil.make_archive('$(ZIP)', 'zip', '$(PACKAGE)')"
	@echo "Ready: $(PACKAGE)/ and $(ZIP).zip"

lint:
	$(PYTHON) -m flake8 --exclude $(VENV),build,dist . && $(PYTHON) -m mypy . --exclude $(VENV) --exclude '^(build|dist)/' --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	$(PYTHON) -m flake8 --exclude $(VENV),build,dist . && $(PYTHON) -m mypy . --exclude $(VENV) --exclude '^(build|dist)/' --strict
