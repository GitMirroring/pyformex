import numpy as np
from pyformex.mesh import Mesh


class Vertex(np.ndarray):
    """
    """

    def __new__(cls, coordinates=(), dtype=float, *args, **kwargs):

        shape = len(coordinates), 3

        new = super(Vertex, cls).__new__(
            cls, shape, dtype, *args, **kwargs)

        new[:] = coordinates

        return new


class HalfEdge(np.ndarray):
    """
    """

    def __new__(cls, vertex=(), face=(), next=(), twin=(), length=None, dtype=int, *args, **kwargs):

        assert len(vertex) == len(face) == len(next) == len(twin)

        shape = len(vertex), 4

        new = super(HalfEdge, cls).__new__(
            cls, shape, dtype, *args, **kwargs)

        new[:, 0] = vertex

        new[:, 1] = face
        new[:, 2] = next
        new[:, 3] = twin

        return new

    @property
    def vertex(self):
        return self[:, 0]

    @vertex.setter
    def vertex(self, value):
        self[:, 0] = value

    @property
    def face(self):
        return self[:, 1]

    @face.setter
    def face(self, value):
        self[:, 1] = value

    @property
    def next(self):
        return self[:, 2]

    @next.setter
    def next(self, value):
        self[:, 2] = value

    @property
    def twin(self):
        return self[:, 3]

    @twin.setter
    def twin(self, value):
        self[:, 3] = value


def main():

    mesh = Mesh(eltype='quad4').subdivide(50, 50)

    facet = mesh.elems

    # half_edge = HalfEdge(
    #     mesh.elems.flat,
    #     np.arange(facet.shape[0]).repeat(facet.shape[1]),
    #     np.roll(np.arange(facet.size).reshape(facet.shape), -1, axis=1).flat,
    #     facet.size * (-1, ), )

    edges = np.empty(2 * (facet.max() + 1, ), dtype=int)
    edges[:] = -1

    nr = np.arange(facet.size)

    edges[facet[:, 0], facet[:, 1]] = nr[0::4]
    edges[facet[:, 1], facet[:, 2]] = nr[1::4]
    edges[facet[:, 2], facet[:, 3]] = nr[2::4]
    edges[facet[:, 3], facet[:, 0]] = nr[3::4]

    # edges[facet[:, [1, 0]]] = 1

    print(edges)

    # print(half_edge[2:10].vertex)
    # print(half_edge[2:10].face)
    # print(half_edge[2:10].next)
    # print(half_edge[2:10].twin)


if __name__ == '__main__':

    main()