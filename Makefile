#
#
# Makefile for installing a complete pyFormex from source tarball
#

.PHONY: build install


build:
	python setup.py build
	make -C pyformex/extra build

install:
	python setup.py install
	make -C pyformex/extra install

# End
