from abc import ABC, abstractmethod
from atexit import register
from dataclasses import dataclass
import datetime
from enum import Enum, auto
from typing import Callable, Literal, Optional, Union, Any, overload


# abstraction
class Registry[RegisteryItem](ABC):

    container: set[RegisteryItem] = set()

    @abstractmethod
    def register(self, *args, **kwargs) -> ...:
        pass

    @abstractmethod
    def unregsiter(self, *args, **kwargs) -> ...:
        pass


class ToolRegistryException(Exception):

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

            self.container.add(item)
            
            return _func

        if func is None:
            return __inner_routine

        return __inner_routine(func)

    # FIXME: remove from registry
    def unregsiter(self, *args, **kwargs) -> ...:
        ...

    # TODO: add invoking methode with proper eroor and reporting