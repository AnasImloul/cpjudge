class Stream:
    """A route result sent as newline-delimited JSON events instead of one JSON body."""

    def __init__(self, events):
        self.events = events
