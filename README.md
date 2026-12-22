# ENG29 2121 · Lab 06 — FET Bias & Q-Point Analyzer

ระบบวิเคราะห์จุดทำงาน DC (Q-Point) แบบโต้ตอบ สำหรับ **JFET, d-MOSFET และ e-MOSFET** (N-channel) ครอบคลุม 9 กรณีศึกษา EE01–EE09 รองรับ Fixed Bias, Self-Bias, Voltage-Divider Bias และ Drain-to-Gate Feedback

## Repository URL

- **GitHub Repository:** https://github.com/B6628314/LAB06
- **ไฟล์แอปหลักใน repo:** [`fet_bias_q_point_analyzer_lab_06.html`](./fet_bias_q_point_analyzer_lab_06.html)
- **เอกสาร Engineering Requirements:** [`Lab06_FET_AI_Development_2-2569.html`](./Lab06_FET_AI_Development_2-2569.html)

## วิธีรัน (How to Run)

### วิธีที่ 1 — เปิดไฟล์ HTML โดยตรง (ง่ายที่สุด)

1. ดาวน์โหลด repo หรือ clone:

   ```bash
   git clone https://github.com/B6628314/LAB06.git
   cd LAB06
   ```

2. ดับเบิลคลิกเปิดไฟล์ `fet_bias_q_point_analyzer_lab_06.html` ในเบราว์เซอร์ (Chrome / Edge / Firefox)
   - แอปเป็น HTML เดี่ยว ไม่ต้องติดตั้ง dependency หรือ build
   - ต้องต่ออินเทอร์เน็ตเพื่อโหลด Tailwind CSS และฟอนต์ Noto Sans Thai (ถ้า offline ยังคำนวณได้แต่หน้าตาจะไม่จัดสไตล์)

### วิธีที่ 2 — รันผ่าน Local Web Server (แนะนำ)

```bash
# ในโฟลเดอร์ repo LAB06
python -m http.server 8000
```

หรือใช้ VS Code Live Server ก็ได้ แล้วเปิดเบราว์เซอร์ที่:

```
http://localhost:8000/fet_bias_q_point_analyzer_lab_06.html
```

### วิธีที่ 3 — รันผ่าน Flask (`app.py`)

```bash
python -m pip install -r requirements.txt
python app.py
```

แล้วเปิด `http://127.0.0.1:5000/` (มี JSON API: `GET /api/presets`, `GET /api/solve/EE02`, `POST /api/solve`)

### วิธีที่ 4 — เปิดผ่าน GitHub Pages (ถ้าเปิดใช้งาน)

ไปที่ repo → **Settings → Pages → Deploy from a branch → main / (root)** แล้วเปิด:

```
https://b6628314.github.io/LAB06/fet_bias_q_point_analyzer_lab_06.html
```

### วิธีที่ 5 — Deploy บน Vercel (มี `vercel.json` พร้อม)

1. import repo `LAB06` ใน Vercel
2. Framework Preset: Other — Vercel ใช้ `app.py` (Flask) ตาม `vercel.json`
3. เปิด URL ที่ Vercel ให้มา ระบบจะแสดงหน้า FET Bias & Q-Point Analyzer

## โครงสร้างโปรเจกต์

```
LAB06/
├── app.py                              # Flask entry point + JSON API (Vercel-ready)
├── requirements.txt                    # Flask
├── vercel.json                         # Vercel Python build/route config
├── .python-version                     # 3.12
├── .gitignore
├── README.md
├── fet_bias_q_point_analyzer_lab_06.html   # เว็บแอปหลัก (standalone)
├── Lab06_FET_AI_Development_2-2569.html    # เอกสาร Engineering Requirements (Lab 06)
├── Lab05_JFET_Project_Design_2-2569.html   # เอกสารอ้างอิง Project Design (Lab 05)
├── docs/
│   ├── ideas.md                        # แนวคิด + AI Review
│   ├── design.md                       # Requirements, Acceptance, Data Contract, Diagram
│   ├── validation.md                   # ผลตรวจสมการ/กรณีทดสอบ + หลักฐาน
│   └── evidence/*.png                  # ภาพหลักฐานการใช้งาน Web UI
├── outputs/
│   ├── q_point_results.json            # ผลคำนวณ Q-Point EE01–EE09 (จาก Python solver)
│   └── q_point_summary.csv
├── public/
│   ├── index.html                      # สำเนาแอปสำหรับ static deployment
│   └── static/favicon.svg
├── spice/
│   ├── README.md
│   ├── ee02_jfet_self_bias.cir
│   ├── ee04_dmosfet_fixed.cir
│   ├── ee07_emosfet_fixed.cir
│   └── ee09_emosfet_feedback.cir
└── src/
    ├── generate_outputs.py             # สร้าง outputs/ จาก Python solver
    └── fet_analyzer/
        ├── __init__.py
        ├── presets.py                  # พารามิเตอร์อ้างอิง EE01–EE09
        └── solver.py                   # Python reference solver (ตรงกับ JS)
```

