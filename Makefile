#
# Task runner for this project's development lifecycle. Each target wraps a
# same-named script in `run/`.
#
# Run `./run/install` directly, because it needs options to say where to
# install the skills.
#

.PHONY: check test format help

help:
	@echo "Available targets:"
	@echo "  check  - Check that the skills collection is consistent"
	@echo "  test   - Test the scripts bundled with the skills"
	@echo "  format - Format the Markdown files"
	@echo "  help   - Show this help message"

check:
	./run/check

test:
	./run/test

format:
	./run/format
