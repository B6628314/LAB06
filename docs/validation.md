# Lab 06 — Validation & Engineering Verification

บันทึกการตรวจสอบผลจาก `fet_bias_q_point_analyzer_lab_06.html` และ Python reference solver (`src/fet_analyzer/solver.py`) ด้วยสมการอ้างอิง

## 1. Coverage — EE01–EE09 (ค่าตั้งต้น)

| Case | Device / Bias | I_DQ (mA) | V_GSQ (V) | V_DSQ (V) | V_G (V) | V_S (V) | V_D (V) | Status |
|---|---|---|---|---|---|---|---|---|
| EE01 | JFET / Fixed | 3.125 | −1.500 | 8.750 | −1.500 | 0.000 | 8.750 | MODEL_VALID |
| EE02 | JFET / Self | 2.000 | −2.000 | 9.000 | 0.000 | 2.000 | 11.000 | MODEL_VALID |
| EE03 | JFET / Divider | 4.127 | −1.127 | 6.746 | 3.000 | 4.127 | 10.873 | MODEL_VALID |
| EE04 | d-MOSFET / Fixed | 12.500 | 1.000 | 8.750 | 1.000 | 0.000 | 8.750 | MODEL_VALID |
| EE05 | d-MOSFET / Self | 3.056 | −1.528 | 10.416 | 0.000 | 1.528 | 11.944 | MODEL_VALID |
| EE06 | d-MOSFET / Divider | 11.266 | 0.747 | 7.114 | 3.000 | 2.253 | 9.367 | MODEL_VALID |
| EE07 | e-MOSFET / Fixed | 4.000 | 4.000 | 7.000 | 4.000 | 0.000 | 7.000 | MODEL_VALID |
| EE08 | e-MOSFET / Divider | 2.000 | 4.000 | 10.000 | 5.000 | 1.000 | 11.000 | MODEL_VALID |
| EE09 | e-MOSFET / Feedback | 4.000 | 4.000 | 4.000 | 4.000 | 0.000 | 4.000 | MODEL_VALID |

- ผลจาก JavaScript UI และ `outputs/q_point_results.json` (Python solver) ตรงกันทุกค่า
- ภาพหลักฐาน: `docs/evidence/lab06-ee01-jfet-fixed.png`, `lab06-ee02-jfet-self.png`, `lab06-ee04-dmosfet-fixed.png`, `lab06-ee07-emosfet-fixed.png`, `lab06-ee09-emosfet-feedback.png`

## 2. Equation Consistency (อย่างน้อย 3 ตัวอย่าง ครบ 3 ชนิดอุปกรณ์)

### 2.1 JFET Self-Bias — EE02

Inputs: `V_DD = 15 V, R_D = 2 kΩ, R_S = 1 kΩ, I_DSS = 8 mA, V_P = −4 V`

สมการ: `I_D = 8 (1 − V_GS / (−4))²` และ `V_GS = −I_D × 1`

แทนค่า `V_GS = −I_D`: `I_D = 8 (1 − (−I_D)/(−4))² = 8 (1 − I_D/4)²`
→ `I_D = 8 − 4 I_D + 0.5 I_D²` → `I_D² − 10 I_D + 16 = 0` → `I_D = 2 mA` หรือ `8 mA`

ตรวจ Physical Root: `I_D = 8 mA → V_GS = −8 V < V_P = −4 V` (ใช้ไม่ได้); `I_D = 2 mA → V_GS = −2 V ≥ V_P` (ใช้ได้)
ดังนั้น **I_DQ = 2.000 mA, V_GSQ = −2.000 V** และตรวจ Shockley: `8(1 − (−2)/(−4))² = 8(0.5)² = 2 mA` ตรงกัน

ตรวจโหนด: `V_S = 2 × 1 = 2.000 V`, `V_D = 15 − 2 × 2 = 11.000 V`, `V_DSQ = 15 − 2(2+1) = 9.000 V`
ตรวจ Saturation: `V_DSQ = 9.000 ≥ V_GSQ − V_P = −2 − (−4) = 2.000 V` → ผ่าน (MODEL_VALID)

### 2.2 d-MOSFET Fixed — EE04

Inputs: `V_DD = 15 V, R_D = 0.5 kΩ, R_S = 0, I_DSS = 8 mA, V_P = −4 V, V_G = +1 V`

`V_GSQ = +1.000 V` (d-MOSFET ทำงานที่ V_GS บวกได้)
`I_DQ = 8 (1 − 1/(−4))² = 8 (1.25)² = 12.500 mA`
`V_DSQ = 15 − 12.5 × 0.5 = 8.750 V ≥ V_GSQ − V_P = 1 − (−4) = 5.000 V` → Saturation (MODEL_VALID)

