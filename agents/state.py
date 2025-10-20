from langgraph.graph import MessagesState

class CustomState(MessagesState):
    """
    Custom state that adds fixed attributes 'tool' and 'answer'.
    
    """
    __slots__ = ("tool", "answer")

    def __init__(self, *args):
        super().__init__(*args)
        self.tool = None
        self.answer = None

    def as_dict(self):
        return {slot: getattr(self, slot) for slot in self.__slots__}

    def __repr__(self):
        return f"CustomState(tool={self.tool!r}, answer={self.answer!r})"
