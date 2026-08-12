class ElectroAssistError(Exception):
    """Base exception for expected ElectroAssist errors."""


class ValidationError(ElectroAssistError):
    """Raised when user input is invalid."""