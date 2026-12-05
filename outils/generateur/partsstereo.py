# Octavio STEREO REVERB - stereo digital reverb (the reverb of Mutable Instruments Beads, extended), Eurorack 20 HP.
# Raspberry Pi Pico 2 (RP2350) + PCM1808 (24-bit ADC, I2S master, 12.288 MHz oscillator) + PCM5102A (DAC, PLL on BCK).
# 10 knobs : SIZE, DECAY, PRE-DELAY, MIX, DAMP, LOW CUT, DIFFUSION, WIDTH, MOD RATE, MOD DEPTH.
# MODEL button (HALL / PLATE / ROOM / BEADS, 4 LEDs), FREEZE button + LED, FREEZE gate, CLOCK (synced pre-delay).
# 8 CV inputs (SIZE, DECAY, PRE-DLY, DAMP, LO CUT, DIFF, MOD, MIX), IN L / IN R (R normalled to L), OUT L / OUT R.
import sys; sys.path.insert(0, "/home/claude/work")
from modbase import *

HP = 20
PANEL_W = 101.3
PANEL_H = 128.5
NAME = "STEREO REVERB"; TITLE = "STEREO REVERB"; REV = "0.1"; FOLDER = "STEREOREVERB"; PROJ = "octavio-stereoreverb"; SHORT = "stereoreverb"
DESC = "Stereo reverb (Beads reverb extended) : 4 models, size, decay, pre-delay, damp, low cut, diffusion, mod, width, freeze"
GRID = [(85, 92), (16, 92), (62, 92), (38, 92), (16, 52), (38, 52), (62, 52), (85, 52), (16, 74), (38, 74), (62, 74), (85, 74), (50, 40), (75, 40), (25, 40), (50, 100)]
J1A = (50.6, 62.0)
PLACE_PICO = True

cx = PANEL_W / 2
KX = (14.0, 38.4, 62.9, 87.3)
KY = (24.0, 47.5, 71.0)
JX = tuple(round(10.5 + i * 13.38, 2) for i in range(7))
JY = (93.0, 109.0)
POT10B = "POT-R09V-10K B (9 mm vertical)"
TACTMPN = "Bouton tactile 6 x 6 mm THT, tige haute 13 mm (passe la facade)"
LEDMPN = "LED 3 mm blanche diffuse"

power()

# ---------------------------------------------------------------- supplies for the digital part
SEC[0] = "5 V / 3.3 V (PICO + CODEC)"
add("U16", "AMS1117-5.0", "LDO", "Package_TO_SOT_SMD:SOT-223-3_TabPin2", "B", None, 0, {"1": "GND", "2": "+5V", "3": "+12V"}, "AMS1117-5.0 (SOT-223)")
C("10u 25V", "+5V", "GND", "X5R/X7R 1206", C1206); C("100n", "+5V", "GND")
add(nxt("D"), "B5819W", "D", SOD, "B", None, 0, {"1": "VSYS", "2": "+5V"}, "B5819W (Schottky 40 V 1 A) : protège si l'USB du Pico est branché")
R("10R", "+5V", "+5VA"); C("10u 25V", "+5VA", "GND", "X5R/X7R 1206", C1206); C("100n", "+5VA", "GND")
add("U17", "AMS1117-3.3", "LDO", "Package_TO_SOT_SMD:SOT-223-3_TabPin2", "B", None, 0, {"1": "GND", "2": "+3V3A", "3": "+5V"}, "AMS1117-3.3 (SOT-223) : 3,3 V propre du codec")
C("10u 25V", "+3V3A", "GND", "X5R/X7R 1206", C1206); C("100n", "+3V3A", "GND")

SEC[0] = "RASPBERRY PI PICO 2"
add("A1", "Pico 2", "PICO", "octavio_mu:RaspberryPi_Pico_Headers", "B", None, 0, {
    "1": None, "2": None, "3": "GND", "4": "MUXA", "5": "MUXB", "6": "MUXC", "7": None, "8": "GND",
    "9": "BTN_MODEL", "10": "BTN_FRZ", "11": "GATE_FRZ", "12": "GATE_CLK", "13": "GND",
    "14": "LED_HALL", "15": "LED_PLATE", "16": "LED_ROOM", "17": "LED_BEADS", "18": "GND",
    "19": "XSMT", "20": "ADC_DOUT", "21": "BCK", "22": "LRCK", "23": "GND", "24": "DAC_DIN", "25": None,
    "26": "LED_FRZ", "27": None, "28": "GND", "29": None, "30": None, "31": "ADC0", "32": "ADC1", "33": "GND",
    "34": "ADC2", "35": None, "36": "+3V3", "37": None, "38": "GND", "39": "VSYS", "40": None},
    "Raspberry Pi Pico 2 (RP2350) sur 2 barrettes femelles 1x20 2,54 mm")

