"""DC Q-point solver for N-channel JFET / d-MOSFET / e-MOSFET bias circuits.

All resistances are in kΩ, voltages in V, currents in mA.
The implementation mirrors the JavaScript solver embedded in
``fet_bias_q_point_analyzer_lab_06.html`` so both stay consistent.
"""

from math import isfinite, sqrt
from typing import Any, Dict, List


def _invalid(message: str) -> Dict[str, Any]:
    return {
        "status": "INPUT_INVALID",
        "statusText": "Input ไม่ถูกต้อง",
        "warnings": [message],
        "IDQ": 0.0,
        "VGSQ": 0.0,
        "VDSQ": 0.0,
        "VG": 0.0,
        "VS": 0.0,
        "VD": 0.0,
        "steps": [],
    }


def solve_circuit(preset: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
    """Solve the DC operating point of a FET bias circuit.

    Parameters
    ----------
    preset:
        One entry of ``PRESETS`` (``device`` and ``bias`` are used).
    params:
        Circuit/device parameters in V, kΩ, mA and mA/V².

    Returns
    -------
    dict
        Q-point quantities, node voltages, operating status, warnings and
        human-readable calculation steps.
    """
    dev = preset["device"]
    bias = preset["bias"]
    p = params

    VDD = float(p["VDD"])
    RD = float(p.get("RD", 0) or 0)
    RS = float(p.get("RS", 0) or 0)

    if VDD < 0 or RD < 0 or RS < 0:
        return _invalid("แรงดัน V_DD และค่าตัวต้านทาน R_D, R_S ต้องไม่ติดลบ")
    if dev in ("JFET", "dMOSFET"):
        IDSS = float(p["IDSS"])
        VP = float(p["VP"])
        if IDSS <= 0 or VP >= 0:
            return _invalid("สำหรับ JFET / d-MOSFET ต้องกำหนด I_DSS > 0 และ V_P < 0")
    elif dev == "eMOSFET":
        VT = float(p["VT"])
        K = float(p["K"])
        if K <= 0 or VT <= 0:
            return _invalid("สำหรับ e-MOSFET ต้องกำหนด K > 0 และ V_T > 0")
    else:  # pragma: no cover - defensive
        return _invalid(f"ไม่รู้จักชนิดอุปกรณ์: {dev}")

    steps: List[Dict[str, str]] = []
    status = "MODEL_VALID"
    status_text = "ทำงานปกติ (Saturation)"
    warnings: List[str] = []

    VG = 0.0
    VS = 0.0
    VD = 0.0
    IDQ = 0.0
    VGSQ = 0.0
    VDSQ = 0.0
    root_info = ""

    # ------------------------------------------------------------------
    # Case A: Shockley model (JFET & d-MOSFET)
    # ------------------------------------------------------------------
    if dev in ("JFET", "dMOSFET"):
        IDSS = float(p["IDSS"])
        VP = float(p["VP"])
        steps.append({
            "title": "1. สมการอุปกรณ์ (Shockley Transfer Model)",
            "formula": "I_D = I_DSS (1 − V_GS / V_P)²",
            "detail": f"I_D = {IDSS:.2f} × (1 − V_GS / ({VP:.2f}))²  [mA]",
        })

        if bias == "fixed":
            VG = float(p.get("VG", 0))
            if RS == 0:
                VGSQ = VG
                if VGSQ <= VP:
                    IDQ = 0.0
                    status = "CUTOFF"
                    status_text = "Cutoff (อุปกรณ์หยุดนำกระแส)"
                    warnings.append(
                        f"V_GS ({VGSQ:.2f} V) ≤ V_P ({VP:.2f} V) ทำให้กระแส I_D = 0 mA"
                    )
                else:
                    IDQ = IDSS * (1 - VGSQ / VP) ** 2
                steps.append({
                    "title": "2. สมการวงจร Gate Bias (Fixed Bias, R_S = 0)",
                    "formula": f"V_GSQ = V_G = {VG:.2f} V",
                    "detail": f"แทนค่าใน Shockley → I_DQ = {IDQ:.3f} mA",
                })
            else:
                a = IDSS * RS * RS / (VP * VP)
                b = -(1 + 2 * IDSS * RS * (1 - VG / VP) / VP)
                c = IDSS * (1 - VG / VP) ** 2
                disc = b * b - 4 * a * c
                if disc < 0:
                    status = "INPUT_INVALID"
                    status_text = "ไม่มีรากจำนวนจริง"
                    warnings.append("Discriminant < 0 ไม่พบจุดตัดทางคณิตศาสตร์")
                else:
                    r1 = (-b + sqrt(disc)) / (2 * a)
                    r2 = (-b - sqrt(disc)) / (2 * a)
                    v1 = VG - r1 * RS
                    v2 = VG - r2 * RS
                    valid = []
                    if r1 >= 0 and v1 >= VP - 1e-6:
                        valid.append((r1, v1))
                    if r2 >= 0 and v2 >= VP - 1e-6:
                        valid.append((r2, v2))
                    if not valid:
                        IDQ = 0.0
                        VGSQ = VG
                        status = "CUTOFF"
                        status_text = "Cutoff"
                    else:
                        chosen = min(valid, key=lambda x: x[0])
                        IDQ, VGSQ = chosen
                        root_info = (
                            f"รากสมการกำลังสอง: I_D = {r1:.3f}, {r2:.3f} mA → "
                            f"เลือก I_DQ = {IDQ:.3f} mA (V_GSQ = {VGSQ:.3f} V ≥ V_P)"
                        )
                steps.append({
                    "title": "2. แก้สมการจุดตัด (Fixed Bias + R_S)",
                    "formula": f"V_GS = V_G − I_D R_S = {VG:.2f} − {RS:.2f} I_D",
                    "detail": root_info or f"I_DQ = {IDQ:.3f} mA",
                })
        elif bias in ("self", "divider"):
            VG = VDD * (float(p["R2"]) / (float(p["R1"]) + float(p["R2"]))) if bias == "divider" else 0.0
            if bias == "divider":
                R1 = float(p["R1"])
                R2 = float(p["R2"])
                steps.append({
                    "title": "2. แรงดัน Gate จากวงจรแบ่งแรงดัน",
                    "formula": "V_G = V_DD × R_2 / (R_1 + R_2)",
                    "detail": f"V_G = {VDD:.2f} × {R2:g} / ({R1:g} + {R2:g}) = {VG:.3f} V",
                })
            else:
                steps.append({
                    "title": "2. สมการวงจร Gate Bias (Self-Bias)",
                    "formula": f"V_G ≈ 0 V,  V_GS = −I_D R_S = −{RS:.2f} I_D",
                    "detail": "เนื่องจาก I_G ≈ 0 A",
                })

            if RS == 0:
                VGSQ = VG
                if VGSQ <= VP:
                    IDQ = 0.0
                    status = "CUTOFF"
                    status_text = "Cutoff"
                    warnings.append(f"V_GS ({VGSQ:.2f} V) ≤ V_P ({VP:.2f} V)")
                else:
                    IDQ = IDSS * (1 - VGSQ / VP) ** 2
                root_info = f"R_S = 0 Ω → V_GSQ = V_G = {VGSQ:.3f} V → I_DQ = {IDQ:.3f} mA"
            else:
                u = 1 - VG / VP
                k = RS / VP
                A = IDSS * k * k
                B = 2 * IDSS * u * k - 1
                C = IDSS * u * u
                disc = B * B - 4 * A * C
                if VG <= VP:
                    IDQ = 0.0
                    VGSQ = VG
                    status = "CUTOFF"
                    status_text = "Cutoff (อุปกรณ์หยุดนำกระแส)"
                    warnings.append(f"แรงดัน V_G ({VG:.2f} V) ≤ V_P ({VP:.2f} V)")
                    root_info = "Cutoff: I_DQ = 0 mA"
                elif disc < 0:
                    IDQ = 0.0
                    VGSQ = VG
                    status = "INPUT_INVALID"
                    status_text = "ไม่มีรากจำนวนจริง"
                    warnings.append("ไม่พบจุดตัดสมการกำลังสอง")
                else:
                    r1 = (-B - sqrt(disc)) / (2 * A)
                    r2 = (-B + sqrt(disc)) / (2 * A)
                    v1 = VG - r1 * RS
                    v2 = VG - r2 * RS
                    candidates = []
                    if r1 >= 0 and v1 >= VP - 1e-5:
                        candidates.append((r1, v1))
                    if r2 >= 0 and v2 >= VP - 1e-5:
                        candidates.append((r2, v2))
                    if not candidates:
                        IDQ = 0.0
                        VGSQ = VG
                        status = "CUTOFF"
                        status_text = "Cutoff"
                    else:
                        IDQ, VGSQ = min(candidates, key=lambda x: x[0])
                        root_info = (
                            f"สมการกำลังสองให้ราก I_D = {r1:.3f} mA (V_GS = {v1:.2f} V) "
                            f"และ {r2:.3f} mA (V_GS = {v2:.2f} V) → เลือกรากทางฟิสิกส์ "
                            f"I_DQ = {IDQ:.3f} mA (เพราะ V_GSQ ≥ V_P)"
                        )
            steps.append({
                "title": "3. การแก้สมการหาจุดตัด (Quadratic Solution)",
                "formula": "I_D = I_DSS (1 − (V_G − I_D R_S) / V_P)²",
                "detail": root_info,
            })

        if dev == "JFET" and VGSQ > 0.001 and status != "CUTOFF":
            warnings.append(
                f"ข้อควรระวัง JFET: V_GSQ = +{VGSQ:.2f} V > 0 V "
                "(อาจเกิด Forward-biased Gate Junction ซึ่งอยู่นอกเงื่อนไขปกติของ JFET)"
            )
            if status == "MODEL_VALID":
                status = "REGION_WARNING"
                status_text = "คำเตือน: V_GS > 0 V"

    # ------------------------------------------------------------------
    # Case B: Square-law threshold model (e-MOSFET)
    # ------------------------------------------------------------------
    if dev == "eMOSFET":
        VT = float(p["VT"])
        K = float(p["K"])
        steps.append({
            "title": "1. สมการอุปกรณ์ (e-MOSFET Square-law Model)",
            "formula": "I_D = K (V_GS − V_T)²",
            "detail": f"I_D = {K:.2f} × (V_GS − {VT:.2f})²  [mA],  ใช้เมื่อ V_GS > V_T",
        })

        if bias in ("fixed", "divider"):
            if bias == "divider":
                R1 = float(p["R1"])
                R2 = float(p["R2"])
                VG = VDD * R2 / (R1 + R2)
                steps.append({
                    "title": "2. แรงดัน Gate จากวงจรแบ่งแรงดัน",
                    "formula": "V_G = V_DD × R_2 / (R_1 + R_2)",
                    "detail": f"V_G = {VDD:.2f} × {R2:g} / ({R1:g} + {R2:g}) = {VG:.3f} V",
                })
            else:
                VG = float(p.get("VG", 0))
                steps.append({
                    "title": "2. สมการวงจร Gate Bias (Fixed Bias)",
                    "formula": f"V_G = {VG:.2f} V,  V_GS = V_G − I_D R_S",
                    "detail": f"ต้องมี V_G > V_T ({VT:.2f} V) อุปกรณ์จึงจะเริ่มนำกระแส",
                })

            if VG <= VT:
                IDQ = 0.0
                VGSQ = VG
                status = "CUTOFF"
                status_text = "Cutoff (อุปกรณ์หยุดนำกระแส)"
                warnings.append(
                    f"V_G ({VG:.2f} V) ≤ V_T ({VT:.2f} V) ทำให้ e-MOSFET ไม่นำกระแส (I_D = 0 mA)"
                )
                root_info = "Cutoff: I_DQ = 0 mA"
            elif RS == 0:
                VGSQ = VG
                IDQ = K * (VGSQ - VT) ** 2
                root_info = f"R_S = 0 Ω → V_GSQ = {VGSQ:.3f} V → I_DQ = {IDQ:.3f} mA"
            else:
                u = VG - VT
                A = K * RS * RS
                B = -(2 * K * u * RS + 1)
                C = K * u * u
                disc = B * B - 4 * A * C
                r1 = (-B - sqrt(disc)) / (2 * A)
                r2 = (-B + sqrt(disc)) / (2 * A)
                v1 = VG - r1 * RS
                v2 = VG - r2 * RS
                candidates = []
                if r1 >= 0 and v1 >= VT - 1e-5:
                    candidates.append((r1, v1))
                if r2 >= 0 and v2 >= VT - 1e-5:
                    candidates.append((r2, v2))
                if not candidates:
                    IDQ = 0.0
                    VGSQ = VG
                    status = "CUTOFF"
                    status_text = "Cutoff"
                else:
                    IDQ, VGSQ = min(candidates, key=lambda x: x[0])
                    root_info = (
                        f"รากสมการกำลังสอง: I_D = {r1:.3f} mA (V_GS = {v1:.2f} V) "
                        f"และ {r2:.3f} mA (V_GS = {v2:.2f} V) → เลือก I_DQ = {IDQ:.3f} mA "
                        "(เพราะ V_GSQ ≥ V_T)"
                    )
            steps.append({
                "title": "3. การแก้สมการหาจุดตัด (Quadratic Solution)",
                "formula": "I_D = K (V_G − I_D R_S − V_T)²",
                "detail": root_info,
            })
        elif bias == "feedback":
            Req = RD + RS
            steps.append({
                "title": "2. สมการ Drain-to-Gate Feedback",
                "formula": "V_GS = V_D − V_S = V_DD − I_D (R_D + R_S)",
                "detail": f"เนื่องจาก I_G ≈ 0 A จึงได้ V_G ≈ V_D = {VDD:.2f} − {RD:.2f} I_D",
            })
            if VDD <= VT:
                IDQ = 0.0
                VGSQ = VDD
                VG = VDD
                status = "CUTOFF"
                status_text = "Cutoff (อุปกรณ์หยุดนำกระแส)"
                warnings.append(
                    f"V_DD ({VDD:.2f} V) ≤ V_T ({VT:.2f} V) อุปกรณ์ไม่สามารถเปิดนำกระแสได้"
                )
                root_info = "Cutoff: I_DQ = 0 mA"
            else:
                u = VDD - VT
                A = K * Req * Req
                B = -(2 * K * u * Req + 1)
                C = K * u * u
                disc = B * B - 4 * A * C
                r1 = (-B - sqrt(disc)) / (2 * A)
                r2 = (-B + sqrt(disc)) / (2 * A)
                v1 = VDD - r1 * Req
                v2 = VDD - r2 * Req
                candidates = []
                if r1 >= 0 and v1 >= VT - 1e-5:
                    candidates.append((r1, v1))
                if r2 >= 0 and v2 >= VT - 1e-5:
                    candidates.append((r2, v2))
                if not candidates:
                    IDQ = 0.0
                    VGSQ = VDD
                    status = "CUTOFF"
                    status_text = "Cutoff"
                else:
                    IDQ, VGSQ = min(candidates, key=lambda x: x[0])
                    VG = VDD - IDQ * RD
                    root_info = (
                        f"รากสมการกำลังสอง: I_D = {r1:.3f} mA (V_GS = {v1:.2f} V) "
                        f"และ {r2:.3f} mA (V_GS = {v2:.2f} V) → เลือก I_DQ = {IDQ:.3f} mA"
                    )
            steps.append({
                "title": "3. การแก้สมการหาจุดตัด (Feedback Quadratic)",
                "formula": "I_D = K (V_DD − I_D(R_D + R_S) − V_T)²",
                "detail": root_info,
            })

    # ------------------------------------------------------------------
    # Node voltages & drain load line
    # ------------------------------------------------------------------
    VS = IDQ * RS
    VD = VDD - IDQ * RD
    VDSQ = VDD - IDQ * (RD + RS)
    if bias == "feedback":
        VG = VD

    steps.append({
        "title": "4. แรงดันที่ Node หลักและ DC Drain Load Line",
        "formula": "V_S = I_D R_S,  V_D = V_DD − I_D R_D,  V_DS = V_DD − I_D (R_D + R_S)",
        "detail": (
            f"V_G = {VG:.3f} V  |  V_S = {VS:.3f} V  |  V_D = {VD:.3f} V  |  "
            f"V_DSQ = {VDSQ:.3f} V"
        ),
    })

    # ------------------------------------------------------------------
    # Operating region check (saturation vs ohmic/triode)
    # ------------------------------------------------------------------
    if status not in ("CUTOFF", "INPUT_INVALID"):
        if dev in ("JFET", "dMOSFET"):
            vds_min = VGSQ - float(p["VP"])
            ok = VDSQ >= vds_min - 1e-4
            steps.append({
                "title": "5. ตรวจสอบ Operating Region (Saturation)",
                "formula": "เงื่อนไข: V_DSQ ≥ V_GSQ − V_P",
                "detail": (
                    f"{VDSQ:.3f} V {'≥' if ok else '<'} {vds_min:.3f} V → "
                    + ("ผ่านเงื่อนไข (อยู่ใน Saturation Region)" if ok else "ไม่ผ่าน! (เข้าสู่ Ohmic / Triode Region)")
                ),
            })
            if not ok:
                status = "REGION_WARNING"
                status_text = "Ohmic / Region Warning"
                warnings.append(
                    f"V_DSQ ({VDSQ:.2f} V) < V_GSQ − V_P ({vds_min:.2f} V): "
                    "แบบจำลอง Shockley (Saturation) ไม่ครอบคลุมช่วงนี้ "
                    "ต้องใช้สมการ Triode/Ohmic หรือเพิ่ม V_DD / ลด R_D"
                )
        else:
            vds_min = VGSQ - float(p["VT"])
            ok = VDSQ >= vds_min - 1e-4
            steps.append({
                "title": "5. ตรวจสอบ Operating Region (Saturation)",
                "formula": "เงื่อนไข: V_DSQ ≥ V_GSQ − V_T",
                "detail": (
                    f"{VDSQ:.3f} V {'≥' if ok else '<'} {vds_min:.3f} V → "
                    + ("ผ่านเงื่อนไข (อยู่ใน Saturation Region)" if ok else "ไม่ผ่าน! (เข้าสู่ Ohmic / Triode Region)")
                ),
            })
            if not ok:
                status = "REGION_WARNING"
                status_text = "Ohmic / Region Warning"
                warnings.append(
                    f"V_DSQ ({VDSQ:.2f} V) < V_GSQ − V_T ({vds_min:.2f} V): "
                    "อุปกรณ์เข้าสู่ช่วง Triode/Ohmic สมการ Square-law Saturation ไม่เพียงพอ"
                )

    if VDSQ < 0 and status != "INPUT_INVALID":
        warnings.append(
            f"V_DSQ ติดลบ ({VDSQ:.2f} V): กระแส I_D จากสมการสูงเกินกว่าที่แหล่งจ่าย V_DD จะจ่ายได้"
        )
        status = "REGION_WARNING"
        status_text = "Region Warning (V_DS < 0)"

    # Keep finite guards for API use
    for name, value in (("IDQ", IDQ), ("VGSQ", VGSQ), ("VDSQ", VDSQ), ("VG", VG), ("VS", VS), ("VD", VD)):
        if not isfinite(value):
            raise ValueError(f"Non-finite result for {name}: {value}")

    return {
        "status": status,
        "statusText": status_text,
        "warnings": warnings,
        "IDQ": IDQ,
        "VGSQ": VGSQ,
        "VDSQ": VDSQ,
        "VG": VG,
        "VS": VS,
        "VD": VD,
        "steps": steps,
    }
