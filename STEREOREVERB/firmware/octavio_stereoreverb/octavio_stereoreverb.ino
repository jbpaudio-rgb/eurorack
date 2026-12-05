// ocTavio STEREO REVERB - stereo reverb for Eurorack (reverb of Mutable Instruments
// Beads, extended). Raspberry Pi Pico 2 (RP2350) + PCM1808 ADC + PCM5102A DAC.
//
// Arduino IDE : board "Raspberry Pi Pico 2" (core arduino-pico by Earle
// Philhower, 4.x or newer), CPU speed 150 MHz or more, Optimize "Fast (-O3)".
//
// Audio clock : a 12.288 MHz oscillator drives the PCM1808, which is the I2S
// master (256 fs -> 48 kHz). The Pico and the PCM5102A are both slaves of the
// same BCK / LRCK, so there is no clock drift and no jitter from the Pico.
//
// Core 0 : audio (blocks of 32 frames). Core 1 : knobs, CV, buttons, LEDs.

#include <I2S.h>
#include <EEPROM.h>
#include "stereo_reverb.h"

using namespace stereoreverb;

// ------------------------------------------------------------------ pins
// I2S (slave). The input program needs DIN, BCK, LRCK on 3 consecutive pins.
const int PIN_I2S_DIN  = 15;   // <- PCM1808 DOUT
const int PIN_I2S_BCK  = 16;   // <- PCM1808 BCK  (also to PCM5102A BCK)
const int PIN_I2S_LRCK = 17;   // <- PCM1808 LRCK (also to PCM5102A LRCK)
const int PIN_I2S_DOUT = 18;   // -> PCM5102A DIN
const int PIN_DAC_XSMT = 14;   // PCM5102A soft mute (high = playing)

const int PIN_MUX_A = 2, PIN_MUX_B = 3, PIN_MUX_C = 4;   // shared by the three 74HC4051
const int PIN_ADC_MUX[3] = { 26, 27, 28 };

const int PIN_BTN_MODEL  = 6;  // to GND
const int PIN_BTN_FREEZE = 7;  // to GND
const int PIN_GATE_FREEZE = 8; // NPN inverter : gate high -> pin low
const int PIN_GATE_CLOCK  = 9; // NPN inverter : pulse high -> pin low
const int PIN_LED_MODEL[4] = { 10, 11, 12, 13 };  // HALL, PLATE, ROOM, BEADS
const int PIN_LED_FREEZE = 20;

// ------------------------------------------------------------------ mux map
// mux 0 (GP26) : pots SIZE, DECAY, PRE-DELAY, MIX, DAMP, LOW CUT, DIFFUSION, WIDTH
// mux 1 (GP27) : pots MOD RATE, MOD DEPTH ; CV SIZE, DECAY, PRE-DELAY, DAMP, LOW CUT, DIFFUSION
// mux 2 (GP28) : CV MOD, CV MIX ; 6 unused inputs (to GND)
enum Pot { P_SIZE, P_DECAY, P_PRE, P_MIX, P_DAMP, P_LOWCUT, P_DIFF, P_WIDTH, P_MODRATE, P_MODDEPTH, P_COUNT };
enum Cv  { C_SIZE, C_DECAY, C_PRE, C_DAMP, C_LOWCUT, C_DIFF, C_MOD, C_MIX, C_COUNT };

struct MuxSlot { int mux; int ch; bool is_cv; int index; };
static const MuxSlot kSlots[] = {
  { 0, 0, false, P_SIZE }, { 0, 1, false, P_DECAY }, { 0, 2, false, P_PRE }, { 0, 3, false, P_MIX },
  { 0, 4, false, P_DAMP }, { 0, 5, false, P_LOWCUT }, { 0, 6, false, P_DIFF }, { 0, 7, false, P_WIDTH },
  { 1, 0, false, P_MODRATE }, { 1, 1, false, P_MODDEPTH },
  { 1, 2, true, C_SIZE }, { 1, 3, true, C_DECAY }, { 1, 4, true, C_PRE }, { 1, 5, true, C_DAMP },
  { 1, 6, true, C_LOWCUT }, { 1, 7, true, C_DIFF },
  { 2, 0, true, C_MOD }, { 2, 1, true, C_MIX },
};
const int kNumSlots = sizeof(kSlots) / sizeof(kSlots[0]);

// CV input stage : inverting, gain -0.15, centred near 1.63 V
// (V_adc = 1.63 V - 0.15 x V_cv) -> -10 V .. +10 V fits in 0 .. 3.3 V.
const float kCvGain = 0.15f;
const float kAdcVolts = 3.3f / 4095.0f;

// ------------------------------------------------------------------ settings
struct Settings {
  uint32_t magic;
  uint8_t model;
  uint8_t freeze_latched;
  uint16_t cv_zero[C_COUNT];   // raw ADC value read with nothing patched
};
const uint32_t kMagic = 0x50524C31;   // "PRL1"
Settings settings;

// ------------------------------------------------------------------ shared state
I2S i2s_in(INPUT);
I2S i2s_out(OUTPUT);
Reverb reverb;
static int16_t pool[kPoolSize];
static int16_t pre_buffer[kPreDelaySize];

