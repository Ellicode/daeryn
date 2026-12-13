OPT_STRING = "Text"
OPT_INT = "Number"
OPT_FLAG = "Flag"
OPT_ENUM = "Choice"

class Option:
    def __init__(
        self,
        name: str,
        description: str = "No description has been provided.",
        type: str = None,
        default: any = None,
        kwarg: bool = False,
        required: bool = False,
        aliases: list[str] = None,
        options: list[str] = None
    ):
        self.name: str = name
        self.description: str = description
        self.type: str = type
        self.default: any = default
        self.kwarg: bool = kwarg
        self.required: bool = required
        self.aliases: list[str] = aliases or []
        self.options: list[str] = options or []