# Octavio BRASS - octave-up fuzz + formant filter after the Maestro Brass Master (1970s guitar pedal), Eurorack 8 HP.
# The pedal circuit is kept as is (discrete transistors on a 9 V rail, 10k CT : 10k CT transformer, twin-T formant
# filter around a Darlington). Eurorack additions : 9 V regulator, input level + /19 attenuator (10 Vpp -> guitar level),
# BRASS 1 / 2 selected by a CD4053 driven by a toggle, output buffer on +/-12 V with a gain trimmer.
import sys; sys.path.insert(0, "/home/claude/work")
from modbase import *
from kicadgen import FP, _tht, _rect

HP = 8
PANEL_W = 40.3
PANEL_H = 128.5
NAME = "BRASS"; TITLE = "BRASS"; REV = "0.1"; FOLDER = "BRASS"; PROJ = "octavio-brass"; SHORT = "brass"
DESC = "Octave-up fuzz + formant filter after the Maestro Brass Master : INPUT, SENSITIVITY, BASS, BRASS, HARMONICS, BRASS 1/2"
GRID = [(31, 62), (20, 60), (10, 38)]
J1A = (20.15, 36.0)

cx = PANEL_W / 2
INK, SENSK = (10.6, 22.0), (29.7, 22.0)
BASSK, BRASSK = (10.6, 53.0), (29.7, 53.0)
HARMSW, BSW = (10.6, 76.0), (29.7, 76.0)
JY = 110.0
JIN, JOUT = (10.1, JY), (30.2, JY)
XFP = (cx, 93.0)
POT100 = "POT-R09V-100K (9 mm vertical, B100k)"
POT10 = "POT-R09V-10K B (9 mm vertical)"
POT10A = "POT-R09V-10K A (9 mm vertical, log)"
NPN = "BC850C (SOT-23, hFE 420-800, remplace le 2N3391)"
TFP = "octavio_mu:Transformer_Xicon_42TM"
FP[TFP] = dict(
    pads=[_tht("1", -10.0, -6.35, 2.2, 1.1, "rect"), _tht("2", -10.0, 0, 2.2, 1.1), _tht("3", -10.0, 6.35, 2.2, 1.1),
          _tht("4", 10.0, 6.35, 2.2, 1.1), _tht("5", 10.0, 0, 2.2, 1.1), _tht("6", 10.0, -6.35, 2.2, 1.1)],
    gfx=_rect(-11.0, -7.5, 11.0, 7.5, "SilkS") + _rect(-11.0, -7.5, 11.0, 7.5, "Fab"), attr="through_hole", ref_y=-8.6)

def Q(b, c, e, mpn=NPN, val="BC850C"):
    add(nxt("Q"), val, "NPN", SOT23, "B", None, 0, {"1": b, "2": e, "3": c}, mpn)

power()

SEC[0] = "9 V REGULATOR (pedal rail) + 8 V"
add("U1", "LM317", "LDO", "Package_TO_SOT_SMD:SOT-223-3_TabPin2", "B", None, 0, {"1": "ADJ", "2": "V9", "3": "+12V"},
    "LM317DCYR (TI, SOT-223) : 1 = ADJ, 2 = OUT, 3 = IN")
R("120", "V9", "ADJ"); R("750", "ADJ", "GND")          # 1.25 x (1 + 750/120) = 9.06 V
C("10u 25V", "V9", "GND", "X5R/X7R 1206", C1206)
R("820", "V9", "V8"); C("10u 25V", "V8", "GND", "X5R/X7R 1206", C1206)   # R32 / C17

SEC[0] = "INPUT (Eurorack level -> guitar level)"
pot("RV1", "100k B", INK, "GND", "INW", "INJ", POT100)
R("100k", "INW", "AIN"); R("5k6", "AIN", "GND")         # /19 : 10 Vpp -> 0.5 Vpp
R("1M5", "AIN", "GND")                                  # R1
C("100n", "AIN", "B1", "X7R 0603")                       # C1

SEC[0] = "Q1 PREAMP + BASS (dry)"
Q("B1", "Q1C", "E1")
R("150k", "Q1C", "B1"); R("150k", "B1", "GND"); R("12k", "V9", "Q1C"); R("390", "E1", "GND")   # R3 R2 R4 R5
C("1u", "E1", "BASSIN", "X7R 0805 25 V", C0805)          # C2
pot("RV3", "10k A", BASSK, "GND", "BASSW", "BASSIN", POT10A)
R("10k", "BASSW", "MIX")                                # R9