volatile Parameters shared_params[2];
volatile int shared_index = 0;
volatile int requested_model = MODEL_HALL;

volatile uint32_t clock_last_us = 0;
volatile uint32_t clock_period_us = 0;

void OnClock() {
  uint32_t now = micros();
  uint32_t d = now - clock_last_us;
  clock_last_us = now;
  if (d > 20000 && d < 4000000) clock_period_us = d;   // 15 .. 3000 BPM-ish
}

// ================================================================== core 0 : audio
const int kBlock = 32;
float block[kBlock * 2];

void setup() {
  pinMode(PIN_DAC_XSMT, OUTPUT);
  digitalWrite(PIN_DAC_XSMT, LOW);    // muted until the reverb runs

  EEPROM.begin(256);
  EEPROM.get(0, settings);
  if (settings.magic != kMagic) {
    settings.magic = kMagic;
    settings.model = MODEL_HALL;
    settings.freeze_latched = 0;
    for (int i = 0; i < C_COUNT; ++i) settings.cv_zero[i] = (uint16_t)(1.63f / kAdcVolts);
  }
  requested_model = settings.model;

  reverb.Init(pool, pre_buffer);
  reverb.set_model((Model)settings.model);

  Parameters p;
  memset(&p, 0, sizeof p);
  p.size = 0.5f; p.decay = 0.5f; p.damp = 0.6f; p.diffusion = 0.7f; p.width = 0.5f;
  memcpy((void*)&shared_params[0], &p, sizeof p);
  memcpy((void*)&shared_params[1], &p, sizeof p);

  i2s_in.setSlave();
  i2s_in.setDIN(PIN_I2S_DIN);           // BCK = DIN + 1, LRCK = DIN + 2
  i2s_in.setBCLK(PIN_I2S_BCK);
  i2s_in.setBitsPerSample(32);
  i2s_in.setFrequency(48000);
  i2s_in.setBuffers(4, kBlock * 2);

  i2s_out.setSlave();
  i2s_out.setDOUT(PIN_I2S_DOUT);
  i2s_out.setBCLK(PIN_I2S_BCK);         // LRCK = BCK + 1
  i2s_out.setBitsPerSample(32);
  i2s_out.setFrequency(48000);
  i2s_out.setBuffers(4, kBlock * 2);

  i2s_out.begin();
  i2s_in.begin();
  delay(50);
  digitalWrite(PIN_DAC_XSMT, HIGH);
}

void loop() {
  // Read one block. The input stage inverts, so the sign is flipped back.
  for (int i = 0; i < kBlock; ++i) {
    int32_t l, r;
    i2s_in.read32(&l, &r);
    block[2 * i] = -(float)l * (1.0f / 2147483648.0f);
    block[2 * i + 1] = -(float)r * (1.0f / 2147483648.0f);
  }

  Parameters p;
  memcpy(&p, (const void*)&shared_params[shared_index], sizeof p);
  if (requested_model != reverb.model()) reverb.set_model((Model)requested_model);
  reverb.Process(p, block, kBlock);

  // The output stage inverts too.
  for (int i = 0; i < kBlock; ++i) {
    i2s_out.write32((int32_t)(-block[2 * i] * 2147483000.0f),
                    (int32_t)(-block[2 * i + 1] * 2147483000.0f));
  }
}

// ================================================================== core 1 : controls
float pot_value[P_COUNT];
float cv_volts[C_COUNT];
uint16_t cv_raw[C_COUNT];

bool freeze_latched = false;
uint32_t settings_dirty_ms = 0;

void SelectMux(int ch) {
  digitalWrite(PIN_MUX_A, ch & 1);
  digitalWrite(PIN_MUX_B, (ch >> 1) & 1);
  digitalWrite(PIN_MUX_C, (ch >> 2) & 1);
  delayMicroseconds(8);   // settling (RC on the mux outputs)
}

void ScanControls() {
  for (int ch = 0; ch < 8; ++ch) {
    SelectMux(ch);
    for (int s = 0; s < kNumSlots; ++s) {
      if (kSlots[s].ch != ch) continue;
      int raw = analogRead(PIN_ADC_MUX[kSlots[s].mux]);
      if (kSlots[s].is_cv) {
        int i = kSlots[s].index;
        cv_raw[i] = raw;
        float v = (float)((int)settings.cv_zero[i] - raw) * kAdcVolts / kCvGain;
        cv_volts[i] += 0.25f * (v - cv_volts[i]);
      } else {
        int i = kSlots[s].index;
        float v = (float)raw / 4095.0f;
        pot_value[i] += 0.15f * (v - pot_value[i]);
      }
    }
  }
}

// Knob + CV : +5 V adds the full knob range.
static inline float Mod(int pot, int cv) {
  float x = pot_value[pot] + (cv >= 0 ? cv_volts[cv] * 0.2f : 0.0f);
  return x < 0.0f ? 0.0f : (x > 1.0f ? 1.0f : x);
}

