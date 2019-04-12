from __future__ import absolute_import, division, print_function

import os, sys, shutil, tempfile, re

PY2 = sys.hexversion < 0x03000000

class Path(str):
    """A Path class that is also a str.

    Parameters
    ----------
    args: :term:`path_like`, ...
        One or more path components that will be concatenated to form the
        new Path. It can be relative or absolute.

    Examples
    --------
    >>> p0 = Path('pyformex/gui/menus')
    >>> p0
    Path('pyformex/gui/menus')
    >>> p0.exists()
    True
    >>> p0.is_dir()
    True
    >>> p0.is_file()
    False
    >>> p0.is_symlink()
    False
    >>> p0.is_absolute()
    False
    >>> p0.resolve()
    Path('/home/benedict/prj/pyformex/pyformex/gui/menus')
    >>> home = Path.home()
    >>> home.is_absolute()
    True
    >>> p0.relative_to(home)
    Path('prj/pyformex/pyformex/gui/menus')
    >>> p1 = Path(p0)
    >>> p1
    Path('pyformex/gui/menus')
    >>> p1 == p0
    True
    >>> id(p1) == id(p0)
    True
    >>> f1 = home / '.config' / 'pyformex' / 'pyformex.conf'
    >>> f1
    Path('/home/benedict/.config/pyformex/pyformex.conf')
    >>> home.joinpath('.config', 'pyformex', 'pyformex.conf') == f1
    True
    >>> f1.parent
    Path('/home/benedict/.config/pyformex')
    >>> f1.name
    'pyformex.conf'
    >>> f1.stem
    'pyformex'
    >>> f1.suffix
    '.conf'
    >>> Path('AA.BB').suffix
    '.BB'
    >>> Path('AA.BB').lsuffix
    '.bb'
    >>> Path('AA.BB').ftype
    'bb'
    >>> Path('aa...').stem
    'aa...'
    >>> Path('aa...').suffix
    ''
    >>> f1 = Path('data/testrun.inp')
    >>> f1.with_name('testimg.png')
    Path('data/testimg.png')
    >>> f1.with_suffix('.cfg')
    Path('data/testrun.cfg')
    >>> f1.with_suffix('_bis.inp')
    Path('data/testrun_bis.inp')
    >>> p2 = Path('~').expanduser()
    >>> p2
    Path('/home/benedict')
    >>> home.samefile(p2)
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
        if len(args) == 1 and isinstance(args[0],Path):
            return args[0]
        return str.__new__(self,os.path.normpath(os.path.join(*args)))

    def exists(self):
        return os.path.exists(self)

    def is_dir(self):
        return os.path.isdir(self)

    def is_file(self):
        return os.path.isfile(self)

    def is_symlink(self):
        return os.path.islink(self)

    def is_badlink(self):
        return os.path.islink(self) and not os.path.exists(self.real())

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
    def lsuffix(self):
        return self.suffix.lower()

    @property
    def ftype(self):
        return self.suffix.lower().lstrip('.')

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

    def real(self):
        return Path(os.path.realpath(self))

    def as_uri(self):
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

    def unlink(self):
        os.unlink(self)

    def remove(self):
        """Like unlink, but silently ignores non-existing"""
        if self.exists():
            self.unlink()

    def removeTree(self,top=True):
        shutil.rmtree(self)
        if not top:
            self.mkdir(exist_ok=True)

    def open(self,mode='r', buffering=-1):
        return open(self,mode,buffering)

    def touch(self):
        self.open('a').close()

    def stat(self):
        return os.stat(self)

    def mtime(self):
        """Return the (UNIX) time of last change"""
        return self.stat().st_mtime

    def size(self):
        """Return the size in bytes"""
        return self.stat().st_size


    def read_text(self):
        with self.open('r') as f:
            text = f.read()
        return text

    def write_text(self,text):
        with self.open('w') as f:
            f.write(text)
        return self.size()

    def glob(self,pattern):
        import glob
        return [Path(i) for i in glob.glob(os.path.join(self,pattern))]

    def walk(self):
        return os.walk(self)

    if PY2:
        def scandir(self):
            """Returns all entries intermixed"""
            return next(os.walk(self))[1:]

        def dir(self):
            """Returns dirs + files"""
            dirs, files = self.scandir()
            return sorted(dirs+files)

        def dirs(self):
            return sorted(next(os.walk(self))[1])

        def files(self):
            return sorted(next(os.walk(self))[2])

    else:
        def scandir(self):
            return sorted(os.scandir(self))

        def dirs(self):
            """List the subdirectories in a directory path.

            Returns
            -------
            list of str
                A list of the names of all directory type entries in the
                Path. If the Path is not a directory or not accessible,
                an exception is raised.
            """
            return sorted([i.name for i in os.scandir(self) if i.is_dir()])

        def files(self):
            """List the files in a directory path.

            Returns
            -------
            list of str
                A list of the names of all file type entries in the
                Path. If the Path is not a directory or not accessible,
                an exception is raised.
            """
            return sorted([i.name for i in os.scandir(self) if i.is_file()])

        def symlinks(self):
            return sorted([i.name for i in os.scandir(self) if i.is_symlink()])


    def symlink(self,dst):
        os.symlink(self,dst)
        return Path(dst)

    def move(self,dst):
        os.replace(self,dst)
        return Path(dst)

    replace = move
    rename = move

    def copy(self,dst):
         return Path(shutil.copy(self,dst))


    def scandir(self):
        return os.scandir(self)

    def listTree(self,listdirs=False,topdown=True,sorted=False,excludedirs=[],
                 excludefiles=[],includedirs=[],includefiles=[],symlinks=True):
        """List recursively all files matching some patterns.

        This scans a directory tree for all files matching some name patterns.

        Parameters
        ----------
        listdirs: bool
            If True, matching directories are listed as well. The default
            is to only list files.
        topdown: bool
            If True (default) the directories are scanned top down, and files
            are listed in that order.
        sorted: bool
            If True, directories on the same level and files within a
            directory, will be sorted. The default is to treat items on the
            same level in an undefined order.
        excludedirs: :term:`re` or list of re's
            Regular expression(s) for dirnames to exclude from the tree scan.
        excludefiles: :term:`re`
            Regular expression(s) for filenames to exclude from the file list.
        includedirs: :term:`re` or list of re's, optional
            Regular expression(s) for dirnames to include in the tree scan.
        includefiles: :term:`re`
            Regular expression(s) for filenames to include in the file list.
        symlinks: bool
            If True, symlinks are included in the listed results. If False,
            symlinks are removed.

        Returns
        -------
        list of str
            The list of all existing file names (and possibly directory names)
            under the Path that satisfy the provided patterns. An exception
            is raised if the Path is not an existing directory.

        Notes
        -----
        If neither exclude nor include patterns are provided,
        all subdirectories are scanned and all files are reported.
        If only exclude patterns are provided, all directories and files
        except those matching any of the exclude patterns.
        If only include patterns are provided, only those matching at least
        on of the patterns are included.
        If both exclude and include patterns are provided, items are only
        listed if they match at least one of the include patterns but none
        of the exclude patterns

        The use of ``excludedirs`` and/or ``includedirs`` forces top down
        handling.

        """
        force_list = lambda s: (s,) if isinstance(s,(str,unicode,bytes)) else s
        excludedirs = force_list(excludedirs)
        includedirs = force_list(includedirs)
        excludefiles = force_list(excludefiles)
        includefiles = force_list(includefiles)
        filelist = []
        if excludedirs or includedirs:
            topdown = True
        for root, dirs, files in os.walk(self, topdown=topdown):
            if sorted:
                dirs.sort()
                files.sort()
            if excludedirs:
                remove = [ d for d in dirs if matchAny(excludedirs, d) ]
                for d in remove:
                    dirs.remove(d)
            if includedirs:
                remove = [ d for d in dirs if not matchAny(includedirs, d) ]
                for d in remove:
                    dirs.remove(d)
            if listdirs and topdown:
                filelist.append(root)
            if excludefiles:
                files = [ f for f in files if not matchAny(excludefiles, f) ]
            if includefiles:
                files = [ f for f in files if matchAny(includefiles, f) ]
            filelist.extend([ root/f for f in files])
            if listdirs and not topdown:
                filelist.append(root)
        if not symlinks:
            filelist = [ f for f in filelist if not os.path.islink(f) ]
        return filelist


    def filetype(self, compressed=['.gz', '.bz2']):
        """Return a normalized file type based on the filename suffix.

        The returned suffix is in most cases the part of the filename starting
        at the last dot. However, if the thus obtained suffix is one of the
        specified compressed types (default: .gz or .bz2) and the file contains
        another dot that is not at the start of the filename, the returned suffix
        starts at the penultimate dot.
        This allows for transparent handling of compressed files.

        Parameters
        ----------
        compressed: list of str
            List of suffixes that are considered compressed file types.

        Returns
        -------
        str
            The filetype. This is the file suffix converted to lower case
            and without the leading dot. If the suffix is included in
            ``compressed``, the returned suffix also includes the preceding
            suffix part, if any.

        See Also
        --------
        ftype: the file type without accounting for compressed types


        Examples
        --------
        >>> Path('pyformex').filetype()
        ''
        >>> Path('pyformex.pgf').filetype()
        'pgf'
        >>> Path('pyformex.pgf.gz').filetype()
        'pgf.gz'
        >>> Path('pyformex.gz').filetype()
        'gz'
        >>> Path('abcd/pyformex.GZ').filetype()
        'gz'
        """
        ext = self.lsuffix
        if ext in compressed:
            ext1 = Path(self.stem).lsuffix
            if ext1:
                ext = ext1+ext
        return ext.lstrip('.')


    def ftype_compr(self, compressed=['.gz', '.bz2']):
        """
        Examples
        --------
        >>> Path('pyformex').ftype_compr()
        ('', '')
        >>> Path('pyformex.pgf').ftype_compr()
        ('pgf', '')
        >>> Path('pyformex.pgf.gz').ftype_compr()
        ('pgf', 'gz')
        >>> Path('pyformex.gz').ftype_compr()
        ('gz', '')
        """
        ftype = self.filetype(compressed)
        i = ftype.find('.')
        if i >= 0:
            return ftype[:i], ftype[i+1:]
        else:
            return ftype, ''

    @classmethod
    def cwd(clas):
        return Path(os.getcwd())

    @classmethod
    def home(clas):
        return Path(os.environ['HOME'])

    @classmethod
    def tempdir(suffix=None, prefix=None, dir=None):
        return tempfile.mkdtemp(suffix, prefix, dir)


# os.stat() 	Path.owner(), Path.group()
# os.chmod() 	Path.chmod()


def matchMany(regexps, target):
    """Return multiple regular expression matches of the same target string."""
    return [re.match(r, target) for r in regexps]


def matchCount(regexps, target):
    """Return the number of matches of target to  regexps."""
    return len([_f for _f in matchMany(regexps, target) if _f])


def matchAny(regexps, target):
    """Check whether target matches any of the regular expressions."""
    return matchCount(regexps, target) > 0


def matchNone(regexps, target):
    """Check whether target matches none of the regular expressions."""
    return matchCount(regexps, target) == 0


def matchAll(regexps, target):
    """Check whether targets matches all of the regular expressions."""
    return matchCount(regexps, target) == len(regexps)



if __name__ == "__main__":

    import doctest
    doctest.testmod()
