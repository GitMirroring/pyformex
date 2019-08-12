import os
import io


import numpy as np


from pyformex.mesh import Mesh
from pyformex.coords import Coords
from pyformex.elements import Elems


NESTED = {
    'import': (
        'importelset',
        'importnset', ),
    'material': (
        'density',
        'elastic',
        'plastic',
        'damping',
        'hyperelastic',
        'depvar',
        'usermaterial', ),
    'beamsection': (
        'transverseshearstiffness', ),
    'contact': (
        'contactinclusions',
        'contactexclusions',
        'contactpropertyassignment',
        'contactcontrolsassignment',
        'surfacepropertyassignment', ),
    'output': (
        'nodeoutput',
        'elementoutput',
        'contactoutput',
        'energyoutput', ),
    'surfaceinteraction': (
        'friction', ),
    }


def distribute_data_lines(values=(), max_per_line=16):

    data_lines = [[], ]

    for value in values:

        if len(data_lines[-1]) >= max_per_line:
            data_lines.append([])

        data_lines[-1].append(value)

    return data_lines


class Sequence(list):
    """Subclass of `list` that forces all items inside to be of same type
    """

    object_type = (list, )

    @classmethod
    def check(cls, value):

        if cls.object_type:
            if not isinstance(value, cls.object_type):
                raise ValueError('Objects must be of {}, got {}'.format(cls.object_type, type(value)))

        return value

    def append(self, value):
        list.append(self, self.check(value))

    def extend(self, iterable):
        list.extend(self, self.__class__(iterable))

    def insert(self, index, value):
        list.insert(self, index, self.check(value))

    def __add__(self, *args, **kwargs):
        return self.__class__(list.__add__(self, *args, **kwargs))

    def __iadd__(self, *args, **kwargs):
        return self.__class__(list.__iadd__(self, *args, **kwargs))

    def __init__(self, seq=()):

        for item in seq:
            self.check(item)

        list.__init__(self, seq)

    def __setitem__(self, index, value):
        list.__setitem__(self, index, self.check(value))

    def __getitem__(self, item):

        if isinstance(item, slice):
            return self.__class__(list.__getitem__(self, item))
        if not isinstance(item, int):
            return self.__class__([value for value in self if value == item])
        else:
            return list.__getitem__(self, item)


class Keyword:
    """Abaqus Input File Keyword
    """

    def __init__(self, key, data=(), comments=(), **kwargs):
        """Initialize keyword

        :param key: keyword
        :param data: sequence of keyword data sequences
        :param comments: list keyword comment lines
        :param kwargs: to update keyword parameters
        """

        assert isinstance(key, str)

        self.key = key.lower()

        self.data = list()
        for d in data:
            self.data.append(d)

        self.parameter = dict()
        self.parameter.update(**kwargs)

        self.options = KeywordBlock()

        self.comments = []
        for comment in comments:
            assert isinstance(comment, str)
            self.comments.append(comment)

        self.tag = self.parameter.get('name')

        if self.key in ['node', 'nset']:
            self.tag = self.parameter.get('nset')

        if self.key in ['element', 'elset']:
            self.tag = self.parameter.get('elset')

    @property
    def lookup_key(self):
        return self.key.lower().replace(' ', '')

    def option(self, *args, **kwargs):
        return self.options.keyword(*args, **kwargs)

    @classmethod
    def read(cls, file):
        """"""

        # List of comments
        comments = []

        # Start reading lines
        line = file.readline()

        while line:

            # Skip comment lines
            if line.startswith('**'):
                comments.append(line[2:])

            # Read keyword info
            elif line.startswith('*'):

                # Read keyword line
                key_line = line.strip('* ' + os.linesep).split(',')

                # Get keyword
                keyword = key_line.pop(0)

                # Initialize options dict
                kwargs = {}
                for item in key_line:

                    # Keyword options can have value or no value
                    if '=' in item:
                        key, value = item.split('=')
                    else:
                        key, = item.split('=')
                        value = None

                    kwargs.update({key.lower().strip(): cls.parse(value)})

                # Initialize a new keyword
                new = cls(keyword, comments=comments, **kwargs)

                # Need to keep track of current location in file
                loc = file.tell()
                line = file.readline()

                # Read data lines
                while not line.startswith('*') and line:

                    # Data
                    data = line.strip().split(',')

                    # Add data to keyword
                    new.data.append([cls.parse(d) for d in data])

                    loc = file.tell()
                    line = file.readline()

                # Go back to last position
                file.seek(loc)

                return new

            # New line
            line = file.readline()

    @staticmethod
    def parse(value=None):
        """Parse a value from string

        :param value:
        :return:
        """

        if value is None:
            return value
        else:
            try:
                return int(value)
            except ValueError:
                try:
                    return float(value)
                except ValueError:
                    return value.upper().strip()

    def __str__(self):

        line = ''

        for comment in self.comments:
            line += '**{}'.format(comment)

        line += '*{}'.format(self.key.title())

        for key, value in self.parameter.items():

            if value is not None:
                line += ', {}={}'.format(key, value.tag if isinstance(value, Keyword) else value)
            else:
                line += ', {}'.format(key)

        line += os.linesep

        for dat in self.data:
            line += '{}'.format(', '.join(
                [value.tag if isinstance(value, Keyword) else str(value) for value in dat]))
            line += os.linesep

        for option in self.options:
            line += '{}'.format(option)

        return line

    def __repr__(self):

        if self.tag is not None:
            return '{} --> {}'.format(self.lookup_key, self.tag)
        else:
            return '{}'.format(self.lookup_key)

    def __getattr__(self, item):

        try:
            return self.__dict__['parameter'].__getitem__(item)
        except KeyError:
            return super(Keyword, self).__getattribute__(item)

    def __setattr__(self, item, value):

        try:
            if item in self.parameter:
                self.parameter[item] = value
            else:
                raise AttributeError

        except AttributeError:
            super(Keyword, self).__setattr__(item, value)

    def structure(self, indent=''):

        line = ''
        line += '%s{} {}'.format(self.key, self.parameter).replace(
            ': None', '').replace("'", '').replace('{}', '') % indent
        line += os.linesep

        if self.data:
            line += '%s...' % indent
            line += os.linesep

        for option in self.options:
            line += option.structure(indent=indent + '\t')

        return line

    def __eq__(self, other):
        return self.lookup_key == other.lower().replace(' ', '')


