import numpy as np

from pyformex import formex
from pyformex import canvas


class KleinBottle:
    """Parametrization of Klein bottle
    """

    def __init__(self, u, v):
        """

        :param u: array with values 0 <= u <= pi
        :param v: array with values 0 <= u <= 2 * pi
        """

        x = np.sum(
            [np.outer(a * np.cos(u) ** i * np.sin(u) ** j, np.cos(v) ** k) for a, i, j, k in zip(
                [-2 / 5, -2 / 3, 4, -12, 8],
                [1, 2, 1, 5, 7],
                [0, 1, 1, 1, 1],
                [1, 1, 0, 0, 0])], axis=0)

        y = np.sum(
            [np.outer(a * np.cos(u) ** i * np.sin(u) ** j, np.cos(v) ** k) for a, i, j, k in zip(
                [4, -1 / 5, 1 / 5, -1 / 3, 1 / 3, 16 / 5, -16 / 5, 16 / 3, -16 / 3],
                [0, 0, 2, 1, 3, 4, 6, 5, 7],
                [2, 1, 1, 2, 2, 1, 1, 2, 2],
                [0, 1, 1, 1, 1, 1, 1, 1, 1])], axis=0)

        z = np.sum(
            [np.outer(a * np.cos(u) ** i * np.sin(u) ** j, np.sin(v) ** k) for a, i, j, k in zip(
                [2 / 5, 2 / 3],
                [0, 1],
                [0, 1],
                [1, 1])], axis=0)

        # Coordinates array
        self.xyz = np.array([x, y, z]).T[:, :, np.newaxis]

    def formex(self):

        faces = np.concatenate([
            self.xyz[:-1, :-1],
            self.xyz[+1:, :-1],
            self.xyz[+1:, +1:],
            self.xyz[:-1, +1:],
        ], axis=2).reshape((-1, 4, 3))

        return formex.Formex(faces)


def main():
    """Main script
    """

    u = np.linspace(0, 1 * np.pi, 201)
    v = np.linspace(0, 1 * np.pi, 101)

    bottle = KleinBottle(u, v)

    canvas.removeAll()
    canvas.addActor(bottle.formex().actor(color=1, bkcolor=3))


if __name__ == '__draw__':

    main()
