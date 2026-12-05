// ocTavio STEREO REVERB - reverb engine.
//
// Based on the reverb of Mutable Instruments Beads (Emilie Gillet, MIT licence,
// github.com/pichenettes/eurorack/tree/master/beads/dsp/fx), which is the
// Griesinger topology described in Jon Dattorro's "Effect Design" paper:
// 4 all-pass diffusers on the input, then a loop of 2 x (2 all-pass + 1 delay).
//
// Added for STEREO REVERB:
//   SIZE (delay lengths), DECAY (RT60 independent of SIZE), PRE-DELAY (free or
//   clock-synced), DAMP (high cut in the loop), LOW CUT (high-pass in the loop),
//   DIFFUSION, MOD RATE / MOD DEPTH, WIDTH (mid/side on the wet signal), MIX,
//   FREEZE (infinite hold), and 4 models : HALL, PLATE, ROOM, BEADS.
//
// Portable C++ (no Arduino / stmlib dependency) : the same file runs on the
// Raspberry Pi Pico 2 and on a desktop computer (see ../../test/render.cc).
//
// Copyright (c) 2014 Emilie Gillet (original Beads / Clouds reverb)
// Copyright (c) 2026 Jean-Bruno Pinard / ocTavio (STEREO REVERB additions)
//
// Permission is hereby granted, free of charge, to any person obtaining a copy
// of this software and associated documentation files (the "Software"), to deal
// in the Software without restriction, including without limitation the rights
// to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
// copies of the Software, and to permit persons to whom the Software is
// furnished to do so, subject to the following conditions:
//
// The above copyright notice and this permission notice shall be included in
// all copies or substantial portions of the Software.
//
// THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
// IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
// FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
// AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
// LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
// OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
// THE SOFTWARE.

#ifndef OCTAVIO_STEREO_REVERB_H_
#define OCTAVIO_STEREO_REVERB_H_

#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <math.h>