void CalibrateCv() {
  // Average 64 readings of each CV input with nothing patched.
  uint32_t sum[C_COUNT] = { 0 };
  for (int n = 0; n < 64; ++n) {
    ScanControls();
    for (int i = 0; i < C_COUNT; ++i) sum[i] += cv_raw[i];
  }
  for (int i = 0; i < C_COUNT; ++i) settings.cv_zero[i] = sum[i] / 64;
  EEPROM.put(0, settings);
  EEPROM.commit();
  for (int k = 0; k < 6; ++k) {   // confirmation : all LEDs blink 3 times
    for (int i = 0; i < 4; ++i) digitalWrite(PIN_LED_MODEL[i], k & 1 ? LOW : HIGH);
    digitalWrite(PIN_LED_FREEZE, k & 1 ? LOW : HIGH);
    delay(150);
  }
}

void setup1() {
  pinMode(PIN_MUX_A, OUTPUT); pinMode(PIN_MUX_B, OUTPUT); pinMode(PIN_MUX_C, OUTPUT);
  pinMode(PIN_BTN_MODEL, INPUT_PULLUP);
  pinMode(PIN_BTN_FREEZE, INPUT_PULLUP);
  pinMode(PIN_GATE_FREEZE, INPUT_PULLUP);
  pinMode(PIN_GATE_CLOCK, INPUT_PULLUP);
  for (int i = 0; i < 4; ++i) pinMode(PIN_LED_MODEL[i], OUTPUT);
  pinMode(PIN_LED_FREEZE, OUTPUT);
  analogReadResolution(12);
  attachInterrupt(digitalPinToInterrupt(PIN_GATE_CLOCK), OnClock, FALLING);

  delay(100);   // let core 0 load the settings
  for (int n = 0; n < 40; ++n) ScanControls();
  freeze_latched = settings.freeze_latched;

  // Hold MODEL + FREEZE at power-up (nothing patched in the CV jacks) : CV calibration.
  if (digitalRead(PIN_BTN_MODEL) == LOW && digitalRead(PIN_BTN_FREEZE) == LOW) {
    CalibrateCv();
    while (digitalRead(PIN_BTN_MODEL) == LOW || digitalRead(PIN_BTN_FREEZE) == LOW) delay(10);
  }
}

void loop1() {
  static bool model_prev = false, freeze_prev = false;
  static uint32_t model_ms = 0, freeze_ms = 0;
  uint32_t now = millis();

  ScanControls();

  // MODEL button : next model (debounced).
  bool model_down = digitalRead(PIN_BTN_MODEL) == LOW;
  if (model_down && !model_prev && now - model_ms > 40) {
    settings.model = (settings.model + 1) % MODEL_LAST;
    requested_model = settings.model;
    settings_dirty_ms = now;
    model_ms = now;
  }
  model_prev = model_down;

  // FREEZE button : toggles ; FREEZE gate : frozen while high (inverts the button state).
  bool freeze_down = digitalRead(PIN_BTN_FREEZE) == LOW;
  if (freeze_down && !freeze_prev && now - freeze_ms > 40) {
    freeze_latched = !freeze_latched;
    settings.freeze_latched = freeze_latched;
    settings_dirty_ms = now;
    freeze_ms = now;
  }
  freeze_prev = freeze_down;
  bool gate = digitalRead(PIN_GATE_FREEZE) == LOW;
  bool freeze = freeze_latched ^ gate;

  // CLOCK : valid while pulses keep coming (2.5 periods max without a pulse).
  float clock_period = 0.0f;
  uint32_t period = clock_period_us, last = clock_last_us;
  if (period && (micros() - last) < period * 5 / 2) clock_period = period * 1e-6f;

  Parameters p;
  p.size = Mod(P_SIZE, C_SIZE);
  p.decay = Mod(P_DECAY, C_DECAY);
  p.pre_delay = Mod(P_PRE, C_PRE);
  p.damp = Mod(P_DAMP, C_DAMP);
  p.low_cut = Mod(P_LOWCUT, C_LOWCUT);
  p.diffusion = Mod(P_DIFF, C_DIFF);
  p.mod_rate = Mod(P_MODRATE, -1);
  p.mod_depth = Mod(P_MODDEPTH, C_MOD);
  p.width = Mod(P_WIDTH, -1);
  p.mix = Mod(P_MIX, C_MIX);
  p.freeze = freeze;
  p.clock_period = clock_period;
  int next = 1 - shared_index;
  memcpy((void*)&shared_params[next], &p, sizeof p);
  shared_index = next;

  // LEDs : model ; FREEZE lit when frozen, blinks with the clock when synced.
  for (int i = 0; i < 4; ++i) digitalWrite(PIN_LED_MODEL[i], i == settings.model ? HIGH : LOW);
  bool clock_blink = clock_period > 0.0f && (micros() - last) < 30000;
  digitalWrite(PIN_LED_FREEZE, (freeze || clock_blink) ? HIGH : LOW);

  // Save model / freeze 3 s after the last change (spares the flash).
  if (settings_dirty_ms && now - settings_dirty_ms > 3000) {
    EEPROM.put(0, settings);
    EEPROM.commit();
    settings_dirty_ms = 0;
  }
}
