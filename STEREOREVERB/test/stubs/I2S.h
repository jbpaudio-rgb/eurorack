#pragma once
#include "Arduino.h"
struct I2S { I2S(PinMode=OUTPUT){} bool setSlave(){return 1;} bool setDIN(int){return 1;} bool setDOUT(int){return 1;} bool setBCLK(int){return 1;}
 bool setBitsPerSample(int){return 1;} bool setFrequency(int){return 1;} bool setBuffers(size_t,size_t,int32_t=0){return 1;} bool begin(){return 1;}
 bool read32(int32_t*l,int32_t*r){*l=*r=0;return 1;} size_t write32(int32_t,int32_t){return 1;} };