namespace stereoreverb {

const float kSampleRate = 48000.0f;
const float kTwoPi = 6.28318530718f;

// Delay memory, 16-bit like Beads (192 kB) + pre-delay / early reflections (64 kB).
const int32_t kPoolSize = 98304;
const int32_t kPreDelaySize = 32768;       // 0.68 s at 48 kHz (max pre-delay 0.5 s)

enum Model { MODEL_HALL = 0, MODEL_PLATE, MODEL_ROOM, MODEL_BEADS, MODEL_LAST };

// Knob + CV values, all 0..1 (WIDTH : 0 = mono, 0.5 = normal, 1 = extra wide).
struct Parameters {
  float size;
  float decay;
  float pre_delay;
  float damp;        // 0 = dark, 1 = open
  float low_cut;     // 0 = 20 Hz, 1 = 1 kHz
  float diffusion;
  float mod_rate;
  float mod_depth;
  float width;
  float mix;
  bool freeze;
  float clock_period; // seconds between CLOCK pulses, 0 = no clock (free pre-delay)
};

struct ModelData {
  // Lengths at size factor 1.0, in samples at 48 kHz.
  // ap1..ap4 (input diffusers), dap1a, dap1b, del1, dap2a, dap2b, del2
  int32_t length[10];
  float size_min, size_max;       // size factor range
  float kap_in_min, kap_in_max;   // input diffusion range
  float kap_loop_min, kap_loop_max;
  float mod_amount[3];            // LFO excursion (samples at size 1) : ap1, del1, del2
  float damp_min_hz, damp_max_hz;
  float rt60_min, rt60_max;       // seconds
  float early;                    // early reflections level
  float wet_gain;
};

static const ModelData kModels[MODEL_LAST] = {
  // HALL : long, smooth, slowly moving.
  { { 241, 342, 510, 843, 3491, 4304, 7202, 4040, 3515, 10099 },
    0.35f, 2.4f, 0.45f, 0.75f, 0.45f, 0.70f, { 16.0f, 60.0f, 70.0f },
    1500.0f, 18000.0f, 0.4f, 30.0f, 0.0f, 1.0f },
  // PLATE : Dattorro plate lengths (29761 Hz -> 48 kHz), dense and bright.
  { { 229, 173, 611, 447, 1084, 2903, 7182, 1464, 4284, 6801 },
    0.30f, 2.0f, 0.55f, 0.78f, 0.40f, 0.72f, { 12.0f, 26.0f, 26.0f },
    3000.0f, 20000.0f, 0.3f, 20.0f, 0.0f, 1.0f },
  // ROOM : short, early reflections up front.
  { { 107, 151, 227, 373, 1093, 1347, 2251, 1263, 1099, 3157 },
    0.40f, 2.6f, 0.35f, 0.70f, 0.30f, 0.60f, { 6.0f, 18.0f, 22.0f },
    1200.0f, 16000.0f, 0.15f, 6.0f, 0.55f, 1.1f },
  // BEADS : the original numbers of the Beads reverb (size 1 = original).
  { { 150, 214, 319, 527, 2182, 2690, 4501, 2525, 2197, 6312 },
    0.25f, 3.0f, 0.50f, 0.70f, 0.625f, 0.625f, { 10.0f, 40.0f, 50.0f },
    1000.0f, 16000.0f, 0.3f, 25.0f, 0.0f, 1.0f },
};

// Early reflection taps (ROOM), ms at size 1, and gains (L, R).
static const float kEarlyMs[6] = { 4.3f, 7.9f, 11.7f, 17.3f, 23.9f, 31.1f };
static const float kEarlyL[6] = { 0.80f, -0.10f, 0.55f, 0.30f, -0.35f, 0.22f };
static const float kEarlyR[6] = { -0.05f, 0.75f, 0.25f, -0.40f, 0.45f, 0.30f };

static inline float Clamp(float x, float lo, float hi) {
  return x < lo ? lo : (x > hi ? hi : x);
}

static inline int16_t Compress(float x) {
  // Rounded (not truncated) : truncation would act as extra damping on quiet tails.
  float f = x * 32768.0f;
  int32_t v = (int32_t)(f + (f >= 0.0f ? 0.5f : -0.5f));
  return (int16_t)(v > 32767 ? 32767 : (v < -32768 ? -32768 : v));
}

static inline float Decompress(int16_t v) { return (float)v * (1.0f / 32768.0f); }

// Gentle saturation inside the loop so that extreme settings never explode.
// Transparent below 0.75 (so FREEZE holds), soft knee above, never above 1.
static inline float SoftClip(float x) {
  float a = fabsf(x);
  if (a <= 0.75f) return x;
  float y = 0.75f + 0.25f * tanhf((a - 0.75f) * 4.0f);
  return x < 0.0f ? -y : y;
}

// One 16-bit delay line living in the shared pool.
struct Line {
  int16_t* buf;
  int32_t size;      // allocated length (max length of the current model)
  int32_t w;

  inline void Write(float x) {
    buf[w] = Compress(x);
    if (++w >= size) w = 0;
  }
  // Integer read, d samples behind the last written sample (d >= 1).
  inline float Read(int32_t d) const {
    int32_t r = w - d;
    if (r < 0) r += size;
    return Decompress(buf[r]);
  }
  // Fractional read (linear interpolation), d >= 1.
  inline float ReadF(float d) const {
    int32_t di = (int32_t)d;
    float frac = d - (float)di;
    float a = Read(di);
    float b = Read(di + 1);
    return a + (b - a) * frac;
  }
};

class Reverb {
 public:
  void Init(int16_t* pool, int16_t* pre_delay_buffer) {
    pool_ = pool;
    pre_ = pre_delay_buffer;
    model_ = MODEL_HALL;
    pending_model_ = MODEL_HALL;
    lfo_phase_[0] = 0.0f;
    lfo_phase_[1] = 0.25f;
    size_s_ = -1.0f;
    pre_s_ = 0.0f;
    g_s_ = 0.0f;
    send_s_ = 0.0f;
    dry_s_ = 1.0f;
    wet_s_ = 0.0f;
    mod_s_ = 0.0f;
    fade_ = 1.0f;
    fading_out_ = false;
    Allocate();
  }

  void set_model(Model m) {
    if (m != model_ && m < MODEL_LAST) {
      pending_model_ = m;
      fading_out_ = true;     // fade the wet signal, then switch and clear
    }
  }
  Model model() const { return model_; }

