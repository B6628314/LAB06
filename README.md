# ENG29 2121 · Lab 06 — FET Bias & Q-Point Analyzer

ระบบวิเคราะห์จุดทำงาน DC (Q-Point) แบบโต้ตอบ สำหรับ **JFET, d-MOSFET และ e-MOSFET** (N-channel) ครอบคลุม 9 กรณีศึกษา EE01–EE09 รองรับ Fixed Bias, Self-Bias, Voltage-Divider Bias และ Drain-to-Gate Feedback

## ไฟล์ในโปรเจกต์

| ไฟล์ | คำอธิบาย |
|---|---|
| `fet_bias_q_point_analyzer_lab_06.html` | เว็บแอปหลัก (HTML เดี่ยว ใช้ Tailwind CDN + SVG กราฟ/แผนผังวงจร) — ปรับพารามิเตอร์ผ่าน slider/ตัวเลข คำนวณ Q-Point แสดงสมการทีละขั้นและตรวจสอบ Saturation Region |
| `Lab06_FET_AI_Development_2-2569.html` | เอกสาร Engineering Requirements / แนวทางพัฒนา (Student-designed Web UI) |

## วิธีใช้งาน

เปิดไฟล์ `fet_bias_q_point_analyzer_lab_06.html` ในเบราว์เซอร์ได้ทันที (ไม่ต้องติดตั้งอะไรเพิ่ม) หรือรันผ่าน local server:

```bash
python -m http.server 8000
# แล้วเปิด http://localhost:8000/fet_bias_q_point_analyzer_lab_06.html
```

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

## หน่วย

V, kΩ, mA, mA/V²