### 2.3 e-MOSFET Fixed — EE07

Inputs: `V_DD = 15 V, R_D = 2 kΩ, R_S = 0, V_T = 2 V, K = 1 mA/V², V_G = 4 V`

`V_G = 4.000 V > V_T = 2.000 V`
`I_DQ = 1 (4 − 2)² = 4.000 mA`
`V_DSQ = 15 − 4 × 2 = 7.000 V ≥ V_GSQ − V_T = 4 − 2 = 2.000 V` → Saturation (MODEL_VALID)

## 3. Transfer Model Cases (Lab 05 reference cases)

| Case | Input | Expected | Observed | Result |
|---|---|---|---|---|
| J1 | I_DSS = 8 mA, V_P = −4 V, V_GS = 0 V | I_D = I_DSS = 8.000 mA | 8.000 mA | PASS |
| J2 | I_DSS = 8 mA, V_P = −4 V, V_GS = V_P | Cutoff → I_D = 0 mA | 0.000 mA | PASS |
| J3 | I_DSS = 8 mA, V_P = −4 V, V_GS = −2 V | I_D = 8(1 − 0.5)² = 2.000 mA | 2.000 mA | PASS |
| J4 | EE02 default (V_DD=15, R_D=2, R_S=1, I_DSS=8, V_P=−4) | I_DQ = 2.000 mA, V_GSQ = −2.000 V, V_DSQ = 9.000 V, MODEL_VALID | 2.000 mA, −2.000 V, 9.000 V, MODEL_VALID | PASS |
| J5 | เปลี่ยนเฉพาะ V_DD = 6 V จาก J4 | ต้องมี Warning ว่า Shockley Saturation ใช้ไม่ได้ | I_DQ = 2.000 mA, V_DSQ = 0.000 V < V_GSQ − V_P = 2.000 V → REGION_WARNING | PASS |
| J6 | V_P ≥ 0 (เช่น V_P = +1 V) | INPUT_INVALID + error message | INPUT_INVALID: "สำหรับ JFET / d-MOSFET ต้องกำหนด I_DSS > 0 และ V_P < 0" | PASS |

## 4. Sensitivity — เปลี่ยนพารามิเตอร์แล้ว Q เปลี่ยนตาม

| การเปลี่ยนแปลง | ก่อน | หลัง | เหตุผลทางวิศวกรรม |
|---|---|---|---|
| EE02: R_S 1 kΩ → 2 kΩ | I_DQ = 2.000 mA, V_GSQ = −2.000 V, V_DSQ = 9.000 V | I_DQ = 1.219 mA, V_GSQ = −2.438 V, V_DSQ = 10.123 V | ความชัน Bias Line `V_GS = −I_D R_S` ชันขึ้น → จุดตัดกับ Shockley เลื่อนลงซ้าย |
| EE02: V_DD 15 V → 6 V | MODEL_VALID | REGION_WARNING (V_DSQ = 0.000 V < V_GSQ − V_P = 2.000 V) | ไฟเลี้ยงต่ำเกินกว่าจะรักษา Saturation |
| EE07: V_G 4 V → 1 V | I_DQ = 4.000 mA, MODEL_VALID | I_DQ = 0 mA, CUTOFF (V_G ≤ V_T = 2 V) | Gate Bias ต่ำกว่า Threshold อุปกรณ์ไม่นำกระแส |

ภาพหลักฐาน:
- `docs/evidence/lab06-sensitivity-ee02-rs2.png`
- `docs/evidence/lab06-limit-region-ee02-vdd6.png`
- `docs/evidence/lab06-limit-cutoff-ee07-vg1.png`

## 5. Graphical Q-Point Verification

- Graph A (Transfer × Bias Line) ของ EE02: Shockley Curve ตัด Bias Line `V_GS = −I_D R_S` ที่ `(−2.000 V, 2.000 mA)` ตรงกับ KPI
- Graph B (DC Drain Load Line) ของ EE02: เส้นโหลด `I_D = (V_DD − V_DS) / (R_D + R_S) = (15 − V_DS)/3` มีจุด Q ที่ `(9.000 V, 2.000 mA)` ตรงกับ KPI
- หลักฐาน: `docs/evidence/lab06-ee02-jfet-self.png`

## 6. Reproduce

```bash
# Python reference results (ไม่ต้องติดตั้ง dependency)
python src/generate_outputs.py

# เปิด UI เพื่อตรวจด้วยตา
python -m http.server 8000
# เปิด http://localhost:8000/fet_bias_q_point_analyzer_lab_06.html
```

ผลจาก Python ถูกบันทึกไว้ที่ `outputs/q_point_results.json` และ `outputs/q_point_summary.csv`