# ---------------------------------------------------------------- audio clock + converters
SEC[0] = "CLOCK 12.288 MHz"
add("U12", "12.288MHz", "OSC", "octavio_mu:Oscillator_3225_4Pin_3.2x2.5mm", "B", None, 0,
    {"1": "+3V3A", "2": "GND", "3": "OSC_OUT", "4": "+3V3A"}, "Oscillateur CMOS 12,288 MHz 3,3 V, boitier 3225 (horloge audio 256 x 48 kHz)")
C("100n", "+3V3A", "GND")
R("33R", "OSC_OUT", "SCKI")

SEC[0] = "ADC PCM1808 (I2S MASTER)"
add("U10", "PCM1808", "PCM1808", "Package_SO:TSSOP-14_4.4x5mm_P0.65mm", "B", None, 0, {
    "13": "VINL", "14": "VINR", "1": "VREF", "6": "SCKI", "10": "+3V3A", "11": "+3V3A", "12": "GND",
    "9": "ADC_DOUT_S", "8": "BCK_S", "7": "LRCK_S", "3": "+5VA", "4": "+3V3A", "2": "GND", "5": "GND"},
    "PCM1808PWR (ADC 24 bits, MD1 = MD0 = 1 : maitre 256 fs, FMT = 0 : I2S)")
C("100n", "VREF", "GND"); C("10u 25V", "VREF", "GND", "X5R/X7R 1206", C1206)
C("100n", "+5VA", "GND"); C("100n", "+3V3A", "GND")
R("33R", "ADC_DOUT_S", "ADC_DOUT"); R("33R", "BCK_S", "BCK"); R("33R", "LRCK_S", "LRCK")

SEC[0] = "DAC PCM5102A"
add("U11", "PCM5102A", "PCM5102A", "Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm", "B", None, 0, {
    "14": "DAC_DIN", "13": "BCK", "15": "LRCK", "12": "GND", "17": "XSMT", "11": "GND", "10": "GND", "16": "GND",
    "2": "CAPP", "4": "CAPM", "6": "DAC_L", "7": "DAC_R", "5": "VNEG", "18": "LDOO",
    "8": "+3V3A", "1": "+3V3A", "20": "+3V3A", "9": "GND", "3": "GND", "19": "GND"},
    "PCM5102APWR (DAC 32 bits, SCK a la masse : PLL interne sur BCK)")
C("2u2", "CAPP", "CAPM", "X7R 0603 10 V"); C("2u2", "VNEG", "GND", "X7R 0603 10 V"); C("2u2", "LDOO", "GND", "X7R 0603 10 V")
C("100n", "+3V3A", "GND"); C("100n", "+3V3A", "GND"); C("100n", "+3V3A", "GND")
C("10u 25V", "+3V3A", "GND", "X5R/X7R 1206", C1206)
R("10k", "XSMT", "GND")                                  # muted until the firmware runs
R("470R", "DAC_L", "DLF"); C("2n2 C0G", "DLF", "GND", "C0G/NP0 0603")
R("470R", "DAC_R", "DRF"); C("2n2 C0G", "DRF", "GND", "C0G/NP0 0603")

# ---------------------------------------------------------------- audio in / out
SEC[0] = "AUDIO IN (+/-9.4 V -> 3 Vpp)"
opamp("GND", "ILN", "ILO"); R("100k", "INL_J", "ILN"); R("16k", "ILN", "ILO"); C("100p C0G", "ILN", "ILO", "C0G/NP0 0603")
C("2u2", "ILO", "VINL", "X7R 0603 25 V")
opamp("GND", "IRN", "IRO"); R("100k", "INR_J", "IRN"); R("16k", "IRN", "IRO"); C("100p C0G", "IRN", "IRO", "C0G/NP0 0603")
C("2u2", "IRO", "VINR", "X7R 0603 25 V")

SEC[0] = "AUDIO OUT (2.1 Vrms -> +/-8.9 V)"
opamp("GND", "OLN", "OLO"); R("10k", "DLF", "OLN"); R("30k", "OLN", "OLO"); C("100p C0G", "OLN", "OLO", "C0G/NP0 0603")
R("1k", "OLO", "OUTL_J")
opamp("GND", "ORN", "ORO"); R("10k", "DRF", "ORN"); R("30k", "ORN", "ORO"); C("100p C0G", "ORN", "ORO", "C0G/NP0 0603")
R("1k", "ORO", "OUTR_J")

