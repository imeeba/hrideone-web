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

## หน้าที่แปลงจากเว็บจริง (27 ธ.ค. 2569)

ทุกหน้าภาษาไทยของเว็บจริง (ดีไซน์ ณ วันที่ 27 ธ.ค. 2569) ถูกแปลงเป็น block ด้วยชุดสคริปต์ใน `scripts/convert/`

| ขั้น | ไฟล์ | ทำอะไร |
| --- | --- | --- |
| 1 | `render.py` | เปิดหน้าเว็บจริงใน Chromium แล้วเก็บ HTML, CSS และขนาดของแต่ละส่วน |
| 2 | `build.py <โฟลเดอร์> <ชื่อหน้า>` | แปลงเป็น block จริงด้วยตัว serialize ของ WordPress (ต้องมีเว็บในเครื่องจาก `scripts/local-setup.sh`) ได้ `content/pages/<ชื่อ>.html`, `assets/css/pages/<ชื่อ>.css` และ `assets/js/pages/<ชื่อ>.js` |
| 3 | `posts.py fetch|build` | บทความ 115 เรื่อง → `content/posts/<slug>.html` (block พื้นฐานล้วน) |

- ชื่อหน้าใช้ `__` แทน `/` เช่น `public-training__ahead` = `/public-training/ahead/` ใช้ template `page-v2`
- `hooks.py`: กติกาเฉพาะหน้า (`PAGE_HOOKS`, `prepare`, `finish`) `js/<ชื่อ>.js` และ `css/<ชื่อ>.css` คือสคริปต์และสไตล์ที่เขียนมือสำหรับหน้าที่เว็บจริงวาดด้วยสคริปต์ (Lean, The Round Table, Public Training)
- ทุก section ล็อกแบบ contentOnly: แก้ข้อความ รูป ลิงก์ได้ แต่ขยับ layout ไม่ได้ ภาพ infographic เป็นบล็อก `hri/svg` (วางโค้ด SVG ทั้งก้อนแทนของเดิม)
- รอบเรียน Public: แก้ในบล็อก "รอบเรียนและราคา" ท้ายหน้าหลักสูตร (แบบเก็บวันที่อย่างเดียว) หน้า Public Training อ่านจากทุกหน้าเองด้วยบล็อก `hri/public-schedule` หลักสูตรที่ไม่มีหน้าในเว็บนี้ (KEI Japan, Driving Growth, Winning Negotiation, TEN X) ใส่วันที่ในบล็อกตารางของหน้า Public Training
- วันที่ที่เขียนเป็นข้อความในหน้าหลักสูตร (ภาพเปิด กล่องราคา) เป็นข้อความธรรมดา ต้องแก้ตรงนั้นด้วยเมื่อเปลี่ยนรอบ
- ฟอร์มของทุกหน้าคือ `hri/lead-form` ปุ่มที่มี class `hri-ask` เปิดกล่องฟอร์ม (`hri-dlg`)
- ลิงก์เก่าในบทความ (`/consulting/`, `/coaching/…`, `/special-project/…`, `/topic_…`) ถูกส่งต่อด้วย `hri-core/data/redirects.json`

## เพิ่มหน้า

1. วางไฟล์ `content/pages/<slug>.html` (บรรทัดแรกเป็น JSON ใน `<!-- hri-page … -->` ตามด้วย block markup)
2. Merge แล้วรอ deploy
3. ผู้ดูแลที่ล็อกอินอยู่เรียก `POST /wp-json/hri/v1/import {"slug":"<slug>"}` ตัวนำเข้าดึงรูปเข้าคลังสื่อให้ ไม่ทับหน้าที่มีอยู่แล้ว (ใส่ `"force":true` เพื่อทับ, `"type":"post"` สำหรับบทความใน `content/posts/`)

## ค้างไว้

- ภาษาอังกฤษและญี่ปุ่นยังไม่ทำ (รอคำสั่ง) ยังไม่มีปลั๊กอินหลายภาษา
- โค้ดหลักสูตรแบบเก่า (`content-model`, `trainers`, `course-card`, `course-filter`, `languages`, `polylang`) ยังโหลดอยู่เพราะค้นหา/schema อ้างถึง ซ่อนเมนูหลังบ้านไว้แล้ว
- ภาพเคลื่อนไหว "ตัดขั้นตอน" ของหน้า Lean ไม่ได้ย้ายมา (แสดงผลลัพธ์สุดท้าย กดแท็บเปลี่ยนธุรกิจได้)
- `/the-round-table/` เป็นหน้าปุ่มลิงก์ไปแพลตฟอร์ม ไม่ฝังหน้า login
- รูปในบทความ 9 รูปหายจากเว็บจริงอยู่ก่อนแล้ว (ปี 2564–2567) และวิดีโอ 1 คลิปในบทความเปิดตัวไม่ได้ย้าย
- ก่อนขึ้นจริง: เปิด search engine, ตั้งอีเมลรับ lead, ตรวจ redirect จากเว็บจริงให้ครบ
