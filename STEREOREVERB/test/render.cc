// Desktop test for the STEREO REVERB engine : renders demo WAV files for each
// model, measures RT60 / levels, and runs a stress test with random settings.
//   g++ -O2 -std=c++11 -I../firmware/octavio_stereoreverb render.cc -o render && ./render
#include <stdio.h>
#include <stdlib.h>
#include <vector>
#include <chrono>
#include "stereo_reverb.h"

using namespace stereoreverb;

static int16_t pool[kPoolSize];
static int16_t pre[kPreDelaySize];

static void WriteWav(const char* name, const std::vector<float>& lr) {
  FILE* f = fopen(name, "wb");
  uint32_t n = lr.size(), bytes = n * 2, sr = 48000, br = sr * 4;
  fwrite("RIFF", 1, 4, f); uint32_t s = 36 + bytes; fwrite(&s, 4, 1, f);
  fwrite("WAVEfmt ", 1, 8, f); uint32_t x = 16; fwrite(&x, 4, 1, f);
  uint16_t fmt = 1, ch = 2, ba = 4, bits = 16;
  fwrite(&fmt, 2, 1, f); fwrite(&ch, 2, 1, f); fwrite(&sr, 4, 1, f); fwrite(&br, 4, 1, f);
  fwrite(&ba, 2, 1, f); fwrite(&bits, 2, 1, f);
  fwrite("data", 1, 4, f); fwrite(&bytes, 4, 1, f);
  for (float v : lr) { int16_t q = Compress(v * 0.9f); fwrite(&q, 2, 1, f); }
  fclose(f);
}

static Parameters Default() {
  Parameters p;
  p.size = 0.6f; p.decay = 0.55f; p.pre_delay = 0.2f; p.damp = 0.6f; p.low_cut = 0.15f;
  p.diffusion = 0.7f; p.mod_rate = 0.3f; p.mod_depth = 0.4f; p.width = 0.5f; p.mix = 0.5f;
  p.freeze = false; p.clock_period = 0.0f;
  return p;
}

// Test material : a few plucked notes and a snare-like hit, in stereo.
static std::vector<float> Material(float seconds) {
  size_t n = (size_t)(seconds * 48000);
  std::vector<float> s(n * 2, 0.0f);
  const float notes[4] = { 220.0f, 277.18f, 329.63f, 440.0f };
  for (int k = 0; k < 4; ++k) {
    size_t t0 = (size_t)(k * 0.35f * 48000);
    float ph = 0.0f;
    for (size_t i = 0; i < 30000 && t0 + i < n; ++i) {
      ph += notes[k] / 48000.0f; if (ph > 1) ph -= 1;
      float env = expf(-(float)i / 6000.0f);
      float v = (2 * ph - 1) * env * 0.5f;
      s[2 * (t0 + i)] += v * (k & 1 ? 0.4f : 1.0f);
      s[2 * (t0 + i) + 1] += v * (k & 1 ? 1.0f : 0.4f);
    }
  }
  size_t t1 = (size_t)(1.6f * 48000);
  uint32_t r = 1;
  for (size_t i = 0; i < 8000 && t1 + i < n; ++i) {
    r = r * 1664525u + 1013904223u;
    float nz = ((r >> 9) / 4194304.0f - 1.0f) * expf(-(float)i / 1500.0f) * 0.6f;
    s[2 * (t1 + i)] += nz; s[2 * (t1 + i) + 1] += nz;
  }
  return s;
}

static void Run(Reverb& rv, const Parameters& p, std::vector<float>& lr) {
  for (size_t i = 0; i + 64 <= lr.size(); i += 64) rv.Process(p, &lr[i], 32);
}

