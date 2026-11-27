# ocTavio 902 VCA - 5U / MU (dotcom) - through-hole version, +/-15 V
# Same circuit as the Eurorack rev 0.7, values recomputed for +/-15 V, every part through-hole.
# Panel jacks and pots are panel-mounted and wired to the board (2-pin / 3-pin headers), like dotcom.
NAME, REV = "902 VCA 5U", "5U-0.1"
P = []
SEC = ["POWER"]
R = "octavio_5u:R_Axial_P7.62"
DO35 = "octavio_5u:D_DO35_P7.62"
DO41 = "octavio_5u:D_DO41_P10.16"
CC = "octavio_5u:C_Disc_P5.08"
CE = "octavio_5u:CP_Radial_D5_P2.0"
DIP14 = "octavio_5u:DIP14"
DIP8 = "octavio_5u:DIP8"
TO92 = "octavio_5u:TO92_CBE"
TRIM = "Potentiometer_THT:Potentiometer_Bourns_3362P_Vertical"
H2 = "octavio_5u:Header_1x02"
H3 = "octavio_5u:Header_1x03"
MTA6 = "octavio_5u:MTA100_1x06_Dotcom"

def add(ref, val, fp, pins, mpn="", note=""):
    P.append(dict(ref=ref, val=val, fp=fp, pins=pins, mpn=mpn, note=note, sec=SEC[0]))

# ---------------------------------------------------------------- power (dotcom 6-pin MTA-100)
add("J1", "DOTCOM PWR", MTA6, {"1": "+15V_IN", "2": None, "3": None, "4": "GND", "5": "-15V_IN", "6": None},
    "TE 640456-6 (retirer la broche 2)")
add("D1", "1N5817", DO41, {"1": "+15V", "2": "+15V_IN"}, "1N5817")
add("D2", "1N5817", DO41, {"1": "-15V_IN", "2": "-15V"}, "1N5817")
add("C1", "10u 35V", CE, {"1": "+15V", "2": "GND"}, "electrolytique 10 uF 35 V, 5 mm")
add("C2", "10u 35V", CE, {"1": "GND", "2": "-15V"}, "electrolytique 10 uF 35 V, 5 mm")

# ---------------------------------------------------------------- op-amps
SEC[0] = "OP-AMPS"
add("U1", "TL074", DIP14, {"1": "V1", "2": "SUMN", "3": "GND", "4": "+15V", "5": "GND", "6": "LN", "7": "VLIN",
                           "8": "VEXO", "9": "EXN", "10": "GND", "11": "-15V", "12": "GND", "13": "Q3C", "14": "VD"}, "TL074CN + support DIP-14")
add("U2", "TL074", DIP14, {"1": "OA", "2": "DN", "3": "DP", "4": "+15V", "5": "GND", "6": "BN", "7": "OB",
                           "8": "OC", "9": "CN", "10": "GND", "11": "-15V", "12": "CVS_P", "13": "CVS_N", "14": "CVSUM"}, "TL074CN + support DIP-14")
add("U3", "TL072", DIP8, {"1": "VEXP", "2": "XIN", "3": "GND", "4": "-15V", "5": "SHW", "6": "E5", "7": "U5BO", "8": "+15V"}, "TL072CP + support DIP-8")
add("C3", "100n", CC, {"1": "+15V", "2": "GND"}); add("C4", "100n", CC, {"1": "GND", "2": "-15V"})
add("C5", "100n", CC, {"1": "+15V", "2": "GND"}); add("C6", "100n", CC, {"1": "GND", "2": "-15V"})
add("C7", "100n", CC, {"1": "+15V", "2": "GND"}); add("C8", "100n", CC, {"1": "GND", "2": "-15V"})

# ---------------------------------------------------------------- CV sum + fixed control voltage
SEC[0] = "CV"
add("R1", "150k", R, {"1": "+15V", "2": "POT_TOP"}, note="12 V -> 15 V : 0-6 V garde")
add("R2", "100k", R, {"1": "POT_W", "2": "SUMN"})
add("R3", "100k", R, {"1": "CVW", "2": "SUMN"})
add("R4", "100k", R, {"1": "CV1", "2": "CVS_P"})
add("R5", "100k", R, {"1": "CV2", "2": "CVS_P"})
add("R6", "100k", R, {"1": "CV3", "2": "CVS_P"})
add("R7", "20k", R, {"1": "CVSUM", "2": "CVS_N"})
add("R8", "10k", R, {"1": "CVS_N", "2": "GND"})
add("R9", "100k", R, {"1": "SUMN", "2": "V1"})

# ---------------------------------------------------------------- linear converter + tail source
SEC[0] = "LIN"
add("R10", "100k", R, {"1": "V1", "2": "LN"})
add("R11", "16k5", R, {"1": "VLIN", "2": "LN"})
add("C9", "47p", CC, {"1": "VLIN", "2": "LN"}, "ceramique C0G")
add("R12", "1k", R, {"1": "U5BO", "2": "B5"})
add("D3", "1N4148", DO35, {"1": "B5", "2": "E5"}, "1N4148")
add("R13", "1k", R, {"1": "E5", "2": "GND"})
add("Q5", "BC547", TO92, {"C": "TAIL", "B": "B5", "E": "E5"}, "BC547B (ou 2N3904)")