  void Clear() {
    memset(pool_, 0, sizeof(int16_t) * kPoolSize);
    memset(pre_, 0, sizeof(int16_t) * kPreDelaySize);
    for (int i = 0; i < 2; ++i) { lp_[i] = 0.0f; hp_[i] = 0.0f; }
  }

  // Processes interleaved stereo float samples in place (range -1..1).
  void Process(const Parameters& p, float* lr, size_t frames) {
    const ModelData& md = kModels[model_];
    const float k = 1.0f / (float)frames;

    // ---- Control-rate computations (once per block).
    // SIZE : exponential sweep between the model's limits ; slew limited so
    // that size changes give a smooth pitch glide instead of crackles.
    float size_target = md.size_min * powf(md.size_max / md.size_min, Clamp(p.size, 0.0f, 1.0f));
    if (size_s_ < 0.0f) size_s_ = size_target;
    size_s_ += 0.02f * (size_target - size_s_);
    const float sz = size_s_;

    // DECAY -> RT60 (exponential), independent of SIZE.
    float rt60 = md.rt60_min * powf(md.rt60_max / md.rt60_min, Clamp(p.decay, 0.0f, 1.0f));
    float half_loop = (float)(md.length[4] + md.length[5] + md.length[6]
                            + md.length[7] + md.length[8] + md.length[9]) * 0.5f * sz;
    float g = powf(10.0f, -3.0f * half_loop / (rt60 * kSampleRate));
    if (g > 0.995f) g = 0.995f;

    // DAMP : one-pole low-pass in the loop.
    float damp_hz = md.damp_min_hz * powf(md.damp_max_hz / md.damp_min_hz, Clamp(p.damp, 0.0f, 1.0f));
    float klp = 1.0f - expf(-kTwoPi * damp_hz / kSampleRate);
    // LOW CUT : one-pole high-pass in the loop, 20 Hz .. 1 kHz.
    float lc_hz = 20.0f * powf(50.0f, Clamp(p.low_cut, 0.0f, 1.0f));
    float khp = 1.0f - expf(-kTwoPi * lc_hz / kSampleRate);

    // DIFFUSION.
    float dif = Clamp(p.diffusion, 0.0f, 1.0f);
    float kap_in = md.kap_in_min + (md.kap_in_max - md.kap_in_min) * dif;
    float kap_loop = md.kap_loop_min + (md.kap_loop_max - md.kap_loop_min) * dif;

    // FREEZE : full feedback, no new input, no filtering in the loop.
    float send_target = 1.0f;
    if (p.freeze) {
      g = 1.0f;
      klp = 1.0f;
      khp = 0.0f;
      send_target = 0.0f;
    }

    // MOD : rate 0.05 .. 5 Hz, depth 0 .. 2x the model's excursion.
    float rate = 0.05f * powf(100.0f, Clamp(p.mod_rate, 0.0f, 1.0f));
    float depth_target = 2.0f * Clamp(p.mod_depth, 0.0f, 1.0f) * sz;
    float lfo_inc = rate / kSampleRate;

    // PRE-DELAY : 0 .. 500 ms, or a ratio of the CLOCK period.
    float pre_ms;
    if (p.clock_period > 0.0f) {
      static const float kRatios[9] = { 0.0f, 1.0f / 16, 1.0f / 8, 1.0f / 6, 1.0f / 4, 1.0f / 3, 1.0f / 2, 3.0f / 4, 1.0f };
      int idx = (int)(Clamp(p.pre_delay, 0.0f, 1.0f) * 8.999f);
      pre_ms = p.clock_period * 1000.0f * kRatios[idx];
      while (pre_ms > 500.0f) pre_ms *= 0.5f;
    } else {
      float x = Clamp(p.pre_delay, 0.0f, 1.0f);
      pre_ms = 500.0f * x * x;
    }
    float pre_target = 1.0f + pre_ms * 0.001f * kSampleRate;

    // MIX : equal power ; WIDTH : mid / side.
    float mix = Clamp(p.mix, 0.0f, 1.0f);
    float dry_target = cosf(mix * 1.5707963f);
    float wet_target = sinf(mix * 1.5707963f) * md.wet_gain;
    float side_gain = 2.0f * Clamp(p.width, 0.0f, 1.0f);   // 0 = mono, 1 = normal, 2 = wide

    // Model change : fade the wet part out, switch, clear, fade back in.
    float fade_target = fading_out_ ? 0.0f : 1.0f;

    // Delay lengths (fractional, they move with SIZE).
    float L[10];
    for (int i = 0; i < 10; ++i) L[i] = (float)md.length[i] * sz;
    for (int i = 0; i < 10; ++i) {
      float lim = (float)(line_[i].size - 3);
      if (L[i] > lim) L[i] = lim;
    }
    const float er_scale = sz * 0.001f * kSampleRate;

    // Per-sample parameter ramps.
    float g_inc = (g - g_s_) * k;
    float send_inc = (send_target - send_s_) * k;
    float dry_inc = (dry_target - dry_s_) * k;
    float wet_inc = (wet_target - wet_s_) * k;
    float mod_inc = (depth_target - mod_s_) * k;
    float fade_inc = (fade_target - fade_) * k * 0.25f;   // ~ 2.7 ms per block -> ~10 ms fade

    for (size_t n = 0; n < frames; ++n) {
      g_s_ += g_inc;
      send_s_ += send_inc;
      dry_s_ += dry_inc;
      wet_s_ += wet_inc;
      mod_s_ += mod_inc;
      fade_ += fade_inc;
      // Pre-delay glides slowly (tape-like) when the knob moves.
      pre_s_ += 0.0005f * (pre_target - pre_s_);

      float in_l = lr[2 * n];
      float in_r = lr[2 * n + 1];

      // LFOs (two sines in quadrature).
      lfo_phase_[0] += lfo_inc;
      if (lfo_phase_[0] >= 1.0f) lfo_phase_[0] -= 1.0f;
      lfo_phase_[1] += lfo_inc * 0.6f;
      if (lfo_phase_[1] >= 1.0f) lfo_phase_[1] -= 1.0f;
      float lfo1 = Sine(lfo_phase_[0]);
      float lfo2 = Sine(lfo_phase_[1]);

      // Input : pre-delay (mid) + side kept for the stereo injection.
      float mid = (in_l + in_r) * 0.5f * send_s_;
      float side = (in_l - in_r) * 0.5f * send_s_;
      pre_[pre_w_] = Compress(mid);
      float pd = pre_s_;
      float x = ReadPre(pd);

      // Early reflections (ROOM), taken from the pre-delay buffer.
      float er_l = 0.0f, er_r = 0.0f;
      if (md.early > 0.0f) {
        for (int t = 0; t < 6; ++t) {
          float d = pd + kEarlyMs[t] * er_scale;
          if (d > (float)(kPreDelaySize - 2)) d = (float)(kPreDelaySize - 2);
          float e = ReadPre(d);
          er_l += e * kEarlyL[t];
          er_r += e * kEarlyR[t];
        }
        er_l *= md.early;
        er_r *= md.early;
      }
      if (++pre_w_ >= kPreDelaySize) pre_w_ = 0;

      // Input diffusers : 4 all-passes, the first one smeared by LFO 1.
      x *= 0.5f;
      x = AllPassF(line_[0], x, L[0] - 1.0f + md.mod_amount[0] * mod_s_ * 0.5f * (1.0f + lfo1), kap_in);
      x = AllPass(line_[1], x, L[1], kap_in);
      x = AllPass(line_[2], x, L[2], kap_in);
      x = AllPass(line_[3], x, L[3], kap_in);

      // Tank, first half (fed by the end of the second half).
      float a = x + side * 0.5f;
      a += g_s_ * line_[9].ReadF(L[9] + md.mod_amount[2] * mod_s_ * lfo2);
      a = SoftClip(a);
      lp_[0] += klp * (a - lp_[0]); a = lp_[0];
      hp_[0] += khp * (a - hp_[0]); a -= hp_[0];
      a = AllPass(line_[4], a, L[4], -kap_loop);
      a = AllPass(line_[5], a, L[5], kap_loop);
      line_[6].Write(a);
      float wet_l = a;

      // Tank, second half.
      float b = x - side * 0.5f;
      b += g_s_ * line_[6].ReadF(L[6] + md.mod_amount[1] * mod_s_ * lfo1);
      b = SoftClip(b);
      lp_[1] += klp * (b - lp_[1]); b = lp_[1];
      hp_[1] += khp * (b - hp_[1]); b -= hp_[1];
      b = AllPass(line_[7], b, L[7], kap_loop);
      b = AllPass(line_[8], b, L[8], -kap_loop);
      line_[9].Write(b);
      float wet_r = b;

      wet_l += er_l;
      wet_r += er_r;

      // WIDTH (mid / side) then MIX.
      float wm = (wet_l + wet_r) * 0.5f;
      float ws = (wet_l - wet_r) * 0.5f * side_gain;
      float wet_gain = wet_s_ * fade_ * 1.6f;
      // Output soft limiter (digital 1.0 = +/-10 V at the jacks).
      lr[2 * n] = SoftClip(in_l * dry_s_ + (wm + ws) * wet_gain);
      lr[2 * n + 1] = SoftClip(in_r * dry_s_ + (wm - ws) * wet_gain);
    }

    if (fading_out_ && fade_ < 0.01f) {
      model_ = pending_model_;
      Allocate();
      size_s_ = -1.0f;
      fading_out_ = false;
    }
  }

