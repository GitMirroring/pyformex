#
##
##  This file is part of pyFormex 1.0.6  (Tue Mar 19 11:06:48 CET 2019)
##  pyFormex is a tool for generating, manipulating and transforming 3D
##  geometrical models by sequences of mathematical operations.
##  Home page: http://pyformex.org
##  Project page:  http://savannah.nongnu.org/projects/pyformex/
##  Copyright 2004-2018 (C) Benedict Verhegghe (benedict.verhegghe@ugent.be)
##  Distributed under the GNU General Public License version 3 or later.
##
##  This program is free software: you can redistribute it and/or modify
##  it under the terms of the GNU General Public License as published by
##  the Free Software Foundation, either version 3 of the License, or
##  (at your option) any later version.
##
##  This program is distributed in the hope that it will be useful,
##  but WITHOUT ANY WARRANTY; without even the implied warranty of
##  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
##  GNU General Public License for more details.
##
##  You should have received a copy of the GNU General Public License
##  along with this program.  If not, see http://www.gnu.org/licenses/.
##

# This is the only pyFormex module that is imported by the main script,
# so this is the place to put startup code
"""pyFormex main module

This module contains the main function of pyFormex, which is run by the
startup script.
"""
from __future__ import absolute_import, division, print_function

import sys, os

import pyformex as pf
from pyformex import Path
from pyformex.config import Config
from pyformex import utils
from pyformex import software

# Note: none of the above import numpy

###########################  main  ################################

def filterWarnings():
    pf.debug("Current warning filters: %s" % pf.cfg['warnings/filters'], pf.DEBUG.WARNING)
    try:
        for w in pf.cfg['warnings/filters']:
            utils.filterWarning(*w)
    except:
        pf.debug("Error while processing warning filters: %s" % pf.cfg['warnings/filters'], pf.DEBUG.WARNING)


def printcfg(key):
    try:
        print("!! refcfg[%s] = %s" % (key, pf.refcfg[key]))
    except KeyError:
        pass
    print("!! cfg[%s] = %s" % (key, pf.cfg[key]))


