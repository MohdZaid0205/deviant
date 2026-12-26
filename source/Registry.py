from abc import ABC, abstractmethod
from atexit import register
from dataclasses import dataclass
import datetime, inspect, traceback
from enum import Enum, auto
from typing import Callable, Literal, Optional, Union, Any, overload


# abstraction
class Registry[RegisteryItem](ABC):

    @abstractmethod
    def register(self, *args, **kwargs) -> ...:
        pass

    @abstractmethod
    def unregister(self, *args, **kwargs) -> ...:
        pass


class ToolRegistryException(Exception):

    def __init__(self, *args: object) -> None:
        super().__init__(*args)

class ToolInvokeException(Exception):

    def __init__(self, *args: object) -> None:
        super().__init__(*args)


@dataclass
class Tool:

    func: Callable
    name: Optional[str] = None
    docs: Optional[str] = None
    refr: Optional[str] = None
    info: Optional[str | list[object]] = None
    args: Optional[dict [str, object]] = None


class ToolRegistery[Function: Callable](Registry[Tool]):

    def __init__(self) -> None:
        self.container: dict[str, Tool] = {}

    @overload
    def register(
            self,
            func: Optional[Function] = None,
            *,
            name: Optional[str] = None,
            docs: Optional[str] = None,
            refr: Optional[str] = None,
            info: Optional[str | list[object]] = None,
            **kwargs,
        ) -> Function:
        ...

    @overload
    def register(
            self,
            func: Optional[Function] = None,
            *,
            name: Optional[str] = None,
            docs: Optional[str] = None,
            refr: Optional[str] = None,
            info: Optional[str | list[object]] = None,
            **kwargs,
        ) -> Callable[[Function], Function]:
        ...


    def register(
        self,
        func: Optional[Function] = None,
        *,
        name: Optional[str] = None,
        docs: Optional[str] = None,
        refr: Optional[str] = None,
        info: Optional[str | list[object]] = None,
        **kwargs,
    ) -> Union[Function, Callable[[Function], Function]]:

        def __inner_routine(_func:Function) -> Function:
            
            if _func.__doc__ is None and docs is None:
                raise ToolRegistryException(_func.__name__)

            item:Tool = Tool(_func)

            if docs is not None:
                item.docs = docs
            else:
                item.docs = _func.__doc__

            if name is not None:
                item.name = name
            else:
                item.name = _func.__name__

            item.refr = refr
            item.info = info
            item.args = kwargs

            if item.name in self.container:
                raise ToolRegistryException(f"Tool with name '{item.name}' is already registered.")

            self.container[item.name] = item
            
            return _func

        if func is None:
            return __inner_routine

        return __inner_routine(func)

    # FIXME: remove from registry
    def unregister(self, *args, **kwargs) -> ...:
        ...

    def invoke(self, name: str, **kwargs: Any) -> tuple[Any, list[str]]:
        if name not in self.container:
            raise ToolInvokeException(f"Unknown tool '{name}'. Available: {list(self.container)}")

        tool = self.container[name]
        params = inspect.signature(tool.func).parameters
        named = {k: p for k, p in params.items()
                 if p.kind not in (p.VAR_POSITIONAL, p.VAR_KEYWORD)}
        takes_any = any(p.kind is p.VAR_KEYWORD for p in params.values())
        ignored = [] if takes_any else [k for k in kwargs if k not in named]
        missing = [str(p) for k, p in named.items()
                   if k not in kwargs and p.default is p.empty]

        if missing:
            raise ToolInvokeException(f"Missing required arguments for tool '{name}': {', '.join(missing)}.")

        try:
            output = tool.func(**{k: v for k, v in kwargs.items() if k not in ignored})
        except Exception as e:
            raise ToolInvokeException(f"Error invoking tool '{name}': {str(e)}\n{traceback.format_exc()}") from e

        return output, ignored