## ไฟล์ในโปรเจกต์

| ไฟล์ | คำอธิบาย |
|---|---|
| `fet_bias_q_point_analyzer_lab_06.html` | เว็บแอปหลัก (HTML เดี่ยว ใช้ Tailwind CDN + SVG กราฟ/แผนผังวงจร) — ปรับพารามิเตอร์ผ่าน slider/ตัวเลข คำนวณ Q-Point แสดงสมการทีละขั้นและตรวจสอบ Saturation Region |
| `Lab06_FET_AI_Development_2-2569.html` | เอกสาร Engineering Requirements / แนวทางพัฒนา (Student-designed Web UI) |
| `Lab05_JFET_Project_Design_2-2569.html` | เอกสาร Lab 05 Project Design (แนวทางโครงสร้างโปรเจกต์/เอกสารอ้างอิง) |
| `app.py`, `requirements.txt`, `vercel.json` | Flask server/API สำหรับรันในเครื่องหรือ deploy บน Vercel |
| `src/fet_analyzer/` | Python solver (`presets.py`, `solver.py`) ให้ผลตรงกับแอป HTML — รัน `python src/generate_outputs.py` เพื่อสร้างผลลัพธ์ใหม่ |
| `outputs/` | ผลคำนวณ Q-Point ทั้ง 9 กรณี (`q_point_results.json`, `q_point_summary.csv`) |
| `docs/ideas.md`, `docs/design.md`, `docs/validation.md` | เอกสาร Idea/Scope, Requirements/Design, และ Validation ตามแนวทาง Lab 05–06 |
| `docs/evidence/*.png` | ภาพหลักฐานการใช้งาน Web UI จริงสำหรับการตรวจรับ (Coverage, Equation Consistency, Graphical Q-Point, Sensitivity, Model Limits) |
| `spice/*.cir` | Netlist อ้างอิงสำหรับ ngspice (EE02, EE04, EE07, EE09) |
| `public/` | ไฟล์ static สำหรับ deployment (`index.html`, `static/favicon.svg`) |

## กรณีศึกษา EE01–EE09

| เครื่อง | กรณี | Bias | พารามิเตอร์ตั้งต้น |
|---|---|---|---|
| EE01 | JFET Fixed | Fixed | VDD=15, RD=2, RS=0, IDSS=8, VP=-4, VG=-1.5 |
| EE02 | JFET Self-Bias | Self | VDD=15, RD=2, RS=1, IDSS=8, VP=-4 |
| EE03 | JFET Divider | Divider | VDD=15, RD=1, RS=1, R1=400, R2=100, IDSS=8, VP=-4 |
| EE04 | d-MOSFET Fixed | Fixed | VDD=15, RD=0.5, RS=0, IDSS=8, VP=-4, VG=+1 |
| EE05 | d-MOSFET Self | Self | VDD=15, RD=1, RS=0.5, IDSS=8, VP=-4 |
| EE06 | d-MOSFET Divider | Divider | VDD=15, RD=0.5, RS=0.2, R1=400, R2=100, IDSS=8, VP=-4 |
| EE07 | e-MOSFET Fixed | Fixed | VDD=15, RD=2, RS=0, VT=2, K=1, VG=4 |
| EE08 | e-MOSFET Divider | Divider | VDD=15, RD=2, RS=0.5, R1=200, R2=100, VT=2, K=0.5 |
| EE09 | e-MOSFET Feedback | Feedback | VDD=12, RD=2, RS=0, VT=2, K=1 |

## สมการหลักที่ใช้

