from __future__ import absolute_import, division, print_function

import os


class Path(str):
    """A Path class that is also a str.

    Examples
    --------
    >>> p1 = Path('/home/benedict')
    >>> p1
    Path('/home/benedict')
    >>> p1.exists()
    True
    >>> os.path.exists(p1)
    True
    >>> p1.is_dir()
    True
    >>> p1.is_file()
    False
    >>> p1.is_symlink()
    False
    >>> p1.is_absolute()
    True
    >>> p1.resolve()
    Path('/home/benedict')
    >>> f1 = p1 / '.config' / 'pyformex' / 'pyformex.conf'
    >>> f1
    Path('/home/benedict/.config/pyformex/pyformex.conf')
    >>> p1.joinpath('.config', 'pyformex', 'pyformex.conf') == f1
    True
    >>> f1.parent
    Path('/home/benedict/.config/pyformex')
    >>> f1.name
    'pyformex.conf'
    >>> f1.stem
    'pyformex'
    >>> f1.suffix
    '.conf'
    >>> f1.with_suffix('.cfg')
    Path('/home/benedict/.config/pyformex/pyformex.cfg')
    >>> p2 = Path('~').expanduser()
    >>> p2
    Path('/home/benedict')
    >>> Path.home()
    Path('/home/benedict')
    >>> p1.samefile(p2)
    True
    >>> Path.cwd()
    Path('/home/benedict/prj/pyformex')


    """
    def __new__(self, *args):
        return str.__new__(self,os.path.join(*args))

    def exists(self):
        return os.path.exists(self)

    def is_dir(self):
        return os.path.isdir(self)

    def is_file(self):
        return os.path.isfile(self)

    def is_symlink(self):
        return os.path.islink(self)

    def is_absolute(self):
        return os.path.isabs(self)

    @property
    def parent(self):
        return Path(os.path.dirname(self))

    @property
    def name(self):
        return os.path.basename(self)

    @property
    def stem(self):
        return os.path.splitext(self.name)[0]

    @property
    def suffix(self):
        return os.path.splitext(self)[1]

    def with_suffix(self,suffix):
        return Path(os.path.splitext(self)[0] + suffix)

    def resolve(self):
        return Path(os.path.abspath(self))

    def expanduser(self):
        return Path(os.path.expanduser(self))

    def samefile(self,other_file):
        return os.path.samefile(self,other_file)

    def joinpath(self,*other):
        """Join other components to Path"""
        return Path(os.path.join(self,*other))

    def __truediv__(self, component):
        """Use / operator for joining path components"""
        return Path(os.path.join(self,component))

    def __add__(self, suffix):
        return Path(str(self)+suffix)

    def __repr__(self):
        #return str.__add__(str.__add__("Path('",self),"')")
        return ''.join(["Path('",self,"')"])

    def mkdir(self,mode=0o777, parents=False, exist_ok=False):
        if exist_ok and self.exists() and self.resolve().is_dir():
            pass
        else:
            if parents:
                os.makedirs(self, mode)
            else:
                os.mkdir(self, mode)

    def rmdir(self):
        os.rmdir(self)

    def open(self,mode):
        return open(self,mode)

    def touch(self):
        self.open('a').close()

    def unlink(self):
        os.unlink(self)

    def stat(self):
        return os.stat(self)

    @classmethod
    def cwd(clas):
        return Path(os.getcwd())

    @classmethod
    def home(clas):
        return Path(os.environ['HOME'])



# os.stat() 	Path.owner(), Path.group()
# os.chmod() 	Path.chmod()
# os.mkdir() 	Path.mkdir()
# os.rename() 	Path.rename()
# os.replace() 	Path.replace()
# os.rmdir() 	Path.rmdir()
# os.remove(), os.unlink() 	Path.unlink()


if __name__ == "__main__":

    import doctest
    doctest.testmod()
