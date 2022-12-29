#
##
##  SPDX-FileCopyrightText: © 2007-2022 Benedict Verhegghe <bverheg@gmail.com>
##  SPDX-License-Identifier: GPL-3.0-or-later
##
##  This file is part of pyFormex 3.2  (Wed Nov  9 17:44:14 CET 2022)
##  pyFormex is a tool for generating, manipulating and transforming 3D
##  geometrical models by sequences of mathematical operations.
##  Home page: https://pyformex.org
##  Project page: https://savannah.nongnu.org/projects/pyformex/
##  Development: https://gitlab.com/bverheg/pyformex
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
"""Interactive Python console for pyFormex.

Provides a Python interpreter in an embedded Qt widget.
"""
import sys
import code
import re

if 'pyformex' in sys.modules:
    from pyformex.gui import QtCore, QtGui, QtWidgets, Signal, Slot
else:
    try:
        from PySide2 import QtCore, QtGui, QtWidgets
        from PySide2.QtCore import Signal, Slot
    except ModuleNotFoundError:
        try:
            from PyQt5 import QtCore, QtGui, QtWidgets
            from PyQt5.QtCore import pyqtSignal as Signal
            from PyQt5.QtCore import pyqtSlot as Slot
        except ModuleNotFoundError:
            print("You need PySide2 or PyQt5 to run this")


# text colors
COLOR_DEFAULT = None
COLOR_INPUT = 'blue'     # command input
COLOR_OUTPUT = 'black'   # result output
COLOR_ERROR = 'red'      # error messages
# text prompts
PROMPT_1 = '>>> '    # single line prompt
PROMPT_2 = '... '    # continuation line prompt
PROMPT_RE = re.compile('^[>\.]+ ')

MOD_NO = QtCore.Qt.NoModifier
MOD_SHIFT = QtCore.Qt.ShiftModifier
MOD_CTRL = QtCore.Qt.ControlModifier

KEY_RETURN = QtCore.Qt.Key_Return
KEY_TAB = QtCore.Qt.Key_Tab
KEY_UP = QtCore.Qt.Key_Up
KEY_DOWN = QtCore.Qt.Key_Down
KEY_HOME = QtCore.Qt.Key_Home
KEY_END = QtCore.Qt.Key_End

class LineEdit(QtWidgets.QLineEdit):
    """Input area with a history buffer for recalling previous lines.

    Special Keys
    ------------
    LEFT: go left
    RIGHT: go right
    CTRL-LEFT: go to beginning of line
    CTRL-END: go to end of line
    UP: go up in history
    DOWN: go down in history
    CTRL-UP: go to first line in history
    CTRl-DOWN: go to last line in history
    TAB: insert 4 spaces
    RETURN: move input to output and execute is statement complete
    CTRL-?: prints the history
    """
    newline = Signal(str)  # Signal when return key pressed

    def __init__(self, history=100):
        super().__init__()
        self.historymax = history
        self.clearhistory()

    def clearhistory(self):
        """Clear history buffer"""
        self.historyindex = None
        self.historylist = []

    def event(self, ev):
        """Event handler: handles special keys."""
        if ev.type() == QtCore.QEvent.KeyPress:
            if ev.key() == KEY_TAB:
                self.insert('    ')
                return True

            elif ev.key() == KEY_UP:
                if ev.modifiers() == MOD_NO:
                    if self.historyindex is None:
                        index = len(self.historylist) - 1
                    else:
                        index = self.historyindex - 1
                    if index >= 0:
                        self.recall(index)
                elif ev.modifiers() == MOD_CTRL:
                    self.recall(0)
                return True

            elif ev.key() == KEY_DOWN:
                if ev.modifiers() == MOD_NO:
                    if self.historyindex is not None:
                        self.recall(self.historyindex + 1)
                elif ev.modifiers() == MOD_CTRL:
                    self.recall(len(self.historylist) - 1)
                return True

            elif ev.key() == KEY_RETURN:
                self.returnkey()
                return True

            elif ev.key() == ord('?') and ev.modifiers() & MOD_CTRL:
                self.printhistory()
                return True

        return super().event(ev)  # pass on

    def returnkey(self):
        """Handle return key. Record line and emit newline signal"""
        text = self.text().rstrip()
        self.record(text)
        self.newline.emit(text)
        self.setText('')

    def recall(self, index):
        """Select a line from the history list"""
        if index < 0:
            pass
        elif index < len(self.historylist):
            self.setText(self.historylist[index])
            self.historyindex = index
        else:
            self.setText('')
            self.historyindex = None

    def record(self, line):
        """Add line to history buffer"""
        if self.historymax > 100:
            while len(self.historylist) >= self.historymax:
                self.historylist.pop(0)
        self.historylist.append(line)
        self.historyindex = None

    def printhistory(self):
        """Print the history to stdout"""
        print("History:")
        for i, line in enumerate(self.historylist):
            c = '*' if i == self.historyindex else ' '
            print(f"{i:4}:{c} {line}")

    def savehistory(self, filename):
        """Save the history to file"""
        with open(filename, 'w') as fil:
            for line in self.historylist:
                fil.write(line+'\n')

