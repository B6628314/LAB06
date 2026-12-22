# SPICE Reference Netlists (Lab 06)

netlist อ้างอิงสำหรับตรวจสอบ Q-point ด้วย ngspice (ไม่ใช่ส่วนที่แอป Web ใช้คำนวณ)

| ไฟล์ | กรณี |
|---|---|
| `ee02_jfet_self_bias.cir` | EE02 — JFET Self-Bias |
| `ee04_dmosfet_fixed.cir` | EE04 — d-MOSFET Fixed Bias |
| `ee07_emosfet_fixed.cir` | EE07 — e-MOSFET Fixed Bias |
| `ee09_emosfet_feedback.cir` | EE09 — e-MOSFET Drain-to-Gate Feedback |

## วิธีรัน (ถ้าติดตั้ง ngspice)

```bash
ngspice -b spice/ee02_jfet_self_bias.cir
```

> หมายเหตุ: netlist เหล่านี้เป็นแบบจำลอง Level-1 สำหรับทบทวนแนวคิด และยังไม่ได้บันทึกผลรัน ngspice ใน repo นี้ — ผล Q-point ที่ยืนยันแล้วมาจาก solver ของแอปและ `src/fet_analyzer/solver.py` (ดู `outputs/q_point_results.json` และ `docs/validation.md`)
