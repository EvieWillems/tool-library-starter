class MalformedReplyError(Exception):
    """The model answered, but not with anything we can use."""

def to_http_error(err):
    if isinstance(err, TimeoutError):
        return 504, "The assistant took too long to answer. Please try again."
    if str(err).startswith("LLM API error 429"):
        return 503, "The assistant is busy right now. Please wait a moment and try again."
    if isinstance(err, MalformedReplyError):
        return 502, "The assistant gave a reply we couldn't use. Please try again."
    return 502, "The assistant is unavailable right now. Please try again shortly."