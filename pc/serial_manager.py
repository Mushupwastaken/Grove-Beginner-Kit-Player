from typing import ClassVar, Optional, Self
import serial_asyncio
import asyncio


class SerialManager:
    baudrate: ClassVar[int] = 500_000

    def __init__(self, port: str) -> None:
        self.port: str = port        
        self._reader: Optional[asyncio.StreamReader] = None
        self._writer: Optional[asyncio.StreamWriter] = None
        self._lock: asyncio.Lock = asyncio.Lock()

    async def __aenter__(self) -> Self:
        #Open conn & wait for arduino setup (guestimated time window)
        self._reader, self._writer = await serial_asyncio.open_serial_connection(url = self.port, baudrate = self.baudrate)
        await asyncio.sleep(2.0)
        
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        if self._writer and not self._writer.is_closing():
            self._writer.close()
            await self._writer.wait_closed()

    async def write_and_read_ack(self, prefix_code: bytes, message: bytes) -> None:
        #Ensure the prefix code is only 1 byte long
        assert len(prefix_code) == 1, "Prefix code does not follow standard format!"

        #Lock then write & read
        async with self._lock:
            if self._writer and self._reader and not self._writer.is_closing():
                #Send msg to arduino (w/ prefix)
                self._writer.write(prefix_code + message)
                await self._writer.drain()

                #Await ack from arduino (ack is a single bit)
                await self._reader.readexactly(1)