 private:
  static inline float Sine(float phase) {
    // Cheap sine from a parabola (good enough for slow modulation).
    float x = phase * 2.0f - 1.0f;                       // -1..1
    float y = 4.0f * x * (1.0f - fabsf(x));              // parabola
    return -(0.775f * y + 0.225f * y * fabsf(y));
  }

  inline float ReadPre(float d) const {
    int32_t di = (int32_t)d;
    float frac = d - (float)di;
    int32_t r = pre_w_ - di;
    if (r < 0) r += kPreDelaySize;
    int32_t r2 = r - 1;
    if (r2 < 0) r2 += kPreDelaySize;
    float a = Decompress(pre_[r]);
    float b = Decompress(pre_[r2]);
    return a + (b - a) * frac;
  }

  // Schroeder all-pass, integer length (rounded).
  static inline float AllPass(Line& l, float x, float len, float k) {
    float d = l.Read((int32_t)len);
    float v = x + k * d;
    l.Write(v);
    return d - k * v;
  }
  // Same with a fractional (modulated) length.
  static inline float AllPassF(Line& l, float x, float len, float k) {
    float d = l.ReadF(len);
    float v = x + k * d;
    l.Write(v);
    return d - k * v;
  }

  // Splits the pool between the 10 lines of the current model, each one able
  // to reach the model's largest size factor (+ modulation headroom).
  void Allocate() {
    const ModelData& md = kModels[model_];
    int32_t offset = 0;
    for (int i = 0; i < 10; ++i) {
      float mod = (i == 0) ? md.mod_amount[0] * 2.0f : (i == 6) ? md.mod_amount[1] * 2.0f : (i == 9) ? md.mod_amount[2] * 2.0f : 0.0f;
      int32_t sz = (int32_t)((float)md.length[i] * md.size_max + mod * md.size_max * 2.0f) + 8;
      line_[i].buf = pool_ + offset;
      line_[i].size = sz;
      line_[i].w = 0;
      offset += sz;
    }
    pre_w_ = 0;
    Clear();
  }

  int16_t* pool_;
  int16_t* pre_;
  int32_t pre_w_;
  Line line_[10];
  Model model_, pending_model_;
  float lfo_phase_[2];
  float lp_[2], hp_[2];
  float size_s_, pre_s_, g_s_, send_s_, dry_s_, wet_s_, mod_s_, fade_;
  bool fading_out_;

 public:
  // Total pool use of a model (for the static check in the test program).
  static int32_t PoolUse(Model m) {
    const ModelData& md = kModels[m];
    int32_t total = 0;
    for (int i = 0; i < 10; ++i) {
      float mod = (i == 0) ? md.mod_amount[0] * 2.0f : (i == 6) ? md.mod_amount[1] * 2.0f : (i == 9) ? md.mod_amount[2] * 2.0f : 0.0f;
      total += (int32_t)((float)md.length[i] * md.size_max + mod * md.size_max * 2.0f) + 8;
    }
    return total;
  }
};

}  // namespace stereoreverb

#endif  // OCTAVIO_STEREO_REVERB_H_
