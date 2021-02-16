
class ValidationError(Exception):
    """Exception raised for input fields that do not have an acceptabel value.

    Parameters
    ----------
    msg: str
        The error message
    """
    def __init__(self, msg):
        Exception.__init__(self,msg)