- JFET / d-MOSFET (Shockley): `I_D = I_DSS (1 − V_GS / V_P)²`
- e-MOSFET (Square-law): `I_D = K (V_GS − V_T)²`
- Self-Bias: `V_GS = −I_D R_S`
- Divider: `V_G = V_DD × R_2 / (R_1 + R_2)`
- Feedback: `V_GS = V_DD − I_D (R_D + R_S)`
- Node: `V_S = I_D R_S`, `V_D = V_DD − I_D R_D`, `V_DS = V_DD − I_D (R_D + R_S)`
- Saturation: `V_DS ≥ V_GS − V_P` (JFET/d-MOSFET) หรือ `V_DS ≥ V_GS − V_T` (e-MOSFET)

## ผลคำนวณ Q-Point (ค่าตั้งต้น)

| กรณี | สถานะ | I_DQ (mA) | V_GSQ (V) | V_DSQ (V) | V_G (V) | V_S (V) | V_D (V) |
|---|---|---|---|---|---|---|---|
| EE01 | MODEL_VALID | 3.125 | -1.500 | 8.750 | -1.500 | 0.000 | 8.750 |
| EE02 | MODEL_VALID | 2.000 | -2.000 | 9.000 | 0.000 | 2.000 | 11.000 |
| EE03 | MODEL_VALID | 4.127 | -1.127 | 6.746 | 3.000 | 4.127 | 10.873 |
| EE04 | MODEL_VALID | 12.500 | 1.000 | 8.750 | 1.000 | 0.000 | 8.750 |
| EE05 | MODEL_VALID | 3.056 | -1.528 | 10.416 | 0.000 | 1.528 | 11.944 |
| EE06 | MODEL_VALID | 11.266 | 0.747 | 7.114 | 3.000 | 2.253 | 9.367 |
| EE07 | MODEL_VALID | 4.000 | 4.000 | 7.000 | 4.000 | 0.000 | 7.000 |
| EE08 | MODEL_VALID | 2.000 | 4.000 | 10.000 | 5.000 | 1.000 | 11.000 |
| EE09 | MODEL_VALID | 4.000 | 4.000 | 4.000 | 4.000 | 0.000 | 4.000 |

ทุกกรณีตั้งต้นอยู่ใน Saturation Region และไม่มีการเตือนทางวิศวกรรม

## คุณสมบัติของแอป

- เลือก preset EE01–EE09 แล้วโหลดวงจร/พารามิเตอร์ทันที
- ปรับพารามิเตอร์ด้วย slider หรือพิมพ์ตัวเลข (VDD, RD, RS, R1, R2, RG, VG, IDSS, VP, VT, K)
- แสดง KPI: I_DQ, V_GSQ, V_DSQ, V_G, V_S, V_D
- กราฟ Transfer Characteristic × Bias Line และ DC Drain Load Line (SVG)
- แผนผังวงจร Schematic แบบ dynamic ตามชนิดอุปกรณ์และรูปแบบไบอัส
- แสดงขั้นตอนการคำนวณ สมการ การเลือกรากทางฟิสิกส์ และตรวจสอบเงื่อนไข Saturation Region
- แจ้งเตือนกรณี Cutoff, Ohmic/Triode, V_DS < 0, V_GS > 0 ของ JFET และ input ไม่ถูกต้อง

## หลักฐานการตรวจสอบ (Engineering Validation)

ภาพหลักฐานทั้งหมดสร้างจากการรันไฟล์ `fet_bias_q_point_analyzer_lab_06.html` จริงด้วยค่าที่ระบุในแต่ละหัวข้อ

### 1. Coverage — ครบทั้ง EE01–EE09 (JFET / d-MOSFET / e-MOSFET)

| หลักฐาน | กรณีที่แสดง |
|---|---|
| ![EE01](docs/evidence/lab06-ee01-jfet-fixed.png) | EE01 · JFET Fixed Bias |
| ![EE02](docs/evidence/lab06-ee02-jfet-self.png) | EE02 · JFET Self-Bias (Transfer × Bias Line + Drain Load Line) |
| ![EE04](docs/evidence/lab06-ee04-dmosfet-fixed.png) | EE04 · d-MOSFET Fixed Bias (V_GS = +1 V ทำงานได้) |
| ![EE07](docs/evidence/lab06-ee07-emosfet-fixed.png) | EE07 · e-MOSFET Fixed Bias (Threshold Square-law) |
| ![EE09](docs/evidence/lab06-ee09-emosfet-feedback.png) | EE09 · e-MOSFET Drain-to-Gate Feedback (V_G ≈ V_D) |

