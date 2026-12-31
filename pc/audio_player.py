from typing import ClassVar, Optional
import asyncio
import mido

from serial_manager import SerialManager
from utils import Clock, FlatMap


class AudioPlayer:    
    prefix_code: ClassVar[bytes] = b"\x02"
    packet_size: ClassVar[int] = 2
    
    @staticmethod
    def __midi_to_frequency(note: int) -> int:
        #Limit to A: the buzzers floor / ceil and B: 16 bytes
        uncompressed_freq: int = round(440.0 * (2.0 ** ((note - 69) / 12.0)))
        return max(31, min(65535, uncompressed_freq))
    
    def __init__(self, serial: SerialManager, path: str, clock: Clock = Clock()) -> None:
        self.serial: SerialManager = serial
        self.clock: Clock = clock
        self.path: str = path

    def __render_audio(self) -> FlatMap[float, bytes]:
        result: FlatMap[float, bytes] = FlatMap()
        active_notes: set[int] = set()
        accumulated_time: float = 0.0
        requested_hz: int = 0
        previous_hz: Optional[int] = None

        with mido.MidiFile(self.path) as midi_file:             
            for message in midi_file:
                accumulated_time += message.time

                #Add notes to active set
                if message.type == "note_on" and message.velocity > 0.0:
                    active_notes.add(message.note)
                elif message.type == "note_off" or (message.type == "note_on" and message.velocity == 0.0):
                    active_notes.discard(message.note)
                else:
                    continue

                #Grab highest or turn off buzzer (w/ a sentinel of 0)
                if active_notes:
                    requested_hz = self.__midi_to_frequency(max(active_notes))
                else:
                    requested_hz = 0

                #Compressed to bytes to limit container size + more precomp
                if requested_hz != previous_hz:
                    result[accumulated_time] = requested_hz.to_bytes(2, byteorder = "little")
        
        return result

    async def play(self) -> None:
        rendered_audio: FlatMap[float, bytes] = self.__render_audio()
        event: Optional[tuple[float, bytes]] = rendered_audio.lower_bound(0.0)

        try:
            while event is not None:
                timestamp, freq_in_bytes = event

                await asyncio.gather(
                    self.serial.write_and_read_ack(self.prefix_code, freq_in_bytes),
                    asyncio.sleep(timestamp - self.clock.time_elapsed)
                )
                
                event = rendered_audio.upper_bound(self.clock.time_elapsed)
        finally:
            #Send empty note
            await self.serial.write_and_read_ack(self.prefix_code, bytes(self.packet_size))