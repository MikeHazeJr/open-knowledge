.PHONY: verify check test
verify:
	python3 tools/check_project.py
	python3 -m knowledge check
	python3 -m unittest discover -s tests -v

check:
	python3 -m knowledge check

test:
	python3 -m unittest discover -s tests -v