# ---------------------------------------------------------------- exponential converter
SEC[0] = "EXP"
add("R14", "10k", R, {"1": "V1", "2": "EXN"})
add("R15", "29k4", R, {"1": "+15V", "2": "EXN"}, note="23k7 -> 29k4 (meme decalage a 15 V)")
add("R16", "10k", R, {"1": "EXN", "2": "VEXO"})
add("D4", "1N4148", DO35, {"1": "DXM", "2": "VEXO"}, "1N4148")
add("D5", "1N4148", DO35, {"1": "EXN", "2": "DXM"}, "1N4148")
add("R17", "2k4", R, {"1": "VEXO", "2": "B4"})
add("R18", "100", R, {"1": "B4", "2": "GND"})
add("Q3", "BC547", TO92, {"C": "Q3C", "B": "GND", "E": "EN"}, "BC547C, paire appariee B (avec Q4)")
add("Q4", "BC547", TO92, {"C": "XIN", "B": "B4", "E": "EN"}, "BC547C, paire appariee B (avec Q3)")
add("R19", "59k", R, {"1": "+15V", "2": "Q3C"}, note="47k -> 59k (meme courant de reference)")
add("C10", "100p", CC, {"1": "VD", "2": "Q3C"}, "ceramique C0G")
add("R20", "1k", R, {"1": "VD", "2": "EN"})
add("R21", "1k", R, {"1": "VEXP", "2": "XIN"})
add("C11", "100p", CC, {"1": "VEXP", "2": "XIN"}, "ceramique C0G")

# ---------------------------------------------------------------- differential pair (Moog core)
SEC[0] = "CORE"
add("Q1", "BC547", TO92, {"C": "C1", "B": "B1", "E": "TAIL"}, "BC547C, paire appariee A (avec Q2)")
add("Q2", "BC547", TO92, {"C": "C2", "B": "B2", "E": "TAIL"}, "BC547C, paire appariee A (avec Q1)")
add("R22", "21k5", R, {"1": "+15V", "2": "VB"}, note="15k -> 21k5 (VB reste a 4,8 V)")
add("R23", "10k", R, {"1": "VB", "2": "GND"})
add("C12", "22u 25V", CE, {"1": "VB", "2": "GND"}, "electrolytique 22 uF 25 V, 5 mm")
add("R24", "200", R, {"1": "B1", "2": "VB"})
add("R25", "200", R, {"1": "B2", "2": "VB"})
add("R26", "47k", R, {"1": "IN1", "2": "B1"})
add("R27", "47k", R, {"1": "IN2", "2": "B2"})
add("R28", "4k7", R, {"1": "+15V", "2": "C1"})
add("R29", "4k7", R, {"1": "+15V", "2": "C2"})
add("RV1", "10k", TRIM, {"1": "+15V", "2": "TRW", "3": "-15V"}, "Bourns 3362P-1-103 (CV REJECT)")
add("R30", "470k", R, {"1": "TRW", "2": "B2"})

# ---------------------------------------------------------------- output stage
SEC[0] = "OUT"
add("R31", "47k", R, {"1": "C2", "2": "DP"})
add("R32", "133k", R, {"1": "DP", "2": "TRO"})
add("RV2", "20k", TRIM, {"1": "TRO", "2": "GND", "3": "GND"}, "Bourns 3362P-1-203 (OFFSET)")
add("R33", "47k", R, {"1": "C1", "2": "DN"})
add("R34", "140k", R, {"1": "DN", "2": "OA"})
add("C13", "22p", CC, {"1": "DN", "2": "OA"}, "ceramique C0G")
add("R35", "49k9", R, {"1": "OA", "2": "BN"})
add("R36", "100k", R, {"1": "BN", "2": "OB"})
add("R37", "10k", R, {"1": "BN", "2": "ZK"})
add("D6", "8V2", DO35, {"1": "ZK", "2": "ZM"}, "zener BZX79-C8V2 (0,5 W)")
add("D7", "8V2", DO35, {"1": "OB", "2": "ZM"}, "zener BZX79-C8V2 (0,5 W)")
add("R38", "100k", R, {"1": "OB", "2": "CN"})
add("R39", "100k", R, {"1": "CN", "2": "OC"})
add("R40", "1k", R, {"1": "OC", "2": "OUTP"})
add("R41", "1k", R, {"1": "OB", "2": "OUTN"})

# ---------------------------------------------------------------- panel wiring (headers)
SEC[0] = "PANEL"
for ref, lab, net in (("J2", "IN 1", "IN1"), ("J3", "IN 2", "IN2"), ("J4", "OUT +", "OUTP"), ("J5", "OUT -", "OUTN"),
                      ("J6", "CV 1", "CV1"), ("J7", "CV 2", "CV2"), ("J8", "CV 3", "CV3")):
    add(ref, lab, H2, {"1": net, "2": "GND"}, "fil vers jack 1/4\" (1 = pointe, 2 = masse)")
add("J9", "FIXED CV", H3, {"1": "GND", "2": "POT_W", "3": "POT_TOP"}, "fil vers pot 100k B")
add("J10", "CV LEVEL", H3, {"1": "GND", "2": "CVW", "3": "CVSUM"}, "fil vers pot 10k B")
add("J11", "RESPONSE", H3, {"1": "VLIN", "2": "SHW", "3": "VEXP"}, "fil vers pot 10k B")
