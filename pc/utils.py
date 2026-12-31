from typing import Optional, Iterator
from dataclasses import dataclass, astuple
import time
import bisect

#Qol class for keeping track of time
class Clock:
    def __init__(self, start_immediately: bool = True) -> None:
        self._start_time: float = time.perf_counter()
        self._elapsed_time: float = 0.0
        self._is_running: bool = start_immediately
        self._song_active: bool = start_immediately

    def start(self, seconds: float) -> None:
        if not self._is_running:
            self._is_running = True
            self._start_time = time.perf_counter()

    def stop(self) -> None:
        if self._is_running:
            self._elapsed_time += time.perf_counter() - self._start_time
            self._is_running = False

    def reset(self) -> None:
        self._elapsed_time = 0.0
        
        if self._is_running:
            self._start_time = time.perf_counter()

    @property
    def time_elapsed(self) -> float:
        if self._is_running:
            return self._elapsed_time + (time.perf_counter() - self._start_time)
        return self._elapsed_time

    @property
    def is_active(self) -> bool:
        return self._is_running

#Remake of the C++23 flat map class, could be optimized further by somebody used to py (alr optimized with bin search)
@dataclass
class Entry[T, U]:
    key: T
    value: U

class FlatMap[T, U]:
    def __init__(self) -> None:
        self._data: list[Entry] = []

    def __getitem__(self, requested_key: T) -> U:
        index: int = bisect.bisect_left(self._keys, requested_key)
    
        if index < len(self._keys) and self._keys[index] == requested_key:
            return self._values[index]
        else:        
            raise KeyError(requested_key)
    
    def __setitem__(self, requested_key: T, new_value: U) -> None:
        index: int = bisect.bisect_left(self._data, requested_key, key=lambda e: e.key)
    
        if index < len(self._data) and self._data[index].key == requested_key:
            self._data[index].value = new_value
        else:
            self._data.insert(index, Entry(requested_key, new_value))

    def __delitem__(self, requested_key: T) -> None:
        index: int = bisect.bisect_left(self._keys, requested_key)
            
        if index < len(self._keys) and self._keys[index] == requested_key:
            self._data.pop(index)
        else:        
            raise KeyError(requested_key)

    def __len__(self) -> int:
        return len(self._data)

    def __iter__(self) -> Iterator[tuple[T, U]]:
        for entry in self._data:
            yield astuple(entry)

    def lower_bound(self, key: T) -> Optional[tuple[T, U]]:
        index: int = bisect.bisect_left(self._data, key, key = lambda entry: entry.key)

        if index < len(self):
            return astuple(self._data[index])
        
        return

    def upper_bound(self, key: T) -> Optional[tuple[T, U]]:
        index: int = bisect.bisect_right(self._data, key, key = lambda entry: entry.key)
        
        if index < len(self):
            return astuple(self._data[index])
        
        return