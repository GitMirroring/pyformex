import numpy as np
from pyformex.mesh import Mesh
from pyformex.formex import Formex


from pyformex import canvas


class HEdge:

    def __init__(self):

        self._vertex = None

        self._twin = None
        self._next = None
        self._face = None

    @property
    def vertex(self):
        return self._vertex

    @vertex.setter
    def vertex(self, value):

        assert isinstance(value, HVertex)

        self._vertex = value

    @property
    def twin(self):
        return self._twin

    @twin.setter
    def twin(self, value):

        assert isinstance(value, HEdge)

        self._twin = value

    @property
    def next(self):
        return self._next

    @next.setter
    def next(self, value):

        assert isinstance(value, HEdge)

        self._next = value

    @property
    def face(self):
        return self._face

    @face.setter
    def face(self, value):

        assert isinstance(value, HFace)

        self._face = value


class HVertex:

    def __init__(self, x=None, y=None, z=None, edge=None):

        self._x = None
        self._y = None
        self._z = None

        if x is not None:
            self.x = x

        if y is not None:
            self.y = y

        if z is not None:
            self.z = z

        self._edge = None

        if edge is not None:
            self.edge = edge

    @property
    def x(self):
        return self._x

    @x.setter
    def x(self, value):
        self._x = float(value)

    @property
    def y(self):
        return self._y

    @y.setter
    def y(self, value):
        self._y = float(value)

    @property
    def z(self):
        return self._z

    @z.setter
    def z(self, value):
        self._z = float(value)

    @property
    def coordinates(self):
        return self.x, self.y, self.z


class HFace:

    def __init__(self):

        self._edge = None

    @property
    def edge(self):
        return self._edge

    @edge.setter
    def edge(self, value):

        assert isinstance(value, HEdge)
        self._edge = value

    @property
    def edges(self):

        edges = []

        start = self.edge

        edge = start.next
        while edge != start:

            edges.append(edge)

            edge = edge.next

        edges.append(edge)

        return edges


class HMesh:

    def __init__(self):

        self._vertices = None

        self._faces = None
        self._edges = None

    @property
    def vertices(self):
        return self._vertices

    @vertices.setter
    def vertices(self, coordinates):

        self._vertices = []

        for xyz in coordinates:
            self._vertices.append(HVertex(*xyz))

    @property
    def edges(self):
        return self._edges

    @property
    def faces(self):
        return self._faces

    @property
    def coordinates(self):
        return np.array([vertex.coordinates for vertex in self.vertices])

    @property
    def elements(self):
        return self._edges

    @elements.setter
    def elements(self, elements):

        edges_dict = {}
        self._faces = []

        for fid, edges in enumerate(elements[:, [(0, 1, 2), (1, 2, 3), (2, 3, 0), (3, 0, 1)]]):

            fce = HFace()
            edg = None

            for node_a, node_b, node_c in edges:

                edg = edges_dict[(node_a, node_b)] = edges_dict.get((node_a, node_b), HEdge())
                twn = edges_dict[(node_b, node_a)] = edges_dict.get((node_b, node_a), HEdge())
                nxt = edges_dict[(node_b, node_c)] = edges_dict.get((node_b, node_c), HEdge())

                edg.vertex = self.vertices[node_a]
                twn.vertex = self.vertices[node_b]
                nxt.vertex = self.vertices[node_b]

                edg.face = fce
                nxt.face = fce

                edg.twin = twn
                twn.twin = edg

                edg.next = nxt

            fce.edge = edg

            self._faces.append(fce)

        self._edges = list(edges_dict.values())


def main():

    mesh = Mesh(eltype='hex8').getBorderMesh().cselect(0).subdivide(50, 50)

    print(mesh.nelems())

    half = HMesh()
    half.vertices = mesh.coords
    half.elements = mesh.elems

    # if canvas:
    #
    #     canvas.removeAll()
    #     canvas.addActor(
    #         Formex([[edge.vertex.coordinates for edge in face.edges] for face in half.faces]).actor(color=0))


if __name__ == '__main__':

    main()


if __name__ == '__draw__':

    main()
