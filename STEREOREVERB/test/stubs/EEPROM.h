#pragma once
#include <string.h>
struct EEPROMClass { unsigned char d[256]; void begin(int){} template<class T> void get(int a,T&t){memcpy(&t,d+a,sizeof t);} template<class T> void put(int a,const T&t){memcpy(d+a,&t,sizeof t);} bool commit(){return 1;} };
static EEPROMClass EEPROM;
