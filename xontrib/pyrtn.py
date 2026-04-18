import builtins

from xonsh.events import events


__all__ = ("Out", "In")

PYRTNS = []


def get_current_number():
    return len(PYRTNS)


def store_pyrtn(cmd=None, rtn=None, out=None, ts=None, **_):
    retval = getattr(builtins, "_", None)
    PYRTNS.append(
        (
            cmd,
            retval,
        )
    )


class PyrtnAccessor:

    def __init__(self, idx, pyhistory=PYRTNS):
        self.__idx = idx
        self.__history = pyhistory

    def __call__(self, histidx=None):
        if histidx is not None:
            return self.__history[histidx][self.__idx]
        return list(map(lambda pyrtn: pyrtn[self.__idx], self.__history))

    def __getitem__(self, idx=None):
        return self(idx)


In = PyrtnAccessor(0)
Out = PyrtnAccessor(1)


def _load_xontrib_(xsh, **_):
    env = xsh.env
    if not xsh.env.get("XONSH_INTERACTIVE"):
        return {"In": In, "Out": Out}

    @events.on_postcommand
    def _on_postcommand(**kwargs):
        store_pyrtn(**kwargs)
        env["PYRTN_HISTNUM"] = str(get_current_number())

    env["PROMPT_FIELDS"]["pyhistnum"] = get_current_number
    env["PYRTN_HISTNUM"] = str(get_current_number())

    return {"In": In, "Out": Out}
