import builtins
from typing import Any, Callable

from xonsh.built_ins import XonshSession


__all__ = ("Out", "In")


# A list of (command, output) pairs.
# `| None` is defensive, xonsh's on_postcommand always passes the command string in practice.
PyrtnEntry = tuple[str | None, Any]
PYRTNS: list[PyrtnEntry] = []


def get_current_number() -> int:
    return len(PYRTNS)


def store_pyrtn(cmd: str | None = None, **_) -> None:
    retval = getattr(builtins, "_", None)
    PYRTNS.append(
        (
            cmd,
            retval,
        )
    )


class PyrtnAccessor:

    # noinspection PyDefaultArgument
    def __init__(self, idx: int, pyhistory: list[PyrtnEntry] = PYRTNS):
        """
        :param idx: 0 or 1, applied to (command, output) pairs
        :param pyhistory: Mutating list of history entries
        """
        self.__idx = idx
        self.__history = pyhistory

    def __call__(self, histidx: int | None = None) -> Any:
        if histidx is not None:
            # Return command or output
            return self.__history[histidx][self.__idx]
        # Return list of all commands or all outputs
        return list(map(lambda pyrtn: pyrtn[self.__idx], self.__history))

    def __getitem__(self, idx) -> Any:
        return self(idx)


In = PyrtnAccessor(0)
Out = PyrtnAccessor(1)


on_postcommand: Callable | None = None


def _load_xontrib_(xsh: XonshSession, **_) -> dict:
    global on_postcommand

    env = xsh.env
    if not env.get("XONSH_INTERACTIVE"):
        return {"In": In, "Out": Out}

    def _on_postcommand(**kwargs):
        store_pyrtn(**kwargs)
        env["PYRTN_HISTNUM"] = str(get_current_number())

    xsh.builtins.events.on_postcommand(_on_postcommand)
    on_postcommand = _on_postcommand

    env["PROMPT_FIELDS"]["pyhistnum"] = get_current_number
    env["PYRTN_HISTNUM"] = str(get_current_number())

    return {"In": In, "Out": Out}


def _unload_xontrib_(xsh: XonshSession, **_) -> None:
    if on_postcommand is not None:
        xsh.builtins.events.on_postcommand.discard(on_postcommand)

    env = xsh.env
    env["PROMPT_FIELDS"].pop("pyhistnum", None)
    env.pop("PYRTN_HISTNUM", None)
