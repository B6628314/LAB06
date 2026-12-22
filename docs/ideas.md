# Lab 06 — Ideas & Scope (FET Bias & Q-Point Analyzer)

## Before AI (Student's own idea)

- **ผู้ใช้:** นักศึกษาวิชา Engineering Electronics และผู้ที่ต้องการทบทวนการหาจุดทำงาน DC ของ FET
- **ปัญหา:** การหาจุด Q ของ FET ต้องแก้สมการอุปกรณ์ (Shockley / Square-law) ร่วมกับสมการไบอัส และต้องตรวจว่าเลือก Physical Root ถูกต้องหรือไม่ รวมถึงตรวจสอบ Operating Region (Saturation / Ohmic / Cutoff) ซึ่งทำมือซ้ำ ๆ แล้วผิดพลาดง่าย โดยเฉพาะ d-MOSFET ที่ V_GS เป็นบวกได้ และ e-MOSFET ที่ต้องเทียบกับ V_T
- **Inputs:** ชนิด FET (JFET / d-MOSFET / e-MOSFET), รูปแบบไบอัส (Fixed / Self / Divider / Drain-to-Gate Feedback), V_DD, R_D, R_S, R_G, R_1, R_2, I_DSS, V_P, V_T, K, V_G
- **Outputs:** I_DQ, V_GSQ, V_DSQ, V_G, V_S, V_D, Operating Status/Warning, ขั้นตอนการคำนวณและสมการ, กราฟ Transfer Characteristic × Bias Line และ DC Drain Load Line, แผนผังวงจร
- **สิ่งที่ต้องระวังทาง Engineering Electronics:**
  - หน่วยต้องสอดคล้องกัน (V, kΩ, mA, mA/V²)
  - JFET/d-MOSFET ใช้ Shockley ได้เมื่อ V_GS ≥ V_P และตรวจ V_DS ≥ V_GS − V_P
  - e-MOSFET ใช้ I_D = K(V_GS − V_T)² เมื่อ V_GS > V_T ไม่ใช้ Shockley แทน
  - JFET ไม่ควรมี V_GS > 0 โดยไม่เตือน
  - ต้องเลือกรากสมการกำลังสองที่มีความหมายทางฟิสิกส์
  - แสดง Cutoff / Region Warning แทนการยืนยัน Q-point ผิด ๆ

### Scope ที่ร่างเอง

- **ชื่อโปรเจกต์:** FET Bias & Q-Point Analyzer (ต่อยอดจาก JFET Analyzer ใน Lab 5)
- **Problem Statement:** ต้องการเครื่องมือโต้ตอบที่ช่วยให้ผู้ใช้เลือกวงจรไบอัส FET ทั้ง 9 กรณี (EE01–EE09) ปรับพารามิเตอร์ แล้วเห็นจุด Q สมการ และกราฟที่สอดคล้องกันทันที พร้อมแจ้งเตือนเมื่อแบบจำลองไม่ครอบคลุมสภาวะนั้น
- **Minimum Features:**
  - Preset EE01–EE09 ครบทั้ง 3 ชนิดอุปกรณ์ และ 4 รูปแบบไบอัส
  - ปรับพารามิเตอร์ด้วย slider/ตัวเลข แล้วคำนวณใหม่ทันที
  - แสดง KPI, กราฟ Transfer × Bias Line, Drain Load Line, Schematic และสมการทีละขั้น
  - ตรวจ Saturation Region และแจ้ง Cutoff / Input Invalid
- **Out-of-Scope:** AC analysis, transient, parasitic/ความถี่สูง, การจำลองระดับ transistor ละเอียด (SPICE model เต็มรูปแบบ), งานหลายอุปกรณ์ (multi-transistor)

## AI Review

1. **ข้อเสนอ:** ควรตรวจ Operating Region ทุกครั้งหลังแก้สมการ ไม่ควรเชื่อผลจากสมการ Shockley อย่างเดียว
   - **ตัดสินใจ:** ยอมรับ — เพิ่มขั้นตอนที่ 5 ตรวจ `V_DSQ ≥ V_GSQ − V_P` หรือ `V_DSQ ≥ V_GSQ − V_T` และเปลี่ยนสถานะเป็น `REGION_WARNING` เมื่อไม่ผ่าน
2. **ข้อเสนอ:** ควรแยกการคำนวณเป็นฟังก์ชันเดียว (`solveCircuit`) ที่คืนทั้งค่า Q-point, status, warnings และ steps
   - **ตัดสินใจ:** ยอมรับ — ช่วยให้ UI และ Python reference solver ใช้ผลชุดเดียวกัน และง่ายต่อการตรวจสอบ
3. **ข้อเสนอ:** ควรเพิ่มกราฟ Bias Line บนแกนเดียวกับ Transfer Curve
   - **ตัดสินใจ:** ยอมรับ — ทำให้เห็นจุดตัด (V_GSQ, I_DQ) ตามหลักการในใบงาน
4. **ข้อเสนอ:** ควรเพิ่ม preset EE01 และ EE05 เองแม้ใบงานไม่ได้กำหนดค่าตัวอย่าง
   - **ตัดสินใจ:** ยอมรับ — เลือกค่าที่สอดคล้องกับหลักการ (EE01 Fixed Bias V_G = −1.5 V, EE05 d-MOSFET Self-Bias R_S = 0.5 kΩ)
5. **ข้อเสนอ:** ควรใช้ Flask + Vercel เพื่อ deploy
   - **ตัดสินใจ:** ยอมรับเฉพาะส่วนที่จำเป็น — แอปหลักเป็น HTML เดียวที่รันได้ทันที และเพิ่ม `app.py` ไว้เป็นทางเลือกสำหรับ serve/API
