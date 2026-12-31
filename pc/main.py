import asyncio

from utils import Clock
from serial_manager import SerialManager
from oled_player import OledPlayer
from audio_player import AudioPlayer


async def main() -> None:    
    shared_clock: Clock = Clock()

    async with SerialManager("COM3") as serial:
        oled: OledPlayer = OledPlayer(serial, R"", clock = shared_clock, fps = 20)        
        audio: AudioPlayer = AudioPlayer(serial, R"", clock = shared_clock)
        await asyncio.gather(oled.play(), audio.play())
        
if __name__ == "__main__":
    asyncio.run(main())