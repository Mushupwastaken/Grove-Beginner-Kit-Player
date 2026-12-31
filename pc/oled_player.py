from typing import ClassVar
import asyncio
import ffmpeg

from serial_manager import SerialManager
from utils import Clock


#Plays video files, made generic through ffmpeg (considerably laggy)
class OledPlayer:
    #Unique code & size schema used to validate communication to/from the oled screen
    prefix_code: ClassVar[bytes] = b"\x01"
    packet_size: ClassVar[int] = 1024

    #Defined consts - maintain parity with the arduino
    display_width: ClassVar[int] = 128
    display_height: ClassVar[int] = 64

    def __init__(self, serial: SerialManager, path: str, clock: Clock = Clock(), fps: int = 10) -> None:
        self.serial: SerialManager = serial
        self.clock: Clock = clock
        self.path: str = path
        self.fps: int = fps

    def __prerender_video(self) -> bytes:
        #Digusting ffmpeg pipeline to conv. video & filter to match the arduinos weirdo interlaced fmt
        video, _ = ffmpeg.input(self.path) \
                         .filter("scale", self.display_width, self.display_height) \
                         .filter("transpose", 3) \
                         .filter("untile", "8x1") \
                         .filter("hflip") \
                         .filter("tile", "1x8") \
                         .output("pipe:", format = "rawvideo", pix_fmt = "monob", r = self.fps, loglevel = "error") \
                         .run(capture_stdout = True, quiet = True)
        
        return video

    async def play(self) -> None:
        rendered_video: bytes = self.__prerender_video()
        image_duration: float = 1.0 / self.fps

        try:
            while True:
                #Slight optimization: time_elapsed / image_duration == time_elapsed * fps
                offset: int = int(self.clock.time_elapsed * self.fps) * self.packet_size
            
                #Ensure image can be captured before loading it
                if offset >= len(rendered_video):
                    break
            
                image: bytes = rendered_video[offset : offset + self.packet_size]

                #Implemented a wait routine here, idk if its effective
                await asyncio.gather(
                    self.serial.write_and_read_ack(self.prefix_code, image),
                    asyncio.sleep(image_duration - (self.clock.time_elapsed % image_duration))
                )
        finally:
            #Deliver an empty image as the last frame (reset screen for next video)
            await self.serial.write_and_read_ack(self.prefix_code, bytes(self.packet_size))

