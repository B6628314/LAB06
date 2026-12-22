# Lab 06 — Design Document: FET Bias & Q-Point Analyzer

## 1. Problem Statement

นักศึกษาต้องการเครื่องมือสำหรับวิเคราะห์จุดทำงาน DC (Q-Point) ของ FET ทั้ง 3 ตระกูล (JFET, d-MOSFET, e-MOSFET) ผ่านวงจรไบอัสที่เรียนใน Engineering Electronics เพื่อให้เห็นความสัมพันธ์ระหว่างสมการอุปกรณ์ สมการไบอัส กราฟ และเงื่อนไข Operating Region ในที่เดียว

## 2. Functional Requirements

| ID | Requirement |
|---|---|
| FR-01 | ระบบต้องรองรับกรณีศึกษา EE01–EE09 ครบทั้ง 3 ชนิด FET และ 4 รูปแบบไบอัส |
| FR-02 | ระบบต้องรับพารามิเตอร์ V_DD, R_D, R_S, R_1, R_2, R_G, V_G, I_DSS, V_P, V_T, K ตามชนิดอุปกรณ์ และแสดงหน่วยชัดเจน |
| FR-03 | ระบบต้องคำนวณ I_DQ, V_GSQ, V_DSQ และแรงดันโหนด V_G, V_S, V_D จากพารามิเตอร์ปัจจุบัน |
| FR-04 | ระบบต้องแสดงขั้นตอนสมการ การแทนค่า และการเลือกรากทางฟิสิกส์ |
| FR-05 | ระบบต้องตรวจสอบ Operating Region และรายงานสถานะ MODEL_VALID / CUTOFF / REGION_WARNING / INPUT_INVALID |
| FR-06 | ระบบต้องวาดกราฟ Transfer Characteristic × Bias Line และ DC Drain Load Line พร้อมตำแหน่ง Q-point |
| FR-07 | ระบบต้องวาดแผนผังวงจร (Schematic) ให้สอดคล้องกับชนิด FET และรูปแบบไบอัส |
| FR-08 | ระบบต้องอัปเดตผลลัพธ์และกราฟทันทีเมื่อผู้ใช้เปลี่ยนพารามิเตอร์ |

## 3. Non-functional Requirements

| ID | Requirement |
|---|---|
| NFR-01 | หน่วยต้องสอดคล้องกันทั้งระบบ (V, kΩ, mA, mA/V²) และไม่แสดงผลสำเร็จหากอินพุตไม่ถูกต้อง |
| NFR-02 | แอปหลักต้องเป็นไฟล์ HTML เดียว เปิดใช้งานได้โดยไม่ต้อง build หรือติดตั้ง dependency |
| NFR-03 | ผลคำนวณใน JavaScript และ Python reference solver ต้องตรงกัน |
| NFR-04 | UI ต้องเป็นภาษาไทย อ่านง่าย และแยกสถานะปกติ/เตือนด้วยสีอย่างชัดเจน |

## 4. Acceptance Criteria

| ID | Input / เงื่อนไข | Expected Behavior |
|---|---|---|
| AC-01 | EE02: V_DD=15, R_D=2, R_S=1, I_DSS=8, V_P=−4 | ได้ I_DQ = 2.000 mA, V_GSQ = −2.000 V, V_DSQ = 9.000 V, สถานะ MODEL_VALID |
| AC-02 | EE04: V_G = +1 V | d-MOSFET ทำงานได้ที่ V_GS = +1.000 V, I_DQ = 12.500 mA, V_DSQ = 8.750 V |
| AC-03 | EE07: ลด V_G ให้ต่ำกว่า V_T (เช่น V_G = 1 V, V_T = 2 V) | ต้องรายงาน CUTOFF และ I_DQ = 0 mA |
| AC-04 | EE02: เปลี่ยน V_DD = 6 V | ต้องรายงาน REGION_WARNING เมื่อ V_DSQ < V_GSQ − V_P |
| AC-05 | เปลี่ยน R_S ของ EE02 จาก 1 kΩ เป็น 2 kΩ | จุด Q และเส้น Bias Line ต้องเปลี่ยนตาม (`I_DQ` ลดลงเป็น 1.219 mA) |
| AC-06 | กำหนด V_P ≥ 0 สำหรับ JFET | ต้องรายงาน INPUT_INVALID |

## 5. Out-of-Scope

