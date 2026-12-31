#include <Arduino.h>
#include <Adafruit_SSD1306.h>
#include <Wire.h>
#include <limits.h>


#define BAUDRATE                500000

#define DISPLAY_PREFIX_CODE     0x01
#define BUZZER_PREFIX_CODE      0x02
#define DISPLAY_PACKET_SIZE     1024
#define BUZZER_PACKET_SIZE      2

#define DISPLAY_WIDTH           128
#define DISPLAY_HEIGHT          64
#define BUZZER_PIN              5


Adafruit_SSD1306 display(DISPLAY_WIDTH, DISPLAY_HEIGHT);
uint8_t buzzerBuffer[BUZZER_PACKET_SIZE];


void setup() 
{
    Serial.begin(BAUDRATE); 
    pinMode(BUZZER_PIN, OUTPUT);
    
    if(!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) 
    {
        //You shall not pass!
        for(;;);
    }   

    display.clearDisplay();
    display.display();
}


void loop() 
{ 
    if(Serial.available() > 0) 
    {
        switch(Serial.read())
        {
            case DISPLAY_PREFIX_CODE:
                if(Serial.readBytes(display.getBuffer(), DISPLAY_PACKET_SIZE) == DISPLAY_PACKET_SIZE) 
                {
                    //Display THEN send back ACK (breaks in reverse order)
                    //Note: ACK is sent by default at end (moved from case scope)
                    display.display();
                }

                break;

            case BUZZER_PREFIX_CODE:
                if(Serial.readBytes(buzzerBuffer, BUZZER_PACKET_SIZE) == BUZZER_PACKET_SIZE) 
                {
                    //Parse freq as little endian
                    const uint16_t freq = (static_cast<uint16_t>(buzzerBuffer[1]) << 8) | buzzerBuffer[0];

                    if(freq == 0) 
                    {
                        tone(BUZZER_PIN, freq);
                    } 
                    else 
                    {
                        noTone(BUZZER_PIN);
                    }
                }
            
                break;
        }

        Serial.write(1);
    }
}