> กรณี EE03, EE05, EE06, EE08 ใช้กลไกเดียวกับ preset ในแอป และให้ผลตามตาราง Q-Point ด้านบน

### 2. Equation Consistency — ตรวจสมการอย่างน้อย 3 ตัวอย่าง ครบทั้ง 3 ชนิดอุปกรณ์

| อุปกรณ์ / กรณี | สมการและผลที่ตรวจ | หลักฐาน |
|---|---|---|
| JFET · EE02 Self-Bias | `I_D = 8(1 − V_GS/(−4))²` และ `V_GS = −I_D(1)` → แก้สมการได้ `I_DQ = 2.000 mA`, `V_GSQ = −2.000 V`; ตรวจ `V_DSQ = 15 − 2(2+1) = 9.000 V` ตรงกับกราฟ và KPI | `lab06-ee02-jfet-self.png` |
| d-MOSFET · EE04 Fixed | `V_GS = V_G = +1.000 V`, `I_D = 8(1 − 1/(−4))² = 8(1.25)² = 12.500 mA`, `V_DSQ = 15 − 12.5(0.5) = 8.750 V ≥ V_GS − V_P = 5.000 V` (Saturation) | `lab06-ee04-dmosfet-fixed.png` |
| e-MOSFET · EE07 Fixed | `V_G = 4.000 V > V_T = 2.000 V`, `I_D = 1(4 − 2)² = 4.000 mA`, `V_DSQ = 15 − 4(2) = 7.000 V ≥ V_GS − V_T = 2.000 V` (Saturation) | `lab06-ee07-emosfet-fixed.png` |

### 3. Graphical Q-Point — จุดตัด Transfer/Bias และตำแหน่งบน Drain Load Line

ดู `lab06-ee02-jfet-self.png`: กราฟ A แสดง Transfer Curve (Shockley) ตัด Bias Line `V_GS = −I_D R_S` ที่ `(−2.000 V, 2.000 mA)` และกราฟ B แสดง Q อยู่บน DC Drain Load Line ที่ `(V_DSQ = 9.000 V, I_DQ = 2.000 mA)` ตรงกับค่า KPI และสมการ

### 4. Sensitivity — เปลี่ยนพารามิเตอร์แล้ว Q และกราฟเปลี่ยนตาม

เปลี่ยน `R_S` ของ EE02 จาก `1 kΩ` → `2 kΩ`:

| ค่า | ก่อน (R_S = 1 kΩ) | หลัง (R_S = 2 kΩ) | ทิศทางการเปลี่ยน |
|---|---|---|---|
| I_DQ | 2.000 mA | 1.219 mA | ลดลง (Bias Line ชันขึ้น → จุดตัดเลื่อนลง) |
| V_GSQ | −2.000 V | −2.438 V | ลบมากขึ้น |
| V_DSQ | 9.000 V | 10.123 V | เพิ่มขึ้น (I_D ลดลง แรงดันตกคร่อมโหลดลดลง) |

![Sensitivity EE02 R_S=2k](docs/evidence/lab06-sensitivity-ee02-rs2.png)

### 5. Model Limits — Cutoff และ Operating Region Warning

- **Cutoff:** EE07 ปรับ `V_G = 1 V` (< `V_T = 2 V`) → `I_DQ = 0 mA`, `V_GSQ = 1.000 V`, สถานะ **CUTOFF** พร้อมคำอธิบายว่าอุปกรณ์ไม่นำกระแส

  ![Cutoff EE07](docs/evidence/lab06-limit-cutoff-ee07-vg1.png)

- **Region Warning:** EE02 ปรับ `V_DD = 6 V` → `V_DSQ = 0.000 V < V_GSQ − V_P = 2.000 V` → สถานะ **REGION_WARNING** (Ohmic / Triode) แอปไม่ยืนยันว่าเป็น Q-point ที่ใช้ได้ภายใต้แบบจำลอง Shockley Saturation

  ![Region warning EE02 VDD=6](docs/evidence/lab06-limit-region-ee02-vdd6.png)

## หน่วย

V, kΩ, mA, mA/V²