- AC analysis / ความถี่ตอบสนอง / การทดสอบ transient
- แบบจำลอง SPICE ระดับลึก (การใช้ ngspice เป็นเพียง netlist อ้างอิงในโฟลเดอร์ `spice/` เท่านั้น)
- วงจรหลายทรานซิสเตอร์หรือ integrated circuit
- งานออกแบบ PCB / ฮาร์ดแวร์จริง

## 6. Input / Output Contract

### Inputs

| พารามิเตอร์ | หน่วย | ใช้กับ |
|---|---|---|
| V_DD | V | ทุกวงจร |
| R_D, R_S | kΩ | ทุกวงจร (R_S = 0 ได้ใน Fixed/Feedback) |
| R_G | kΩ | Gate resistor (อุดมคติ DC ไม่มีกระแส) |
| R_1, R_2 | kΩ | Voltage-Divider Bias |
| V_G | V | Fixed Bias |
| I_DSS | mA | JFET, d-MOSFET (ต้อง > 0) |
| V_P = V_GS(off) | V | JFET, d-MOSFET (ต้อง < 0) |
| V_T | V | e-MOSFET (ต้อง > 0) |
| K | mA/V² | e-MOSFET (ต้อง > 0) |

### Outputs

| Output | หน่วย | หมายเหตุ |
|---|---|---|
| I_DQ | mA | กระแส Drain ที่จุดทำงาน |
| V_GSQ, V_DSQ | V | แรงดัน Gate–Source และ Drain–Source |
| V_G, V_S, V_D | V | แรงดันโหนดหลัก |
| status | — | MODEL_VALID / CUTOFF / REGION_WARNING / INPUT_INVALID |
| warnings | — | คำอธิบายกรณี Cutoff / Region / Model limit |
| steps | — | สมการ การแทนค่า และเหตุผลการเลือกราก |

## 7. Equations

- Shockley (JFET, d-MOSFET): `I_D = I_DSS (1 − V_GS / V_P)²`, ใช้เมื่อ `V_GS > V_P`
- Square-law (e-MOSFET): `I_D = K (V_GS − V_T)²`, ใช้เมื่อ `V_GS > V_T`
- Fixed Bias: `V_GS = V_G − I_D R_S`
- Self-Bias: `V_G ≈ 0`, `V_GS = −I_D R_S`
- Voltage Divider: `V_G = V_DD R_2 / (R_1 + R_2)`, `V_GS = V_G − I_D R_S`
- Feedback: `V_GS = V_DD − I_D(R_D + R_S)`
- Node voltages: `V_S = I_D R_S`, `V_D = V_DD − I_D R_D`, `V_DS = V_DD − I_D(R_D + R_S)`
- Saturation check: `V_DS ≥ V_GS − V_P` (JFET/d-MOSFET) หรือ `V_DS ≥ V_GS − V_T` (e-MOSFET)

## 8. Architecture / Data Flow

```mermaid
flowchart LR
    A[User Inputs / Preset EE01–EE09] --> B[Validate Units & Ranges]
    B -->|invalid| E[INPUT_INVALID + warning]
    B --> C[Device Model Shockley / Square-law]
    C --> D[Bias Relation + Physical Root Selection]
    D --> F[Q-Point & Node Voltages]
    F --> G[Operating Region Check]
    G --> H[KPI + Status / Warning]
    F --> I[Transfer × Bias Graph]
    F --> J[Drain Load Line]
    F --> K[Step-by-step Equations]
    P[Preset/Schematic builder] --> L[Circuit Schematic SVG]
```

### Module mapping

| Module | หน้าที่ |
|---|---|
| `fet_bias_q_point_analyzer_lab_06.html` | UI, solver, graph/schematic rendering ทั้งหมด (JavaScript) |
| `src/fet_analyzer/presets.py` | ชุดพารามิเตอร์อ้างอิง EE01–EE09 |
| `src/fet_analyzer/solver.py` | Python reference solver ที่ให้ผลตรงกับ JS |
| `src/generate_outputs.py` | สร้าง `outputs/q_point_results.json` และ `outputs/q_point_summary.csv` |
| `app.py` | Flask server + JSON API (`/api/presets`, `/api/solve`) สำหรับ deploy |

**Design reviewed and approved by me** — เลือกโครงสร้างที่แยก solver ออกจาก UI เพื่อให้ตรวจสอบผลกับ Python ได้ และยังคงข้อดีของแอป HTML เดียวที่เปิดรันได้ทันที