def remove_pyFormex(pyformexdir, executable):
    """Remove the pyFormex installation."""
    if not executable.endswith('/pyformex'):
        print("The --remove option can only be executed from the pyformex command. Try: pyformex --remove.")
        return

    if pf.installtype == 'D':
        print("It looks like this version of pyFormex was installed from a distribution package. You should use your distribution's package tools to remove the pyFormex installation.")
        return

    if pf.installtype in 'SG':
        print("It looks like you are running pyFormex directly from a source tree at %s. I will not remove it. If you have enough privileges, you can just remove the whole source tree from the file system." % pyformexdir)
        return

    # If we get here, this is probably an install from tarball release

    # Remove the installation
    import glob
    #print("pyformexdir = %s" % pyformexdir)
    prefixdir = os.path.commonprefix(['/usr/local', pyformexdir])
    #print(pyformexdir, prefixdir)
    bindir = prefixdir / 'bin'
    egginfo = "%s-%s*.egg-info" % (pyformexdir, pf.__version__.replace('-a', '_a'))
    #print(egginfo)
    egginfo = glob.glob(egginfo)
    #print("egginfo = %s" % egginfo)
    script = bindir / 'pyformex'

    #
    # TEST FOR OTHER PYTHON VERSION
    if pf.PY2:
        this = '2'
        other = '3'
    if pf.PY3:
        this = '3'
        other = '2'
    cmd = '%s -%s --whereami' % (script,other)
    P = utils.system(cmd)
    if P.sta==0:
        out = P.out.split('\n')
        if out[0]==pf.fullVersion() and '(R)' in out[2]:
            # Also remove other?
            pass
        else:
            other = ''
    else:
        other = ''

    scripts = [ script ] + glob.glob(script+'-*')
    gtsexe = ['gtscoarsen', 'gtsinside', 'gtsrefine', 'gtsset', 'gtssmooth' ]
    scripts += [ bindir / g for g in gtsexe ]
    scripts = [ p for p in scripts if p.exists() ]
    datadir = prefixdir / 'share'
    #print("datadir = %s" % datadir)
    data = utils.prefixFiles(datadir / 'man/man1', [
        'pyformex.1', 'pyformex-dxfparser.1', 'pyformex-postabq.1',
        'gtscoarsen.1', 'gtsinside.1', 'gtsrefine.1', 'gtsset.1',
        'gtssmooth.1'])
    data += utils.prefixFiles(datadir, [
        'applications/pyformex.desktop',
        'pixmaps/pyformex-64x64.png',
        'pixmaps/pyformex.xpm',
        ])
    data = [ p for p in data if p.exists() ]
    other_files = scripts + egginfo + data
    #print(other_files)

    if other:
        print("""
############ NOTE!
I found a Python2 and a Python3 installation of %s
If you continue with the removal, I will only remove the Python%s version.
Afterwards, your Python%s version will still run. You can remove that
with the command 'pyformex -%s --remove'.
""" % (pf.fullVersion(),this,other,other))
        do_other = 'KEEP'
    else:
        do_other = 'REMOVE'

    print("""
############ BEWARE!
This procedure will:
- %s the complete Python%s pyFormex installation in %s,
- %s the pyFormex executable(s) (%s) in %s,
- %s some pyFormex data files (%s) in %s.

You should only use this on a pyFormex installed from a source .tar.gz release
with the command 'python(2/3) setup.py install'.
You need proper permissions to actually delete the files.
After succesful removal, you will not be able to run this pyFormex again,
unless you re-install it.
""" % (
    'REMOVE', this, pyformexdir,
    do_other, ', '.join([ p.name for p in scripts ]), bindir,
    do_other, ', '.join([ p.name for p in data ]), datadir
    ))

    s = pf.userInput("Are you sure you want to remove pyFormex? yes/NO: ")
    if s == 'yes':
        print("Removing pyformex tree: %s" % pyformexdir)
        utils.removeTree(pyformexdir)

        if other == '':
            print("Removing other files: %s" % other_files)
            for f in other_files:
                if f.exists():
                    print("Removing %s" % f)
                    try:
                        Path.unlink(f)
                    except:
                        print("Could not remove %s" % f)
                else:
                    print("No such file: %s" % f)

        print("\nBye, bye! I won't be back until you reinstall me!")
    elif s.startswith('y') or s.startswith('Y'):
        print("You need to type exactly 'yes' to remove me.")
    else:
        print("Thanks for letting me stay this time.")
    sys.exit()


def savePreferences():
    """Save the preferences.

    The name of the preferences file is determined at startup from
    the configuration files, and saved in ``pyformex.preffile``.
    If a local preferences file was read, it will be saved there.
    Otherwise, it will be saved as the user preferences, possibly
    creating that file.
    If ``pyformex.preffile`` is None, preferences are not saved.
    """
    pf.debug("savePreferences to: %s" % pf.preffile,pf.DEBUG.CONFIG)
    if pf.preffile is None:
        return

    # Create the user conf dir
    #try:
    pf.preffile.parent.mkdir(parents=True,exist_ok=True)
    #except:
    #    print("The path where your user preferences should be stored can not be created!\nPreferences are not saved!")
    #    return

#     print("""
# ############################
# ## Currently I can not save the preferences in the new format!
# ## After all, this is a development version ;)
# ###############################################################
# """)
#     return


    # Currently erroroneously processed, therefore not saved
    del pf.prefcfg['render/light0']
    del pf.prefcfg['render/light1']
    del pf.prefcfg['render/light2']
    del pf.prefcfg['render/light3']

    pf.debug("="*60, pf.DEBUG.CONFIG)
    pf.debug("!!!Saving config:\n%s" % pf.prefcfg, pf.DEBUG.CONFIG)

    try:
        pf.debug("Saving preferences to file %s" % pf.preffile, pf.DEBUG.CONFIG)
        pf.prefcfg.write(pf.preffile)
        res = "Saved"
    except:
        res = "Could not save"
        raise
    pf.debug("%s preferences to file %s" % (res, pf.preffile), pf.DEBUG.CONFIG)
    return res=="Saved"


