APP      = maze
INSTALL  ?= $(HOME)/.local/bin
PYTHON   = python3

.PHONY: all install uninstall clean dvi dist test run

all:
	@echo "Готово. Запуск: make run"

run:
	$(PYTHON) main.py

install:
	mkdir -p $(DESTDIR)$(INSTALL)
	cp maze.py cave.py gui.py main.py $(DESTDIR)$(INSTALL)/
	printf '#!/bin/sh\ncd %s && exec $(PYTHON) main.py "$$@"\n' \
	    "$(DESTDIR)$(INSTALL)" > $(DESTDIR)$(INSTALL)/$(APP)
	chmod +x $(DESTDIR)$(INSTALL)/$(APP)
	@echo "Установлено в $(DESTDIR)$(INSTALL)/$(APP)"

uninstall:
	rm -f $(DESTDIR)$(INSTALL)/$(APP)
	rm -f $(DESTDIR)$(INSTALL)/maze.py $(DESTDIR)$(INSTALL)/cave.py \
	      $(DESTDIR)$(INSTALL)/gui.py $(DESTDIR)$(INSTALL)/main.py
	@echo "Удалено из $(DESTDIR)$(INSTALL)"

clean:
	rm -rf __pycache__ tests/__pycache__ dist *.spec

dvi:
	@echo "Документация: docstrings в модулях (стиль Google)"

dist:
	mkdir -p dist
	tar -czf dist/$(APP)-1.0.tar.gz *.py Makefile README.md tests

test:
	$(PYTHON) -m unittest discover -s tests -v