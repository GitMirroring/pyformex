#
##
##  This file is part of pyFormex 2.5  (Wed Mar 24 20:37:37 CET 2021)
##  pyFormex is a tool for generating, manipulating and transforming 3D
##  geometrical models by sequences of mathematical operations.
##  Home page: http://pyformex.org
##  Project page:  http://savannah.nongnu.org/projects/pyformex/
##  Copyright 2004-2021 (C) Benedict Verhegghe (bverheg@gmail.com)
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

"""Timer class.

"""
import time

class Timer():
    """A class for measuring elapsed time.

    The Timer class is a conventient way to measure and report the elapsed
    time during some processing. It uses Python's :func:`time.perf_counter,
    providing the highest resolution available.

    The class can be used as a context manager, with automatic reporting
    of the elapsed time. Multiple timers can be created, with a name tag
    to distinguish the readings.

    The Timer value is a floating point value giving a number of seconds
    elapsed since some undefined reference point. By default this is the
    moment of creation of the Timer, but a starting point can be set.

    Parameters
    ----------
    tag: str
        A label identifying the timer. It can be printed out together with
        the Timer value.
    start: float, optional
        The starting time of the Timer. If provided, it is normally a value
        obtained from another Timer instance or from :func:`time.perf_counter`.
        If not provided, the time of the initialization of the Timer is used.

    Examples
    --------
    >>> import time
    >>> t = Timer()
    >>> time.sleep(1.225)
    >>> t.read()
    1.22...

    Note that the precise result will be slightly larger than the input
    sleep time. Hence the ellipses.

    >>> print(t.report())
    Timer: 1.22... sec.
    >>> t.read(dec=2)
    1.23

    >>> tim = Timer(tag="First")
    >>> time.sleep(0.13)
    >>> print(tim)
    First: 0.13... sec.
    >>> tim.reset(tag="Next")
    <pyformex.timer.Timer object at ...>
    >>> time.sleep(0.11)
    >>> print(tim)
    Next: 0.11... sec.

    The Timer can be used as a context manager, which will automatically
    report the time spent in the context:
    >>> with Timer(): pass
    Timer: ... sec.

    """

    def __init__(self, tag='Timer', start=None):
        """Create and reset the timer."""
        self.tag = str(tag)
        self.reset(tag=None, start=start)

    def __enter__(self):
        """Enter the context manager"""
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        """Exit the context manager

        This prints the Timer report.
        """
        print(self)

    def reset(self, tag=None, start=None):
        """(Re)Start the timer and optionally changes the tag.

        Parameters
        ----------
        tag: str, optional
            A label to override the current Timer tag.
        start: float, optional
            The new starting time of the Timer. Default is to use the
            time of the reset call.

        Returns
        -------
        Timer
            Returns self so that one can use the reset directly in a
            with statement. See examples.

        Examples
        --------
        >>> with Timer('First') as t: pass
        First: ... sec.
        >>> with t.reset('Second') as t: pass
        Second: ... sec.
        """
        if tag is not None:
            self.tag = str(tag)
        if isinstance(start, float):
            self.start = start
        else:
            self.start = time.perf_counter()
        return self

    def read(self, dec=6, reset=False):
        """Read the timer.

        Parameters
        ----------
        dec: int
            Number of decimals  to which the result will be rounded.
            The default (6) gives microsecond accuracy and is likely
            the maximum achievable, given the overhead in the calls.
        reset: bool, optional
            If True, the Timer is reset after reading, thus the next read
            will measure from this point.

        Returns
        -------
        float
            The elapsed time in seconds since the last reset or the creation
            of the Timer.
        """
        now = time.perf_counter()
        ret = now - self.start
        if reset:
            self.start = now
        if dec:
            ret = round(ret,dec)
        return ret

    def seconds(self, reset=False, rounded=False):
        """Deprecated, use :meth:`read` instead.

        Retained for compatibility with old code.

        Examples
        --------
        >>> t = Timer('Deprecated')
        >>> print(t.report())
        Deprecated: ... sec.
        """
        return self.read(dec=6 if rounded else None, reset=reset)

    def report(self, dec=6, reset=False):
        """Report the elapsed time in seconds since last reset.

        Reads the Timer and formats the results. The parameters
        dec and reset are passed to :meth:`read`.
        """
        seconds = self.read(dec=dec, reset=reset)
        return f"{self.tag}: {seconds} sec."

    def __str__(self):
        """Report the elapsed time in a standard format.

        This allows to just print the Timer instance, while it
        continues running. It is :meth:`report` with the default
        parameters.
        """
        return self.report()


# End
