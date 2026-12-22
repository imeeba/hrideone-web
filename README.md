# hrideone-web

เว็บไซต์ HRI DeOne ที่สร้างด้วย WordPress block ล้วน (Block Theme + ปลั๊กอินของเราเอง 1 ตัว) ไม่ใช้ page builder

**อ่านก่อนเริ่มงาน: [`docs/HANDOFF.md`](docs/HANDOFF.md)**

## โครงสร้าง

```
tokens/                  สี ฟอนต์ ขนาด ระยะ → `node tokens/build.mjs` สร้าง theme.json (ห้ามแก้ theme.json ตรง)
wp-content/themes/hri-theme/     หน้าตา: templates, header, footer, base.css, ฟอนต์
wp-content/plugins/hri-core/     ฟีเจอร์: block ของเรา, รอบเรียน, ฟอร์ม, ค้นหา, SEO/schema, redirect
content/pages/           เนื้อหาหน้าที่เตรียมไว้ให้ตัวนำเข้า (inc/importer.php) สร้างบนเว็บ
scripts/                 เว็บทดสอบในเครื่อง, ตรวจ a11y/คีย์บอร์ด/layout, ย่อ CSS, ย่อฟอนต์
docs/                    คู่มือส่งต่องาน โฮสต์ ความปลอดภัย การเฝ้าระวัง (docs/archive = เวอร์ชันแรกของเว็บ)
```

## ทดสอบในเครื่อง

```
scripts/local-setup.sh [โฟลเดอร์] [พอร์ต]   # ค่าเริ่มต้น ../hri-local, 8899 → http://127.0.0.1:8899/wp/ (admin / admin)
```

แก้ CSS แล้วรัน `node scripts/minify-css.mjs` และ commit ไฟล์ `.min.css` ด้วย

## Deploy

Merge เข้า `main` → GitHub Actions ส่งธีมและปลั๊กอินขึ้น <https://new.hrideone.com> เอง (5–10 นาที) ไม่แตะเนื้อหาในเว็บ
Production ไม่ได้ deploy จากที่นี่

## หลักการ

- ปลั๊กอินน้อยที่สุด: hri-core, The SEO Framework และของโฮสต์
- ธีมทำเฉพาะหน้าตา ฟีเจอร์ทั้งหมดอยู่ใน hri-core
- ไม่มีข้อมูลลับใน repo นี้