def apply_config_changes(cfg):
    """Apply incompatible changes in the configuration

    cfg is the user configuration that is to be saved.
    """
    # Safety checks
    if not isinstance(cfg['warnings/filters'], list):
        cfg['warnings/filters'] = []

    # Adhoc changes
    if isinstance(cfg['gui/dynazoom'], str):
        cfg['gui/dynazoom'] = [ cfg['gui/dynazoom'], '' ]

    for i in range(8):
        t = "render/light%s"%i
        try:
            cfg[t] = dict(cfg[t])
        except:
            pass

    for d in [ 'scriptdirs', 'appdirs' ]:
        if d in cfg:
            scriptdirs = []
            for i in cfg[d]:
                if i[1] == '' or os.path.isdir(i[1]):
                    scriptdirs.append(tuple(i))
                elif i[0] == '' or os.path.isdir(i[0]):
                    scriptdirs.append((i[1], i[0]))
            cfg[d] = scriptdirs

    # Rename settings
    for old, new in [
        ('history', 'gui/scripthistory'),
        ('gui/history', 'gui/scripthistory'),
        ('raiseapploadexc', 'showapploaderrors'),
        ('webgl/xtkscript', 'webgl/script'),
        ]:
        if old in cfg:
            if new not in cfg:
                cfg[new] = cfg[old]
            del cfg[old]

    # Delete settings
    for key in [
        'input/timeout', 'filterwarnings',
        'render/ambient', 'render/diffuse', 'render/specular', 'render/emission',
        'render/material', 'canvas/propcolors', 'Save changes', 'canvas/bgmode',
        'canvas/bgcolor2', '_save_',
        ]:
        if key in cfg:
            print("DELETING CONFIG VARIABLE %s" % key)
            del cfg[key]


def run_pytest(modules):
    """Run the pytests for the specified pyFormex modules.

    Parameters:

    - `modules`: a list of pyFormex modules in Python notation,
      relative to the pyFormex package. If an empty list is supplied,
      all available pytests will be run.

    Test modules are stored under the path `pf.cfg['testdir']`, with the
    same hierarchy as the pyFormex source modules, and are named
    `test_MODULE.py`, where MODULE is the corresponding source module.

    """
    try:
        import pytest
    except:
        print("Can not import pytest")
        pass
    testpath = pf.cfg['testdir']
    print("TESTPATH={}".format(testpath))
    args = [ '--maxfail', '10' ]
    if not modules:
        pytest.main(args+[testpath])
    else:
        print("Running pytests for modules %s" % modules)
        for m in modules:
            path = m.split('.')
            path[-1] = 'test_' + path[-1] + '.py'
            path.insert(0,testpath)
            path = '/'.join(path)
            if os.path.exists(path):
                pytest.main(args+[path])
            else:
                print("No such test module: %s" % path)


def list_modules(pkgs=['all']):
    """Return the list of pure Python modules in a pyFormex subpackage.

    Parameters:

    - `pkgs`: a list of pyFormex subpackage names. The subpackage name is a
      subdirectory of the main pyformex package directory.
      Two special package names are recognized:

      - 'core': returns the modules in the top level pyFormex package
      - 'all': returns all pyFormex modules

      An empty list is interpreted as ['all'].
    """
    modules = []
    if pkgs==[]:
        pkgs = ['all']
    for subpkg in pkgs:
        modules.extend(utils.moduleList(subpkg))
    return modules


def doctest_module(module):
    """Run the doctests in a module's docstrings.

    module is a pyFormex module dotted path. The leading 'pyformex.'
    may be omitted.
    """
    import doctest
    import warnings
    # Note that a non-empty fromlist is needed to make the
    # __import__ function always return the imported module
    # even if a dotted path is specified
    if not module.startswith('pyformex.'):
        module = 'pyformex.' + module
    mod = __import__(module, fromlist=[None])

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return doctest.testmod(mod,optionflags=doctest.NORMALIZE_WHITESPACE)


def run_doctest(modules):
    """Run the doctests for the specified pyFormex modules.

    Doctests are tests embedded in the docstrings of the Python source.

    Parameters:

    - `modules`: a list of pyFormex modules in Python notation,
      relative to the pyFormex package. If an empty list is supplied,
      all doctests in all pyFormex modules will be run.

    To allow consistent output of floats independent of machine precision,
    numpy's floating point print precision is set to two decimals.
    """
    import numpy
    if utils.checkVersion('numpy','1.14') < 0:
        # does not have the legacy argument
        numpy.set_printoptions(precision=2,suppress=True)
    else:
        numpy.set_printoptions(precision=2,suppress=True,legacy='1.13')
    from pyformex import arraytools
    numpy.set_string_function(arraytools.array2str)
    if not modules:
        modules = ['all']
    for mod in modules:
        if mod in ['core','all'] or mod.endswith('.'):
            todo = utils.moduleList(mod.replace('.',''))
        else:
            todo = [ mod ]
        for m in todo:
            try:
                result = doctest_module(m)
            except Exception as e:
                result = "FAIL"
                pf.debug(e, pf.DEBUG.DOCTEST)

            print("Module {}: {}".format(m,result))


