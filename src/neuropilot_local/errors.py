"""Expected errors presented by the CLI without a traceback."""


class NeuroPilotError(Exception):
    """Invalid input or unsuccessful local operation."""


class ValidationError(NeuroPilotError):
    """Input does not satisfy the supported schema."""
