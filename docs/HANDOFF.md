# HANDOFF

เว็บ v2 (ธันวาคม 2569): สร้างหน้าของ hrideone.com ที่ใช้งานอยู่ใหม่เป็น WordPress block บน new.hrideone.com ภาษาไทยก่อน
เวอร์ชันแรกของเว็บ (หลักสูตรเป็น post type, 3 ภาษาด้วย Polylang) อยู่ใน `docs/archive/` และประวัติ git

## ข้อตกลง

- URL ทุกหน้าเหมือนเว็บเดิม ภาษาไทยอยู่ที่ราก ยังไม่มีปลั๊กอินหลายภาษา
- 1 หลักสูตร = 1 หน้า ราคาและรอบเรียนแก้ในบล็อก "รอบเรียนและราคา" ของหน้านั้นที่เดียว
- แท็บและขั้นตอนเปลี่ยนเมื่อผู้ใช้กดเท่านั้น ห้ามเปลี่ยนตามการเลื่อน (มือถือแสดงครบทุกแผง)
- หน้าหลักสูตรใช้ template `page-course`: เมนูหลักเลื่อนหายไป เหลือเมนูหลักสูตร
- ฟอนต์: IBM Plex Sans Thai ทั้งเว็บ, Fraunces เฉพาะหัวข้ออังกฤษใหญ่ ตัวเลข และคำโปรย
- staging ต้องปิด search engine ไว้ (`blog_public` = 0) ซึ่งทำให้ฟอร์มบันทึก lead อย่างเดียว ไม่ส่งอีเมล เว้นแต่ตั้ง `HRI_LEAD_NOTIFY`

## หน้าหลักสูตรทำงานอย่างไร

| ส่วน | บล็อก |
| --- | --- |
| ภาพเปิด | Cover สไตล์ "ภาพเปิดหน้าหลักสูตร" + `hri/word-rotator` |
| เมนูหลักสูตร | `hri/course-nav` อ่านจากส่วนของหน้า (Group) ที่ตั้งชื่อและมี HTML anchor |
| เปรียบเทียบ | `hri/compare` |
| การ์ดปัญหา | Group class `hri-grid-4` + `hri/flip-card` (บล็อกแรก = หน้า, บล็อกที่สอง = หลัง) |
| ผลลัพธ์, LEADER, วิทยากร | `hri/tabs` (layout quadrant / journey / people) + `hri/tab` |
| เสียงผู้เรียน | `hri/video-card` (ลิงก์ไป YouTube ไม่โหลด player) |
| ราคา | `hri/course-runs` |
| FAQ | บล็อก Details ของ WordPress → ออก FAQPage schema เอง |
| สอบถาม | Group สไตล์ "กล่องฟอร์มติดต่อ" + `hri/lead-form` แบบสั้น |

- `inc/runs.php`: อ่านข้อมูลจากบล็อกราคา → เก็บสำเนาใน post meta `_hri_course` ตอนบันทึก (หน้า Public Training จะใช้รวมรอบ) → Course schema → block binding `hri/course` (เลขรุ่น ราคา ลิงก์สมัคร ที่แสดงซ้ำในบล็อกอื่นของหน้า)
- รอบที่วันเรียนสุดท้ายผ่านไปแล้วหายจากหน้าเอง ราคาเปลี่ยนเป็นราคาปกติเองเมื่อถึงวันที่กำหนด
- ส่วนแก้ไขของบล็อก: `assets/js/editor.js` (JavaScript ธรรมดา ไม่มี build) หน้าเว็บ render ด้วย PHP ใน `blocks/<ชื่อ>/render.php`

## เพิ่มหน้า

1. วางไฟล์ `content/pages/<slug>.html` (บรรทัดแรกเป็น JSON ใน `<!-- hri-page … -->` ตามด้วย block markup)
2. Merge แล้วรอ deploy
3. ผู้ดูแลที่ล็อกอินอยู่เรียก `POST /wp-json/hri/v1/import {"slug":"<slug>"}` ตัวนำเข้าดึงรูปเข้าคลังสื่อให้ ไม่ทับหน้าที่มีอยู่แล้ว

## ค้างไว้

- โค้ดหลักสูตรแบบเก่า (`content-model`, `trainers`, `course-card`, `course-filter`, `languages`, `polylang`) ยังโหลดอยู่เพราะค้นหา/schema/เมนูอ้างถึง ซ่อนเมนูหลังบ้านไว้แล้ว ลบตอนทำหน้า In-House
- ย้าย redirect 43 รายการจากเว็บจริงมาใส่ `hri-core/data/redirects.json`