# ---------------------------------------------------------------- CV inputs : V_adc = 1.63 V - 0.15 x V_cv
SEC[0] = "CV INPUTS (8x)"
R("10k", "+3V3", "CVREF"); R("7k5", "CVREF", "GND"); C("100n", "CVREF", "GND")
CVS = ["SIZE", "DECAY", "PRE", "DAMP", "LOCUT", "DIFF", "MOD", "MIX"]
for n in CVS:
    opamp("CVREF", f"CVN_{n}", f"CVO_{n}")
    R("100k", f"CVJ_{n}", f"CVN_{n}"); R("15k", f"CVN_{n}", f"CVO_{n}")
    R("1k", f"CVO_{n}", f"CV_{n}"); C("10n", f"CV_{n}", "GND")
    add(nxt("D"), "BAT54S", "BAT54S", SOT23, "B", None, 0, {"1": "GND", "2": "+3V3", "3": f"CV_{n}"}, "BAT54S (ecreteur 0 / 3,3 V)")

# ---------------------------------------------------------------- knobs + multiplexers
SEC[0] = "KNOBS"
KNOBS = [("RV1", "P_SIZE", (KX[0], KY[0])), ("RV2", "P_DECAY", (KX[1], KY[0])), ("RV3", "P_PRE", (KX[2], KY[0])), ("RV4", "P_MIX", (KX[3], KY[0])),
         ("RV5", "P_DAMP", (KX[0], KY[1])), ("RV6", "P_LOCUT", (KX[1], KY[1])), ("RV7", "P_DIFF", (KX[2], KY[1])), ("RV8", "P_WIDTH", (KX[3], KY[1])),
         ("RV9", "P_MODRATE", (KX[0], KY[2])), ("RV10", "P_MODDEPTH", (KX[1], KY[2]))]
for ref, net, pos in KNOBS:
    pot(ref, "10k B", pos, "GND", net, "+3V3", POT10B)

SEC[0] = "MULTIPLEXERS (74HC4051)"
def mux(ref, ys, z):
    pins = {"11": "MUXA", "10": "MUXB", "9": "MUXC", "3": z, "6": "GND", "16": "+3V3", "7": "GND", "8": "GND"}
    for pin, n in zip(("13", "14", "15", "12", "1", "5", "2", "4"), ys):
        pins[pin] = n
    add(ref, "74HC4051", "MUX8", SOIC16, "B", None, 0, pins, "74HC4051D (multiplexeur 8 voies)")
    C("100n", "+3V3", "GND")
mux("U13", ["P_SIZE", "P_DECAY", "P_PRE", "P_MIX", "P_DAMP", "P_LOCUT", "P_DIFF", "P_WIDTH"], "ADC0")
mux("U14", ["P_MODRATE", "P_MODDEPTH", "CV_SIZE", "CV_DECAY", "CV_PRE", "CV_DAMP", "CV_LOCUT", "CV_DIFF"], "ADC1")
mux("U15", ["CV_MOD", "CV_MIX", "GND", "GND", "GND", "GND", "GND", "GND"], "ADC2")

# ---------------------------------------------------------------- gates, buttons, LEDs
SEC[0] = "FREEZE + CLOCK INPUTS"
for n, net in (("FRZ", "GATE_FRZ"), ("CLK", "GATE_CLK")):
    R("100k", f"G{n}_J", f"QB_{n}"); R("100k", f"QB_{n}", "GND"); D("GND", f"QB_{n}")
    add(nxt("Q"), "MMBT3904", "NPN", SOT23, "B", None, 0, {"1": f"QB_{n}", "2": "GND", "3": net}, "MMBT3904 (inverseur : porte haute -> GPIO bas)")
    R("10k", "+3V3", net)

SEC[0] = "BUTTONS + LEDS"
BTN_MODEL = (KX[2], 76.0)
BTN_FRZ = (KX[3], 76.0)
LED_Y = 66.0
LEDS_X = (KX[2] - 9.0, KX[2] - 3.0, KX[2] + 3.0, KX[2] + 9.0)
add("SW1", "MODEL", "TACT", "octavio_mu:Tactile_6mm_THT_Panel", "F", BTN_MODEL, 0, {"1": "BTN_MODEL", "2": "BTN_MODEL", "3": "GND", "4": "GND"}, TACTMPN)
add("SW2", "FREEZE", "TACT", "octavio_mu:Tactile_6mm_THT_Panel", "F", BTN_FRZ, 0, {"1": "BTN_FRZ", "2": "BTN_FRZ", "3": "GND", "4": "GND"}, TACTMPN)
for i, net in enumerate(("LED_HALL", "LED_PLATE", "LED_ROOM", "LED_BEADS")):
    led(f"D{20 + i}", (LEDS_X[i], LED_Y), net, LEDMPN, "1k")