def run_docmodule(module):
    """Print autogenerated documentation for the module.

    module is a pyFormex module dotted path. The leading pyformex.
    may be omitted.
    """
    from . import py2rst
    return py2rst.do_module(module)


def migrateUserConfig():
    """Migrate the user preferences in $HOME/.config

    Conversion of old style has been abandoned.
    Currently this doesn't do anything.
    """
    pass


def loadUserConfig():
    """Load the pyFormex configuration

    Note: this function can be called to create a proper configuration
    when pyformex is imported in Python and not started by the
    pyFormex command.
    """
    # Set the config files
    if pf.options.nodefaultconfig:
        sysprefs = []
        userprefs = []
    else:
        sysprefs = [ pf.cfg['siteprefs'] ]
        userprefs = [ pf.cfg['userprefs'] ]
        if pf.cfg['localprefs'].exists():
            userprefs.append(pf.cfg['localprefs'])

    sysprefs = [ f for f in sysprefs if f.exists() ]
    userprefs = [ f for f in userprefs if f.exists() ]

    if pf.options.config:
        userprefs.append(Path(pf.options.config).expanduser())

    if len(userprefs) == 0:
        # We should always have a place to store the user preferences
        userprefs = [ pf.cfg['userprefs'] ]

    # Use last one to save preferences
    pf.debug("System Preference Files: %s" % sysprefs, pf.DEBUG.CONFIG)
    pf.debug("User Preference Files: %s" % userprefs, pf.DEBUG.CONFIG)
    pf.preffile = Path.resolve(userprefs.pop())

    # Read sysprefs as reference
    for f in sysprefs:
        pf.debug("Reading config file %s" % f, pf.DEBUG.CONFIG)
        pf.cfg.load(f)

    # Set this as reference config
    pf.refcfg = pf.cfg
    pf.debug("="*60, pf.DEBUG.CONFIG)
    pf.debug("RefConfig: %s" % pf.refcfg, pf.DEBUG.CONFIG)
    pf.cfg = Config(default=pf.refcfg)

    # Read userprefs as reference
    for f in userprefs:
        if f.exists():
            pf.debug("Reading config file %s" % f, pf.DEBUG.CONFIG)
            pf.cfg.load(f)
        else:
            pf.debug("Skip non-existing config file %s" % f, pf.DEBUG.CONFIG)
    if pf.preffile.exists():
        pf.debug("Reading config file %s" % pf.preffile, pf.DEBUG.CONFIG)
        pf.cfg.load(pf.preffile)
    else:
        # Create the config file
        pf.debug("Creating config file %s" % pf.preffile, pf.DEBUG.CONFIG)
        try:
            Path.mkdir(pf.preffile.parent,parents=True,exist_ok=True)
            print("Currently NOT creating the preffile!!")
            #pf.preffile.open('r').close()
        except:
            pf.startup_warnings += "Could not create the user configuration file '%s'.\nUser preferences will not be saved.\n" % pf.preffile
            pf.preffile = None

    # Set this as preferences config
    pf.prefcfg = pf.cfg
    pf.debug("="*60, pf.DEBUG.CONFIG)
    pf.debug("Config: %s" % pf.prefcfg, pf.DEBUG.CONFIG)
    pf.cfg = Config(default=pf.prefcfg)

    # Fix incompatible changes in configuration
    apply_config_changes(pf.prefcfg)


def showWhereIAm():
    """Show where pyFormex is installed"""
    print(pf.fullVersion())
    print("pyFormex executable: %s" % pf.executable)
    print("pyFormex installation (%s): %s " % (pf.installtype,pf.pyformexdir))
    print("Python sys.path: %s" % sys.path)


