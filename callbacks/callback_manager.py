## 
# @file callback_manager.py
# @brief Callback manager:
# Class that manages the Dash callbacks
# 
# The class CallBackManager is defined externally to the application app.py script so the code can be modularised. 
# It has two methods: .callback() to be used as the Dash callback and .attach_to_app() to add the callback to the app. 
# Callbacks can then be defined in separate files and incorporated in the layout 
# using the .attach_to_app() method.
#
# @section callback_dependencies Libraries/Modules
# @subsection callback_py_imports Python imports
# - dataclasses
# - typing
# @subsection callback_dash_imports Plotly dash imports
# - dash.dependencies 
#
# @section callback_class Callback base class
# @subsection callback_base_class Callback base class 
# Base class for callback, created using Python 3 dataclass decorator
# that assigns basic functionality to the class. The Callback class mimics 
# the Dash @app.callback decorator, so it imports the Input/Output/State
# functionality from dash.dependencies.
# @subsection callback_manager_class Callback manager class
# CallbackManager allows a Callback object to be assigned to the class.
# A CallbackManager instance has all the functionality of the dash 
# decorator, plus a member function to attach all the callbacks call to the 
# final app. Once defined, the CallbackManager has the same syntax of the dash 
# decorator so that @CallbackManager.callback is equivalent to @app.callback. 
# The defined callbacks are not members of the app object. Instead, all the 
# callbacks need to be added to the app using the CallbackManager.attach_to_app(app).
# Inside each callbacks python script:
# 1. Import the callbacks_manager class CallbackManger:
# <pre>from callbacks.callbacks_manager import CallbackManager</pre>
# 2. Define the manager for specific callbacks (it can be given any name): 
# <pre>callback_manager = CallbackManager()</pre>
# 3. Define callbacks, e.g.:
# <pre>
# @callback_manager.callback(
#     Output(..), Input(id, 'value'), 
#     prevent_initial_call=True)
# def function(val):
#     ... 
# </pre>
#
# @section callback_author Author(s)
# - Magda Guglielmo (IMT, Eveleigh) <magda.guglielmo@csiro.au>
# - Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Based on: <a href="https://stackoverflow.com/questions/62102453/how-to-define-callbacks-in-separate-files-plotly-dash"> Source Code Reference </a> 
# - Date: 16/08/2021
# - Last updated by: Louise Ord
# - Last update date: 24/02/2024
#
# Copyright (c) 2024 CSIRO

# -------------------------------------------
# 1. Libraries/Modules
# -------------------------------------------

# 1.1. Python standard libraries -----------------------
import logging
from dataclasses import dataclass, field
from typing import Callable, List, Union

# 1.2. Plotly dash imports -------------------
from dash.dependencies import handle_callback_args
from dash.dependencies import Input, Output, State

log = logging.getLogger(__name__)
# -------------------------------------------
# 2. Callback manager classes
# -------------------------------------------

# 2.1. Callback class -----------------------
# Callack class that allows to create module for callback functions
@dataclass
class Callback:
    """! Callback
    Defines the basic class used by Callback Manager. It mimics the dash.Dash() callback decorator
    """
    func: Callable
    outputs: Union[Output, List[Output]]
    inputs: Union[Input, List[Input]]
    states: Union[State, List[State]] = field(default_factory=list)
    kwargs: dict = field(default_factory=lambda: {"prevent_initial_call": False})

# 2.2. Callback manager class ---------------
class CallbackManager:
    """! CallbackManager
    Allows a Callback object to be assigned to the base Callback class.
    """
    def __init__(self):
        """! CallbackManager class initialiser
        @return An instance of the CallbackManager class
        """
        self._callbacks = []

    def callback(self, *args, **kwargs):
        """! Handler of callback arguments.
        Splits args into outputs, inputs and states
        Input: *args Callback Input/Output/State parameters
               *kwargs Callback kwargs e.g prevent_initial_call 
        Output: output: dash.dependencies-like output
                inputs: dash.dependencies-like input
                state:  dash.dependencies-like input
                prevent_initial_call: options for preventing initial call
        """
        output, inputs, state, prevent_initial_call = handle_callback_args(
            args, kwargs
        )

        def wrapper(func):
            """! Append callbacks function to callback object.
            Input: function of the callbacks
            Ouput: List of all callbacks functions 
            """
            self._callbacks.append(Callback(func,
                                            output,
                                            inputs,
                                            state,
                                            {"prevent_initial_callback": prevent_initial_call}))

        return wrapper

    def attach_to_app(self, app):
        """! Attach all callbacks function to the app
        Input: app dash.Dash() object
        Output: None
        """
        for callback in self._callbacks:
            app.callback(
                callback.outputs, callback.inputs, callback.states, **callback.kwargs
            )(callback.func)