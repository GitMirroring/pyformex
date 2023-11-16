RST2MAN:= rst2man

manpages: pyformex.1

pyformex.1: pyformex.1.rst
	$(RST2MAN) $< > $@

clean:
	rm -f pyformex.1
