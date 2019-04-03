from __future__ import absolute_import, division, print_function

import os, sys, shutil

PY2 = sys.hexversion < 0x03000000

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
    >>> Path('aa...').stem
    'aa...'
    >>> Path('aa...').suffix
    ''
    >>> p = Path('.').parts
    >>> f1.with_name('testimg.png')
    Path('/home/benedict/.config/pyformex/testimg.png')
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
    >>> p = Path('/etc/password')
    >>> q = Path('/etc/profile')
    >>> p.commonprefix(p,q,'/etc/pam.d')
    Path('/etc/p')
    >>> p.commonprefix(p,q,'/etc/group')
    Path('/etc')
    >>> p.commonpath(p,q,'/etc/pam.d')
    Path('/etc')
    >>> Path('//etc//password').resolve()
    Path('//etc/password')
    >>> Path('//etc//pam.d//').resolve()
    Path('//etc/pam.d')
    >>> Path('////etc//pam.d//').parts
    ('/', 'etc', 'pam.d')
    >>> p = Path('/etc/passwd')
    >>> p.relative_to('/')
    Path('etc/passwd')
    >>> p.relative_to('/etc')
    Path('passwd')
    >>> p.relative_to('/usr')
    Path('../etc/passwd')

    >>> Path('a/b//d').parts
    ('a', 'b', 'd')
    >>> Path('a/b/./d').parts
    ('a', 'b', 'd')
    >>> Path('a/b/../d').parts
    ('a', 'd')
    >>> Path('a/b/.../d').parts
    ('a', 'b', '...', 'd')

    >>> Path('/a/b/c.html').as_uri()
    'file:///a/b/c.html'
    >>> p = Path('my_text_file')
    >>> p.write_text('Text file contents')
    18
    >>> p.read_text()
    'Text file contents'
    >>> p.parent.glob('my_text_file')
    [Path('my_text_file')]
    >>> p.parent.glob('my_text_fil')
    []
    >>> p.parent.glob('my_text*')
    [Path('my_text_file')]
    """
    def __new__(self, *args):
        return str.__new__(self,os.path.normpath(os.path.join(*args)))

    def exists(self):
        return os.path.exists(self)

    def is_dir(self):
        return os.path.isdir(self)

    def is_file(self):
        return os.path.isfile(self)

    def is_symlink(self):
        return os.path.islink(self)

    def is_absolute(self):
        """
        >>> Path('/a/b').is_absolute()
        True
        >>> Path('a/b').is_absolute()
        False
        """
        return os.path.isabs(self)

    @property
    def parent(self):
        return Path(os.path.dirname(self))

    @property
    def name(self):
        return os.path.basename(self)

    @property
    def stem(self):
        stem,ext = os.path.splitext(self.name)
        if ext == '.':
            stem += ext
        return stem

    @property
    def suffix(self):
        ext = os.path.splitext(self)[1]
        if ext == '.':
            ext = ''
        return ext

    @property
    def parts(self):
        parts = []
        p = os.path.normpath(self)
        while True:
            head,tail = os.path.split(p)
            if tail:
                parts.insert(0,tail)
            if head == '':
                break
            if head[-1] == '/':
                parts.insert(0,head)
                break
            p = head
        return tuple(parts)

        return os.path.split(self)

    def with_name(self,name):
        return self.parent / name

    def with_suffix(self,suffix):
        return Path(os.path.splitext(self)[0] + suffix)

    def resolve(self):
        return Path(os.path.abspath(self))

    def as_uri(self):
        """
        >>> Path('/etc/passwd').as_uri()
        'file:///etc/passwd'
        """
        return 'file://' + self.resolve()

    def expanduser(self):
        return Path(os.path.expanduser(self))

    def samefile(self,other_file):
        return os.path.samefile(self,other_file)

    def commonprefix(self,other,*args):
        return Path(os.path.commonprefix([self,other]+list(args)))

    if PY2:
        def commonpath(self,other,*args):
            common = self.commonprefix(self,other,*args)
            cparts = common.parts
            sparts = self.parts
            last = len(cparts) - 1
            if cparts[last] == sparts[last]:
                return Path(*cparts)
            else:
                return Path(*cparts[:-1])
    else:
        def commonpath(self,other,*args):
            return Path(os.path.commonpath([self,other]+list(args)))

    def relative_to(self,other):
        return Path(os.path.relpath(self, start=other))

    def joinpath(self,*other):
        """Join other components to Path"""
        return Path(os.path.join(self,*other))

    def __truediv__(self, component):
        """Use / operator for joining path components"""
        return Path(os.path.join(self,component))

    if PY2:
        # Just in case one runs a script without importing new style division
        __div__ = __truediv__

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

    def open(self,mode='r', buffering=-1):
        return open(self,mode,buffering)

    def touch(self):
        self.open('a').close()

    def unlink(self):
        os.unlink(self)

    def stat(self):
        return os.stat(self)

    def as_uri(self):
        return "file://" + self

    def read_text(self):
        with self.open('r') as f:
            text = f.read()
        return text

    def write_text(self,text):
        with self.open('w') as f:
            f.write(text)
        return self.stat().st_size

    def glob(self,pattern):
        import glob
        return [Path(i) for i in glob.glob(os.path.join(self,pattern))]

    @classmethod
    def cwd(clas):
        return Path(os.getcwd())

    @classmethod
    def home(clas):
        return Path(os.environ['HOME'])

    def link(self,dst):
        os.symlink(self,dst)
        return Path(dst)

    def move(self,dst):
        os.replace(self,dst)
        return Path(dst)

    def copy(self,dst):
        return Path(shutil.copy(self,dst))

    remove = unlink
    replace = move
    rename = move

    def removeTree(self):
        shutil.rmtree(self)



# os.stat() 	Path.owner(), Path.group()
# os.chmod() 	Path.chmod()


if __name__ == "__main__":

    import doctest
    doctest.testmod()