def processReportOptions():
    """Process the reporting options

    Returns True if at least one reporting option was found,
    otherwise False.
    """
    ret = False

    if pf.options.help:
        pf.print_help()
        sys.exit()

    if pf.options.docmodule is not None:
        pf.sphinx = True # Flag to pyformex_gts
        for a in pf.options.docmodule:
            run_docmodule(a)
        # This is an all_exclusive option !!
        # So we immediately return
        return True

    if pf.options.experimental:
        sys.path.insert(1,str(pf.pyformexdir / 'experimental'))
        showWhereIAm()

    if pf.options.whereami:
        showWhereIAm()
        ret = True

    if pf.options.detect:
        showWhereIAm()
        print("Detecting installed helper software")
        print(software.reportSoftware())
        ret = True

    if pf.options.listmodules is not None:
        print('\n'.join(list_modules(pf.options.listmodules)))
        ret = True

    if pf.options.debugitems:
        print(pf.debugItems())
        ret = True

    if pf.options.pytest is not None:
        run_pytest(pf.options.pytest)
        ret = True

    if pf.options.doctest is not None:
        run_doctest(pf.options.doctest)
        ret = True

    if pf.options.remove:
        showWhereIAm()
        remove_pyFormex(pf.pyformexdir, pf.executable)
        # After this option, we can not continue,
        # so this should be the last option processed
        ret = True

    return ret


def processReportOptions2():
    """Process the reporting options that depend on the user config

    Returns True if at least one reporting option was found,
    otherwise False.
    """
    if pf.options.search or pf.options.listfiles:
        args = pf.options.args
        extended = False
        if len(args) > 0:
            opts = [ a for a in args if a.startswith('-') ]
            args = [ a for a in args if not a in opts ]
            if '-a' in opts:
                opts.remove('-a')
                extended = True
        if pf.options.search:
            search = args.pop(0)
        if len(args) > 0:
            files = args
        else:
            files = utils.sourceFiles(relative=True, extended=extended)
        if pf.options.listfiles:
            print('\n'.join(files))
        else:
            if "'" in search:
                search.replace("'", "\'")
            print("SEARCH = [%s]" % search)
            cmd = 'grep %s "%s" %s' % (' '.join(opts), search, ''.join([" '%s'" % f for f in files]))
            os.system(cmd)
        return 1

    return 0


def activateWarningFilters():
    """Activate the warning filters

    """
    from pyformex import messages
    filterWarnings()

    def _format_warning(message,category,filename,lineno,line=None):
        """Replace the default warnings.formatwarning

        This allows the warnings being called using a simple mnemonic
        string. The full message is then found from the message module.
        """
        message = messages.getMessage(message)
        message = """..

pyFormex Warning
================
%s

`%s called from:` %s `line:` %s
""" % (message, category.__name__, filename, lineno)
        if line:
            message += "%s\n" % line
        return message

    import warnings
    if pf.cfg['warnings/deprec']:
        # activate DeprecationWarning (since 2.7 default is ignore)
        #warnings.simplefilter('default', DeprecationWarning)
        pass

    if pf.cfg['warnings/nice']:
        warnings.formatwarning = _format_warning


def processArguments(args):
    """Process the non-option arguments on the command line"""


    return res


###########################  app  ################################