class KeywordBlock(Sequence):

    object_type = (Keyword, )
    _level = None

    def __init__(self, *args, **kwargs):

        Sequence.__init__(self, *args, **kwargs)

        self._closed = False
        self._keyword = None

        self.n_offset = 1
        self.e_offset = 1

    def keyword(self, *args, **kwargs):

        if self._closed:
            raise ValueError('You must open the sequence first.')

        new = Keyword(*args, **kwargs)

        self.append(new)

        return new

    @classmethod
    def read(cls, file):

        new = cls()

        key = Keyword.read(file)

        while key:

            new.append(key)

            key = Keyword.read(file)

        tagged = {}

        for keyword in new:

            if keyword.tag and keyword.tag not in tagged:
                tagged[keyword.tag] = keyword

        for keyword in new:

            for key, value in keyword.parameter.items():

                if value in tagged and tagged[value] is not keyword:
                    keyword.parameter[key] = tagged[value]

            for line in keyword.data:
                for loc, value in enumerate(line):

                    if value in tagged and tagged[value] is not keyword:
                        line[loc] = tagged[value]

        new.fold()

        return new

    def fold(self):

        old = self.copy()

        self.__init__()

        while old:

            keyword = old.pop(0)

            if keyword.lookup_key in NESTED:

                option = old.pop(0)
                while option.lookup_key in NESTED[keyword.lookup_key] and old:

                    keyword.options.append(option)

                    option = old.pop(0)

                old.insert(0, option)

            self.append(keyword)

    def unfold(self):

        old = self.copy()

        self.__init__()

        while old:
            self.append(old.pop(0))
            for option in self[-1].options:
                self.append(option)

    @property
    def structure(self):
        return ''.join([keyword.structure() for keyword in self])

    def __str__(self):

        if self._closed:
            return str(self._keyword.tag)
        else:
            return ''.join([str(keyword) for keyword in self])

    def __add__(self, *args, **kwargs):

        for arg in args:
            if isinstance(arg, KeywordBlock):
                if not arg._closed:
                    raise ValueError('You must close the sequence first.')

        return super(Sequence, self).__add__(*args, **kwargs)

    def __iadd__(self, *args, **kwargs):

        for arg in args:
            if isinstance(arg, KeywordBlock):
                if not arg._closed:
                    raise ValueError('You must close the sequence first.')

        return super(Sequence, self).__iadd__(*args, **kwargs)

    def open(self, *args, **kwargs):

        self._keyword = Keyword(self.level(), *args, **kwargs)

        if self and self._closed:
            self.pop(+0)
            self.pop(-1)

        self.insert(0, self._keyword)

        self._closed = False

    def close(self):

        self.append(Keyword('end %s' % self.level()))

        self._closed = True

    def __repr__(self):

        if self._closed:
            return '{} --> {}'.format(self.level(), self._keyword.tag)
        else:
            return super(KeywordBlock, self).__repr__()

    def __getitem__(self, item):

        new = super(KeywordBlock, self).__getitem__(item)
        new._keyword = self._keyword

        return new

    @classmethod
    def level(cls):
        return cls._level

    def add_nodes(self, obj, offset=None, **kwargs):

        if offset is None:
            offset = self.n_offset

        nodes = Nodes(obj, offset=offset, **kwargs)

        self.append(nodes)

        self.n_offset = nodes.data[-1][0] + 1

        return nodes

    def add_elements(self, obj, e_type, n_offset=None, e_offset=None, **kwargs):

        if n_offset is None:
            n_offset = self.n_offset

        if e_offset is None:
            e_offset = self.e_offset

        elements = Elements(obj, e_type, n_offset=n_offset, e_offset=e_offset, **kwargs)

        self.append(elements)

        self.e_offset = elements.data[-1][0] + 1

        return elements


