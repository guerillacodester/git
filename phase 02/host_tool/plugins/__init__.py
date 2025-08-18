from typing import Protocol, runtime_checkable

@runtime_checkable
class HostPlugin(Protocol):
    name: str
    def run(self) -> None: ...