# TODO: when using UP to get line back from history, and line was not saved yet,
#       first save it, maybe in a special buffer.
# TODO: add a method setcolor



def help(obj=None):
    print(obj.__doc__)


class PyConsole(QtWidgets.QWidget):
    """An interactive Python console in a Qt widget.

    PyConsole is an Qt5 widget exposing an interactive Python console.
    It was created for the pyFormex GUI, but can be run standalone too
    and works with either PyQt5 or PySide2.

    It combines a read-only output area and a one line input line that
    copies its commands to the output area and executes them.
    Features:

    - accepts multiline statements
    - accepts continuation lines (\)
    - keeps a command history with recall recall and save
    - colored output
    - built-in help function
    - can be executed as a standalone program (see Notes)
    - easy to add more functionality

    Parameters
    ----------
    parent: QWidget
        If provided, the PyConsole will be made a child of that widget.
    context: :class:`InteractiveInterpreter | dict
        The context where the source will be executed. If an interpreter,
        it is used as is. If a dict, a new interpreter will be created with
        the specified dict as its locals.
    history: int
        Maximum number of lines in the history buffer. If 0, the history
        buffer is unlimited.
    blockcount: int
        Maximum number of lines in the output buffer. If 0, the output
        buffer is unlimited.
    fontname: str
        Name of the font to be used. It better be a monospace font!
    fontsize: int
        The font size

    Notes
    -----
    To run the console as a standalone program, use the following command::

        python3 console.py

    You can specify the window geometry in X11 style::

        python console.py --qwindowgeometry 800x600-0+0

    This will create a window of 800 by 600 pixels in the upper right corner.
    """
    def __init__(self, parent=None, context=dict(),
                 history=0, blockcount=0,
                 font="DejaVu Sans Mono", fontsize=10):
        super().__init__(parent=parent)
        self.setcontext(context)
        self.buffer = []
        self.errorproxy = ConsoleErrorProxy(self)

        self.content = QtWidgets.QGridLayout(self)
        self.content.setContentsMargins(0, 0, 0, 0)
        self.content.setSpacing(0)

        # Display for output and stderr
        self.outdisplay = QtWidgets.QPlainTextEdit(self)
        self.outdisplay.setMaximumBlockCount(blockcount)
        self.outdisplay.setReadOnly(True)
        self.content.addWidget(self.outdisplay, 0, 0, 1, 2)

        # Display input prompt left of input edit
        self.promptdisp = QtWidgets.QLineEdit(self)
        self.promptdisp.setReadOnly(True)
        self.promptdisp.setFixedWidth(50)
        self.promptdisp.setFrame(False)
        self.content.addWidget(self.promptdisp, 1, 0)

        # Enter commands here
        self.lineedit = LineEdit(history=history)
        self.lineedit.newline.connect(self.push)
        self.lineedit.setFrame(False)
        self.content.addWidget(self.lineedit, 1, 1)
        self.setfont(QtGui.QFont(font, fontsize))
        self.setprompt(PROMPT_1)

    def setcontext(self, context):
        """Set context for interpreter"""
        if isinstance(context, code.InteractiveInterpreter):
            self.interpreter = context
        else:
            self.interpreter = code.InteractiveInterpreter(context)
        self.interpreter.locals['help'] = help

    def resetbuffer(self):
        """Reset the input buffer."""
        self.buffer = []

    def setprompt(self, text: str):
        self.prompt = text
        self.promptdisp.setText(text)

    def clear(self):
        self.outdisplay.clear()

    def clearall(self):
        self.lineedit.clearhistory()
        self.outdisplay.clear()

    def save(self, filename, contents='a'):
        """Save the contents of the board to a file

        contents: str
            One of'all', 'commands', 'output'. First character suffices.
        """
        txt = self.outdisplay.toPlainText()
        contents = contents[:1]
        if contents == 'c':
            self.lineedit.savehistory(filename)
            return
        if contents == 'o':
            txt = '\n'.join([line for line in txt.split('\n') if not
                   (line.startswith(PROMPT_1) or line.startswith(PROMPT_2))])
        with open(filename, 'w') as fil:
            fil.write(txt)
            fil.write('\n')

    def push(self, line: str):
        """Execute entered command.  Command may span multiple lines"""
        # if line == 'help()':     # DISABLE DANGEROUS COMMAND: HANGS
        #     self.errorwrite("help() without argument is not accepted")
        # elif line.startswith('!'):
        #     try:
        #         index = int(line[1:])
        #         self.lineedit.recall(index)
        #     except:
        #         self.lineedit.printhistory()
        # else:
        lines = line.split('\n')
        for line in lines:
            m = PROMPT_RE.match(line)
            if m:
                line = line[m.end():]
            self.writecolor(self.prompt + line, COLOR_INPUT)
            self.setprompt(PROMPT_2)
            self.buffer.append(line)
        # Built a command string from lines in the buffer
        source = "\n".join(self.buffer)
        more = self.interpreter.runsource(source, '<PyConsole>')
        if not more:
            self.setprompt(PROMPT_1)
            self.resetbuffer()

    def setfont(self, font: QtGui.QFont):
        """Set font for input and display widgets.  Should be monospaced"""
        self.outdisplay.setFont(font)
        self.promptdisp.setFont(font)
        self.lineedit.setFont(font)

    def write(self, line, color=None):
        """Capture stdout and display in outdisplay"""
        if len(line) != 1 or ord(line[0]) != 10:
            if color is None:
                color = COLOR_OUTPUT
            self.writecolor(line.rstrip(), color)

    def errorwrite(self, line: str):
        """Capture stderr and display in outdisplay"""
        self.writecolor(line, COLOR_ERROR)

    def writecolor(self, line, color=None):
        """Color can be anything accepted by QColor"""
        if color:
            fmt = self.outdisplay.currentCharFormat()
            fmt.setForeground(QtGui.QBrush(QtGui.QColor(color)))
            self.outdisplay.setCurrentCharFormat(fmt)
        self.outdisplay.appendPlainText(line.rstrip())
        self.movetoend()

    def movetoend(self):
        """Move the output cirsor to the end."""
        cursor = self.outdisplay.textCursor()
        cursor.movePosition(QtGui.QTextCursor.End)
        self.outdisplay.setTextCursor(cursor)
        self.outdisplay.ensureCursorVisible()


class ConsoleErrorProxy:
    def __init__(self, console):
        self.console = console
    def write(self, s):
        self.console.errorwrite(s)


if __name__ == '__main__':
    from contextlib import redirect_stdout, redirect_stderr
    app = QtWidgets.QApplication(sys.argv)
    window = QtWidgets.QMainWindow()
    window.parent = app
    if '--qwindowgeometry' not in sys.argv[1:]:
        window.move(600,0)
        window.resize(800, 600)
    window.setWindowTitle('Python Console')
    centralWidget = QtWidgets.QWidget(window)
    layout = QtWidgets.QGridLayout(centralWidget)
    console = PyConsole(context=locals())  # locals makes this fun!
    layout.addWidget(console, 0, 0, 1, 1)
    window.setCentralWidget(centralWidget)

    # Redirect stdout and stderr to console
    window.show()
    console.lineedit.setFocus()
    console.writecolor("** Welcome to the Python Console **", 'red')
    with redirect_stdout(console), redirect_stderr(console.errorproxy):
        sys.exit(app.exec_())

# End