led("D24", (KX[3], LED_Y), "LED_FRZ", LEDMPN, "1k")

# ---------------------------------------------------------------- jacks
SEC[0] = "JACKS"
CVLAB = [("SIZE", "SIZE"), ("DECAY", "DECAY"), ("PRE-DLY", "PRE"), ("DAMP", "DAMP"), ("LO CUT", "LOCUT"), ("DIFF", "DIFF"), ("MOD", "MOD")]
for i, (lab, n) in enumerate(CVLAB):
    jack(f"J{2 + i}", lab, (JX[i], JY[0]), f"CVJ_{n}", "GND")
ROW2 = [("MIX", "CVJ_MIX", "GND"), ("FREEZE", "GFRZ_J", "GND"), ("CLOCK", "GCLK_J", "GND"),
        ("IN L", "INL_J", "GND"), ("IN R", "INR_J", "INL_J"), ("OUT L", "OUTL_J", None), ("OUT R", "OUTR_J", None)]
for i, (lab, t, tn) in enumerate(ROW2):
    jack(f"J{9 + i}", lab, (JX[i], JY[1]), t, tn)

BLOCKS = finish()

NOTES = ["- Pico 2 (RP2350) : firmware Arduino dans firmware/octavio_stereoreverb (coeur arduino-pico).",
         "- Horloge : oscillateur 12,288 MHz -> PCM1808 en maitre 256 fs (48 kHz) ; le Pico et le PCM5102A sont esclaves de BCK / LRCK.",
         "- Niveaux : entree +/-9,4 V = pleine echelle ADC ; sortie pleine echelle DAC = +/-8,9 V (gain global ~ -0,5 dB).",
         "- Les etages d'entree et de sortie inversent : le firmware remet la polarite.",
         "- CV : V_adc = 1,63 V - 0,15 x V_cv ; calibration : tenir MODEL + FREEZE a la mise sous tension, rien de branche.",
         "- IN R est normalise sur IN L (mono -> stereo).",
         "- -12V = bande rouge du cable."]

def panel_art(T, knob_scale, TICKS):
    NUM = ["0", "", "4", "6", "", "10"]
    knobs = [("SIZE", KX[0], KY[0], NUM, None), ("DECAY", KX[1], KY[0], NUM, None), ("PRE-DELAY", KX[2], KY[0], NUM, ("0", "0.5s")),
             ("MIX", KX[3], KY[0], [""] * 11, ("DRY", "WET")),
             ("DAMP", KX[0], KY[1], [""] * 6, ("DARK", "OPEN")), ("LOW CUT", KX[1], KY[1], [""] * 6, ("20", "1k")),
             ("DIFFUSION", KX[2], KY[1], NUM, None), ("WIDTH", KX[3], KY[1], [""] * 6, ("MONO", "WIDE")),
             ("MOD RATE", KX[0], KY[2], NUM, None), ("MOD DEPTH", KX[1], KY[2], NUM, None)]
    for (lab, x, y, sc, ends) in knobs:
        T(lab, x, y - 11.0, 0.75, 0.13)
        if ends:
            scale(T, TICKS, x, y, [""] * len(sc), r1=6.0, r2=6.8 if len(sc) > 6 else 7.0)
            T(ends[0], x - 7.2, y + 8.6, 0.6, 0.12); T(ends[1], x + 7.2, y + 8.6, 0.6, 0.12)
        else:
            scale(T, TICKS, x, y, sc)
    T("MODEL", KX[2], KY[2] - 11.0, 0.75, 0.13)
    for lx, lab in zip(LEDS_X, ("HALL", "PLATE", "ROOM", "BEADS")):
        T(lab, lx, LED_Y - 3.6, 0.5, 0.1)
    T("FREEZE", KX[3], KY[2] - 11.0, 0.75, 0.13)
    for i, (lab, n) in enumerate(CVLAB):
        T(lab, JX[i], JY[0] - 6.0, 0.75, 0.13)
    for i, (lab, t, tn) in enumerate(ROW2):
        T(lab, JX[i], JY[1] - 6.0, 0.75, 0.13)

DIV = [(1.2, 81.5, PANEL_W - 1.2, 81.5), (1.2, 100.7, PANEL_W - 1.2, 100.7), (44.0, 100.7, 44.0, 116.5)]