SEC[0] = "SENSITIVITY + Q4 FUZZ"
C("100n", "Q1C", "SENSIN", "X7R 0603")                   # C3
pot("RV2", "10k B", SENSK, "GND", "SENSW", "SENSIN", POT10)
C("100n", "SENSW", "B4", "X7R 0603")                     # C5
Q("B4", "Q4C", "E4")
R("1M5", "Q4C", "B4"); R("12k", "V9", "Q4C"); R("150", "E4", "GND")    # R12 R13 R15
C("47n", "Q4C", "GND", "X7R 0603")                       # C7

SEC[0] = "Q5 PHASE SPLITTER + DIODE RING + TRANSFORMER (octave up)"
Q("Q4C", "Q5C", "E5")
R("2k2", "V9", "Q5C"); R("2k2", "E5", "GND")            # R14 R17
C("1u", "Q5C", "DT", "X7R 0805 25 V", C0805)             # C9
C("1u", "E5", "DB", "X7R 0805 25 V", C0805)              # C8
D("DL", "DT"); D("DB", "DL"); D("DR", "DB"); D("DT", "DR")   # D1 D2 D3 D4 (1N914 -> 1N4148W)
add("T1", "42TM018", "XFMR", TFP, "B", XFP, 0, {"1": "DL", "2": "DB", "3": "DR", "4": "SEC", "5": None, "6": "GND"},
    "Xicon 42TM018-RC (10k CT : 10k CT, Mouser 42TM018-RC) - a souder a la main")
C("10n", "SEC", "GND", "C0G/NP0 0603")                   # C11
C("100n", "SEC", "B6", "X7R 0603")                       # C10

SEC[0] = "Q6 BUFFER + HARMONICS"
Q("B6", "V9", "E6")
R("220k", "V9", "B6"); R("220k", "B6", "GND"); R("2k2", "E6", "GND")   # R18 R19 R21
R("82k", "B6", "HO")                                    # R20
add("SW1", "HARMONICS", "SPDT", TOG, "F", HARMSW, 0, {"1": "BRJ", "2": "HO", "3": None}, TOGMPN + " : haut = HIGH (R20 branchee), bas = LOW")

SEC[0] = "FORMANT FILTER (twin-T around Q7) + BRASS 1 / 2 SWITCH"
C("10n", "E6", "M", "C0G/NP0 0603")                      # C12
C("4n7", "U", "N13", "C0G/NP0 0603")                     # C13
C("4n7", "N13", "QB", "C0G/NP0 0603")                    # C14
add("U2", "CD4053", "CD4053", SOIC16, "B", None, 0,
    {"12": "XA", "13": "XB", "14": "E6", "2": "YA", "1": "YB", "15": "U", "5": "ZA", "3": "ZB", "4": "QB",
     "11": "CTRL", "10": "CTRL", "9": "CTRL", "6": "GND", "16": "+12V", "7": "GND", "8": "GND"},
    "CD4053BM96 (TI, SOIC-16) : 3 inverseurs analogiques = Sw3a/b/c du pedalier")
C("100n", "+12V", "GND")
R("3k3", "XA", "N13"); R("22k", "XB", "N13")            # R23 (BRASS 1) / R22 (BRASS 2)
R("6k8", "YA", "M"); R("47k", "YB", "M")                # R25 / R24
R("6k8", "ZA", "M"); R("47k", "ZB", "M")                # R27 / R26
Q("QB", "QC", "E7", "MMBTA14 (SOT-23, Darlington, remplace le 2N5308)", "MMBTA14")
R("1k", "E7", "GND"); R("47k", "V9", "QC"); R("1M5", "QC", "QB")      # R29 R31 R30
C("47n", "QC", "U", "C0G/NP0 1206", C1206)               # C15
R("150k", "U", "BRJ")                                   # R28
pot("RV4", "10k A", BRASSK, "GND", "BRW", "BRJ", POT10A)
R("10k", "BRW", "MIX")                                  # R10

SEC[0] = "BRASS 1 / 2 : TOGGLE"
add("SW2", "BRASS 1/2", "SPDT", TOG, "F", BSW, 0, {"1": "+12V", "2": "TOGV", "3": "GND"}, TOGMPN + " : haut = BRASS 2, bas = BRASS 1")
R("10k", "TOGV", "CTRL")

