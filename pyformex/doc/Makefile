RST2MAN:= $(shell which rst2man)
ifndef RST2MAN
  RST2MAN:= /usr/share/docutils/scripts/python3/rst2man
endif

manpages: pyformex.1

pyformex.1: pyformex.1.rst
	$(RST2MAN) $< > $@

clean:
	rm -f pyformex.1
