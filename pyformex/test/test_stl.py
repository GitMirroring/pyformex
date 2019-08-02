import struct

ASCII_FACET = """facet normal 0 0 0
outer loop
vertex {facet[0][0]:.4f} {facet[0][1]:.4f} {facet[0][2]:.4f}
vertex {facet[1][0]:.4f} {facet[1][1]:.4f} {facet[1][2]:.4f}
vertex {facet[2][0]:.4f} {facet[2][1]:.4f} {facet[2][2]:.4f}
endloop
endfacet
"""


BINARY_HEADER = "80sI"
BINARY_FACET = "12fH"


class STLWriter:

    def __init__(self, io_stream):

        self.io_stream = io_stream
        self._write_header()

    def _write_header(self):
        self.io_stream.write('solid pyFormex\n')

    def close(self):
        self.io_stream.write('endsolid pyFormex\n')

    def _write(self, facet):
        self.io_stream.write(ASCII_FACET.format(facet=facet))

    def add_facet(self, facet):
        self._write(facet)

    def add_facets(self, facets):
        for facet in facets:
            self.add_facet(facet)


class BinarySTLWriter(STLWriter):

    def __init__(self, io_stream):
        self.counter = 0
        STLWriter.__init__(self, io_stream)

    def close(self):
        self._write_header()

    def _write_header(self):
        self.io_stream.seek(0)
        self.io_stream.write(
            struct.pack(BINARY_HEADER, b'pyFormex Binary STL Writer', self.counter))

    def _write(self, facet):

        self.counter += 1

        data = [
            0., 0., 0.,
            facet[0][0], facet[0][1], facet[0][2],
            facet[1][0], facet[1][1], facet[1][2],
            facet[2][0], facet[2][1], facet[2][2],
            0
        ]

        self.io_stream.write(
            struct.pack(BINARY_FACET, *data))


def example():

    from pyformex.simple import sphere
    from pyformex.filewrite import writeSTL

    mesh = sphere(50)

    writeSTL('test.stl', mesh.coords[mesh.elems], binary=True)

    exit()

    with open('cube.stl', 'bw') as file:

        writer = BinarySTLWriter(file)
        writer.add_facets(mesh.coords[mesh.elems])
        writer.close()


if __name__ == '__main__':

    example()