int main() {
  const char* names[4] = { "hall", "plate", "room", "beads" };
  printf("pool : %d samples available\n", kPoolSize);
  for (int m = 0; m < 4; ++m) printf("  %-6s uses %6d\n", names[m], Reverb::PoolUse((Model)m));

  Reverb rv;
  rv.Init(pool, pre);

  for (int m = 0; m < 4; ++m) {
    // Demo file.
    rv.set_model((Model)m);
    Parameters p = Default();
    std::vector<float> warm(48000 * 2, 0.0f); Run(rv, p, warm);   // let the model switch happen
    std::vector<float> s = Material(7.0f);
    Run(rv, p, s);
    char fn[64]; snprintf(fn, sizeof fn, "stereoreverb-%s.wav", names[m]);
    WriteWav(fn, s);
    float peak = 0; for (float v : s) peak = fmaxf(peak, fabsf(v));

    // RT60 : impulse, 100 % wet, measure the energy decay (-5 .. -35 dB, x2).
    rv.Clear();
    Parameters q = Default(); q.mix = 1.0f; q.pre_delay = 0.0f; q.mod_depth = 0.0f; if (getenv("DAMP")) q.damp = atof(getenv("DAMP"));
    float rts[3];
    float decays[3] = { 0.2f, 0.55f, 0.85f };
    for (int d = 0; d < 3; ++d) {
      q.decay = decays[d];
      std::vector<float> w(48000 * 2, 0.0f); Run(rv, q, w);          // settle the ramps
      rv.Clear();
      size_t n = 48000 * 40;
      std::vector<float> ir(n * 2, 0.0f);
      { uint32_t r = 3; for (size_t i = 0; i < 4800; ++i) { r = r * 1664525u + 1013904223u; ir[2*i] = ir[2*i+1] = ((r >> 9) / 4194304.0f - 1.0f) * 0.5f; } }
      Run(rv, q, ir);
      std::vector<double> e(n); double acc = 0;
      for (size_t i = n; i-- > 0;) { acc += ir[2 * i] * ir[2 * i] + ir[2 * i + 1] * ir[2 * i + 1]; e[i] = acc; }
      double e0 = e[4800]; size_t i5 = 0, i35 = 0;
      for (size_t i = 4800; i < n; ++i) { double db = 10 * log10(e[i] / e0 + 1e-30); if (!i5 && db < -5) i5 = i; if (!i35 && db < -35) { i35 = i; break; } }
      rts[d] = i35 ? 2.0f * (i35 - i5) / 48000.0f : -1.0f;
    }
    printf("%-6s demo peak %.2f | RT60 decay 0.2 / 0.55 / 0.85 : %.2f s / %.2f s / %.2f s\n",
           names[m], peak, rts[0], rts[1], rts[2]);
  }

  // Freeze : feed material, freeze, check the tail holds for 20 s.
  {
    rv.set_model(MODEL_HALL);
    Parameters p = Default(); p.mix = 1.0f;
    std::vector<float> w(48000 * 2, 0.0f); Run(rv, p, w);
    std::vector<float> s = Material(2.0f); Run(rv, p, s);
    p.freeze = true;
    std::vector<float> f(48000 * 2 * 20, 0.0f);
    for (size_t i = 0; i < f.size(); i += 2) f[i] = f[i + 1] = 0.3f * sinf(i * 0.01f); // input must be ignored
    Run(rv, p, f);
    double a = 0, b = 0;
    for (size_t i = 0; i < 48000 * 2; ++i) a += f[i] * f[i];
    for (size_t i = f.size() - 48000 * 2; i < f.size(); ++i) b += f[i] * f[i];
    printf("freeze : level after 19 s vs first second = %.1f dB\n", 10 * log10(b / a));
    std::vector<float> demo = Material(2.0f);
  }

  // Clock-synced pre-delay : 120 BPM quarter = 0.5 s ; knob 0.6 -> 1/4 -> 125 ms.
  {
    rv.set_model(MODEL_BEADS);
    Parameters p = Default(); p.mix = 1.0f; p.pre_delay = 0.5f; p.clock_period = 0.5f; p.mod_depth = 0;
    p.diffusion = 0.0f; p.low_cut = 0;
    std::vector<float> w(48000 * 2 * 3, 0.0f); Run(rv, p, w);
    rv.Clear();
    std::vector<float> ir(48000 * 2, 0.0f); ir[0] = ir[1] = 0.5f; Run(rv, p, ir);
    size_t first = 0; for (size_t i = 0; i < ir.size(); i += 2) if (fabsf(ir[i]) > 1e-4f) { first = i / 2; break; }
    printf("clock sync : first wet sample at %.1f ms (expected >= 125 ms)\n", first / 48.0f);
  }

  // Stress test : random settings, model changes, hot input.
  {
    srand(7); float peak = 0; bool bad = false;
    std::vector<float> buf(64);
    Parameters p = Default();
    for (int blk = 0; blk < 48000 * 60 / 32; ++blk) {
      if (blk % 300 == 0) {
        float* v[] = { &p.size, &p.decay, &p.pre_delay, &p.damp, &p.low_cut, &p.diffusion, &p.mod_rate, &p.mod_depth, &p.width, &p.mix };
        for (float* x : v) *x = rand() / (float)RAND_MAX;
        p.freeze = (rand() % 5) == 0;
        if (rand() % 4 == 0) rv.set_model((Model)(rand() % 4));
      }
      for (int i = 0; i < 64; ++i) buf[i] = ((rand() / (float)RAND_MAX) * 2 - 1) * 1.2f;
      rv.Process(p, buf.data(), 32);
      for (float x : buf) { if (!(x == x)) bad = true; peak = fmaxf(peak, fabsf(x)); }
    }
    printf("stress 60 s random : peak %.2f, NaN %s\n", peak, bad ? "YES" : "no");
  }

  // Speed (desktop, only a relative figure).
  {
    Parameters p = Default(); std::vector<float> buf(64, 0.1f);
    auto t0 = std::chrono::steady_clock::now();
    for (int i = 0; i < 48000 * 20 / 32; ++i) rv.Process(p, buf.data(), 32);
    double s = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    printf("speed : 20 s of audio in %.3f s on this computer\n", s);
  }
  return 0;
}
