..

pyFormex v4 goals
-----------------
pyFormex version 4 will have some important design changes:

- All the basic and important non-GUI definitions will be imported in the
  pyformex namespace. That namespace will be cleaned from any locally
  needed definitions.
- All the basic and important GUI definitions will also be imported in the
  pyformex namespace (if the GUI is loaded).
- All the important pyformex subpackages/modules will be imported in pyformex.

The aim is to have a cleaner user environment in the style of NumPy. Then
the user can do::

  import pyformex as pf

and access everything from there.



pyFormex v4 is in the make
--------------------------

Development of pyFormex v4 has already started. We use a new major version
because the changes will be important. These are the basic ideas we will build
around:

- Avoid all '*' imports. This will avoid name clashes abd allow to use
  tools to check application code for forgotten or unused imports and
  unused variables. For user applications it means no longer use
  ``from pyformex.script import *`` or ``from pyformex.gui.draw import *``.
- Avoid the need for lots of imports to get to all the important user
  oriented functionality. Therefore, all the important core definitions
  will be imported in the pyformex module and all important GUI definitions
  will be in pf.gui. Thus, most everything will we accessible by doing
  ``import pyformex as pf``. Clearly, we are following the NumPy style here,
  where everything is got with ``import numpy as np``. Henceforth we will
  use the prefered alias ``pf`` for the pyformex module.
- All user oriented core modules are imported into ``pf``. Moreover, all the
  important definitions from these modules are also directly imported in ``pf``.
  Thus, ``pf.mesh`` is the ``pyformex.mesh`` module and ``pf.Mesh`` is short
  for the ``pyformex.mesh.Mesh`` class. Other functions in that module,
  like rectangleWithHole, require the full form ``pf.mesh.rectangleWithHole``,
  but are still accessible without importing anything.
- The core module defines what is imported in ``pf``, and the gui.guicore module
  defines what is additionally imported in ``pf`` when the GUI is loaded.
- Define a stable public API. This is to ensure stability of the pyFormex
  platform for the long term. Changes to the public API will then be limited,
  announced and gradual, with clear upgrade paths. To make clear what is public
  API and what is implementation detail, some conventions will be set later.
  For now, we define public API as:

  - names that do not contain an underscore,
  - names that are in the __all__ attribute of a module

Other changes
-------------
Project
.......
- decoupled the concept Project from a saved project file. Allows for an
  increased use and importance of the Project class
- preferential Project save format is now .pzf, though .pyf will continue
  to be supported. (Actually, objects that have no own .pzf format are saved
  in .pyf format inside the .pzf container.
- a Project manager has been added to interactively manage and view the
  contents of a project. There is a lot of room for additional functionality.
- since saving Geometry is also preferentially done in .pzf format, the
  Project manager can directly be used to manage Geometry as well


Progress
--------
In order to achieve the above goals, we have to shuffle around and change a lot
of code, avoiding circular imports. The changes are huge, and are done in a
separate branch 'p4' of the repository. The most difficult part (startup) has
already been realized. Now it is mainly sieving through the many modules what
will come into the core and changing or removing the many legacy imports.

Upgrade path
------------
Migation from pyFormex 3.5 to pyFormex 4 will be made as easy as possible.
Changes to the functionality are limited. And a high level of backward
compatibility can be obtained by importing everything from ``pf``.
We may consider a mock pyformex.gui.draw module to achieve just that.
So the user would have the choice if and when he removes the legacy
``pyformex.gui.draw`` module from his code.

How can users help
------------------
The changes have such a profound influence on all of the code, that it is
better to leave the task to a single person. But where all users can help
is in

- make suggestions for defining or suggesting which definitions should become core or guicore,
and which definitions should become public API.
-

.. End