def run(args=[]):
    """The pyFormex main function.

    After pyFormex launcher script has correctly set up the Python import
    paths, this function is executed. It is responsible for reading the
    configuration file(s), processing the command line options and starting
    the application.

    The basic configuration file is 'pyformexrc' located in the pyFormex
    main directory. It should always be present and be left unchanged.
    If you want to make changes, copy (parts of) this file to another location
    where you can change them. Then make sure pyFormex reads you modifications
    file. By default, pyFormex will try to read the following
    configuration files if they are present (and in this order)::

        default settings:     <pyformexdir>/pyformexrc   (always loaded)
        system-wide settings: /etc/pyformex.conf
        user settings:        <configdir>/pyformex/pyformex.conf
        local settings        $PWD/.pyformexrc

    Also, an extra config file can be specified in the command line, using
    the --config option. The system-wide and user settings can be skipped
    by using the --nodefaultconfig option.

    Config files are loaded in the above order. Settings always override
    those loaded from a previous file.

    When pyFormex exits, the preferences that were changed are written to the
    last read config file. Changed settings are those that differ from the
    settings obtained after loading all but the last config file.
    If none of the optional config files exists, a new user settings file
    will be created, and an error will occur if the <configdir> path is
    not writable.

    """
    # if pf.isString(args):
    #     args = args.split()

    ## Process special options which do not start pyFormex ##
    if processReportOptions():
        return

    ## Migrate the user configuration files ##
    migrateUserConfig()

    ## Load the user configuration ##
    loadUserConfig()

    ## Process special options which do not start pyFormex ##
    if processReportOptions2():
        return

    ## Process options that override the config ##

    if pf.options.bindings is not None:
        pf.cfg['gui/bindings'] = pf.options.bindings
    delattr(pf.options, 'bindings') # avoid abuse

    if pf.options.redirect is not None:
        pf.cfg['gui/redirect'] = pf.options.redirect
    delattr(pf.options, 'redirect') # avoid abuse

    utils.setSaneLocale()

    ## Check required modules ##
    software.checkModule('numpy', fatal=True)
    # minimal supported numpy version
    software.requireModule('numpy','1.10')


    # Initialize the libraries
    if pf.options.uselib is None:
        pf.options.uselib = pf.cfg['uselib']
    from pyformex import lib

    # TODO:
    # without this, we get a crash. Maybe config related?
    pf.cfg['gui/startup_warning'] = None

    ## Activate the warning filters
    activateWarningFilters()

    # Make sure pf.PF is a Project
    from pyformex.project import Project
    pf.PF = Project()

    # Set application paths
    pf.debug("Loading AppDirs", pf.DEBUG.INFO)
    from pyformex import apps
    apps.setAppDirs()

    # Start the GUI if needed
    # Importing the gui should be done after the config is set !!
    # Set default --nogui if first remaining argument is a pyformex script.
    args = pf.options.args
    if pf.options.gui is None:
        pf.options.gui = not (len(args) > 0 and utils.is_pyFormex(args[0]))
    if pf.options.gui:
        if pf.options.mesa:
            os.environ['LIBGL_ALWAYS_SOFTWARE'] = '1'
        from pyformex.gui import guimain
        pf.debug("GUI version", pf.DEBUG.INFO)
        res = guimain.startGUI(args)
        if res != 0:
            print("Could not start the pyFormex GUI: %s" % res)
            return res # EXIT

    # Display the startup warnings and messages
    if pf.startup_warnings:
        if pf.cfg['startup_warnings']:
            pf.warning(pf.startup_warnings)
        else:
            print("*** WARNING ***\n"+pf.startup_warnings+"****************\n")
    if pf.startup_messages:
        print(pf.startup_messages)

    if pf.options.debuglevel & pf.DEBUG.INFO:
        # NOTE: inside an if to avoid computing the report when not printed
        pf.debug(software.reportSoftware(), pf.DEBUG.INFO)

    #
    # Qt4 may have changed the locale.
    # Since a LC_NUMERIC setting other than C may cause lots of troubles
    # with reading and writing files (formats become incompatible!)
    # we put it back to a sane setting
    #
    utils.setSaneLocale()

    # Startup done
    pf.started = True
    print("pyFormex started from %s" % pf.executable)

    # Prepend the inline script
    if pf.options.script:
        args[0:0] = [ '-c', pf.options.script ]

    # Prepend the autorun script
    ar = pf.cfg['autorun']
    if ar and ar.exists():
        args[0:0] = [ ar ]

    # remaining args are interpreted as scripts/apps and their parameters
    res = 0
    if args:
        pf.debug("Remaining args: %s" % args, pf.DEBUG.INFO)
        from pyformex.script import processArgs
        res = processArgs(args)

        if res:
            if pf.options.gui:
                print("There was an error while executing a script")
            else:
                return res # EXIT

    else:
        pf.debug("stdin is a tty: %s" % sys.stdin.isatty(), pf.DEBUG.INFO)
        # Play script from stdin
        # Can we check for interactive session: stdin connected to terminal?
        #from script import playScript
        #playScript(sys.stdin)

    # after processing all args, and we have a gui, go into interactive mode
    if pf.options.gui and pf.app:
        res = guimain.runGUI()

        #Save the preferences that have changed
        if not savePreferences():
            print("!!! Preferences could not be saved !!!")

    # Exit
    return res


# End