class Root(KeywordBlock):
    """"""

    _level = 'model'

    def __init__(self, *args, **kwargs):

        KeywordBlock.__init__(self, *args, **kwargs)


class Part(KeywordBlock):
    """"""

    _level = 'part'

    def __init__(self, *args, **kwargs):

        KeywordBlock.__init__(self, *args, **kwargs)

        self._closed = True

    def open(self, name, *args, **kwargs):

        super(Part, self).open(name=name, *args, **kwargs)


class Instance(KeywordBlock):
    """"""

    _level = 'instance'

    def __init__(self, *args, **kwargs):

        KeywordBlock.__init__(self, *args, **kwargs)

        self._closed = True

        self.part = None

    def open(self, name, part, *args, **kwargs):

        self.part = part

        super(Instance, self).open(name=name, part=part, *args, **kwargs)

    def __getitem__(self, item):

        new = super(Instance, self).__getitem__(item)

        for extra in self.part.__getitem__(item):

            extra_copy = Keyword.read(io.StringIO(str(extra)))
            extra_copy.tag = '%s.%s' % (self, extra_copy.tag)

            new.append(extra_copy)

        return new


class Assembly(KeywordBlock):
    """"""

    _level = 'assembly'

    def __init__(self, *args, **kwargs):

        KeywordBlock.__init__(self, *args, **kwargs)

        self._closed = True

    def open(self, name, *args, **kwargs):

        super(Assembly, self).open(name=name, *args, **kwargs)


class Step(KeywordBlock):
    """"""

    _level = 'step'

    def __init__(self, *args, **kwargs):

        KeywordBlock.__init__(self, *args, **kwargs)

        self._closed = True

    def open(self, name, *args, **kwargs):

        super(Step, self).open(name=name, *args, **kwargs)


class ModelDatabase:

    def __init__(self):

        self.root = KeywordBlock()

        self.parts = []
        self.steps = []

        self.assembly = Assembly()

    @classmethod
    def read(cls, filename):

        new = cls()

        with open(filename) as file:

            old = KeywordBlock.read(file)

            while old:

                keyword = old.pop(0)

                if keyword == Part.level():

                    block = Part()
                    block.open(data=keyword.data, **keyword.parameter)

                    keyword = old.pop(0)

                    while old and keyword != 'end %s' % block.level():

                        block.append(keyword)
                        keyword = old.pop(0)

                    block.close()

                    new.parts.append(block)

                elif keyword == Assembly.level():

                    block = Assembly()
                    block.open(data=keyword.data, **keyword.parameter)

                    keyword = old.pop(0)

                    while old and keyword != 'end %s' % block.level():

                        block.append(keyword)
                        keyword = old.pop(0)

                    block.close()

                    new.assembly = block

                elif keyword == Step.level():

                    block = Step()
                    block.open(data=keyword.data, **keyword.parameter)

                    keyword = old.pop(0)

                    while old and keyword != 'end %s' % block.level():
                        block.append(keyword)
                        keyword = old.pop(0)

                    block.close()
                    new.steps.append(block)

                else:

                    new.root.append(keyword)

        return new


class Material(Keyword):
    """Keyword template to format materials
    """

    def __init__(self, name):
        Keyword.__init__(self, 'material', name=name)

    def density(self, value):
        return self.option('density', data=[(value, ), ])

    def hyperelastic(self, kind, data, **kwargs):

        kwargs.update({kind: None})
        return self.option('hyperelastic', data=distribute_data_lines(data, 8), **kwargs)

    def damping(self, alpha=0., beta=0., **kwargs):

        if alpha > 0:
            kwargs.update(alpha=alpha)

        if beta > 0:
            kwargs.update(beta=beta)

        return self.option('damping', **kwargs)


class Nodes(Keyword):

    def __init__(self, obj, offset=1, **kwargs):

        data = []

        if isinstance(obj, Mesh):
            data += [
                (label, ) + tuple(values) for label, values in enumerate(obj.coords, offset)]

        elif isinstance(obj, Coords):
            data += [
                (label, ) + tuple(values) for label, values in enumerate(obj, offset)]
        else:
            data = obj

        Keyword.__init__(self, 'node', data=data, **kwargs)

    @property
    def labels(self):
        return np.array([line[0] for line in self.data])


class Elements(Keyword):

    def __init__(self, obj, e_type, n_offset=1, e_offset=1, **kwargs):

        data = []

        if isinstance(obj, Mesh):
            data += [
                (label, ) + tuple(values) for label, values in enumerate(obj.elems + n_offset, e_offset)]

        elif isinstance(obj, Elems):
            data += [
                (label, ) + tuple(values) for label, values in enumerate(obj + n_offset, e_offset)]
        else:
            data = obj

        Keyword.__init__(self, 'element', type=e_type, data=data, **kwargs)

    @property
    def labels(self):
        return np.array([line[0] for line in self.data])
