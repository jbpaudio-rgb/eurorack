#include "../../firmware/octavio_stereoreverb/octavio_stereoreverb.ino"
int main(){ setup(); setup1(); for(int i=0;i<2000;i++){ loop1(); loop(); } return 0; }