SEC[0] = "MIX + OUTPUT STAGE (Q2 / Q3 on 8 V) + EURORACK BUFFER"
C("1u", "MIX", "B2", "X7R 0805 25 V", C0805)             # C4
Q("B2", "Q2C", "E2")
R("470k", "Q2C", "B2"); R("10k", "V8", "Q2C"); R("470", "E2", "GND")   # R6 R7 R8
Q("Q2C", "V8", "E3")
R("4k7", "E3", "GND")                                   # R11
C("1u", "E3", "OUTA", "X7R 0805 25 V", C0805)            # C6
R("1M5", "OUTA", "GND")                                 # R16
opamp("OUTA", "FB", "OUTO")
R("10k", "FB", "GND")
add("RV5", "20k", "TRIM", TRIM, "B", None, 0, {"1": "FB", "2": "OUTO", "3": None}, "Bourns 3314J-1-203E (OUT GAIN x1 a x3)")
C("100p C0G", "FB", "OUTO", "C0G/NP0 0603")
R("1k", "OUTO", "OUTJ")

SEC[0] = "JACKS"
jack("J2", "IN", JIN, "INJ")
jack("J3", "OUT", JOUT, "OUTJ")

BLOCKS = finish(first_u=3)

NOTES = ["- Circuit du Maestro Brass Master (replique GGG 2009) garde tel quel sur un rail de 9 V (LM317 depuis +12 V) ; etage de sortie Q2/Q3 sur 8 V (820 ohms + 10 uF).",
         "- 2N3391 -> BC850C, 2N5308 -> MMBTA14, 1N914 -> 1N4148W, electrolytiques 1 uF -> ceramique X7R, 4n7 / 10n / 47n du filtre en C0G.",
         "- Entree : INPUT (100k) puis diviseur 100k / 5k6 (/19) : 10 Vpp Eurorack -> ~0,5 Vpp, le niveau d'une guitare.",
         "- Q5 dephaseur + anneau de diodes + transfo 10k CT : redressement double alternance = octave au-dessus (le son 'cuivre').",
         "- Filtre double-T autour de Q7 (Darlington) : BRASS 1 = 3k3 / 6k8 / 6k8 (~5 kHz), BRASS 2 = 22k / 47k / 47k (~720 Hz).",
         "- Le 3PDT Sw3 est remplace par un CD4053 commande par l'inverseur SPDT BRASS 1/2 (0 / +12 V).",
         "- HARMONICS HIGH : R20 82k ajoute le signal d'octave brut (avant filtre) a la sortie BRASS.",
         "- Sortie : tampon TL074 avec RV5 OUT GAIN (x1 a x3), a regler pour ~10 Vpp avec BASS et BRASS au maximum.",
         "- T1 : Xicon 42TM018-RC, a souder a la main (fils souples). -12V = bande rouge du cable."]

# Text sizes : textsize.py maps 0.85 -> 1.9 mm (sections), 0.75 -> 1.6 mm (labels), 0.8 -> 1.4 mm (numbers)
SEC_S, LAB_S, NUM_S = 0.85, 0.75, 0.8
def panel_art(T, knob_scale, TICKS):
    labs = ["0", "", "4", "6", "", "10"]
    for (lab, (x, y)) in (("INPUT", INK), ("DRIVE", SENSK), ("BASS", BASSK), ("BRASS ", BRASSK)):
        T(lab, x, y - 12.4, SEC_S)
        scale(T, TICKS, x, y, labs, r_num=10.0, size=NUM_S)
    T("VOLUME", cx, 37.0, SEC_S)
    T("HARMONICS", HARMSW[0] + 0.8, HARMSW[1] - 10.0, SEC_S)
    T("HIGH", HARMSW[0] + 7.6, HARMSW[1] - 3.2, LAB_S); T("LOW", HARMSW[0] + 7.2, HARMSW[1] + 3.2, LAB_S)
    T("BRASS ", BSW[0], BSW[1] - 10.0, SEC_S)
    T("2", BSW[0] + 5.6, BSW[1] - 3.2, LAB_S); T("1", BSW[0] + 5.6, BSW[1] + 3.2, LAB_S)
    for (lab, (x, y)) in (("IN", JIN), ("OUT", JOUT)):
        T(lab, x, y - 6.6, LAB_S)

DIV = [(1.2, 34.0, PANEL_W - 1.2, 34.0), (1.2, 62.5, PANEL_W - 1.2, 62.5), (1.2, 98.0, PANEL_W - 1.2, 98.0)]
