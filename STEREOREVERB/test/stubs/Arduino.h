#pragma once
#include <stdint.h>
#include <string.h>
#define INPUT 0
#define OUTPUT 1
#define INPUT_PULLUP 2
#define LOW 0
#define HIGH 1
#define FALLING 2
typedef int PinMode; typedef int pin_size_t;
inline void pinMode(int,int){} inline void digitalWrite(int,int){} inline int digitalRead(int){return 1;}
inline int analogRead(int){return 2000;} inline void analogReadResolution(int){}
inline uint32_t micros(){return 0;} inline uint32_t millis(){return 0;} inline void delay(int){} inline void delayMicroseconds(int){}
inline int digitalPinToInterrupt(int p){return p;} inline void attachInterrupt(int, void(*)(), int){}
