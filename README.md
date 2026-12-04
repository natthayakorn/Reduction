# CarbonCal · การลดการปล่อย (ต้นแบบ)

ต้นแบบหน้าจอเมนู **การลดการปล่อย** ของ CarbonCal: เป้าหมายและภาพรวม, มาตรการลด, โครงการ, ความคุ้มค่า (MACC), แผนจำลอง, รายงาน และหน้าบันทึกผล

> ใช้ **ข้อมูลตัวอย่าง** ทั้งหมด ไม่เชื่อมต่อระบบ CarbonCal จริง ไม่มี backend และไม่บันทึกข้อมูลใด ๆ (รีเฟรชหน้าแล้วข้อมูลกลับเป็นค่าเริ่มต้น)

## โครงสร้างไฟล์

| ไฟล์ | หน้าที่ |
|---|---|
| `index.html` | เว็บที่พร้อมใช้ เปิดในเบราว์เซอร์ได้เลย (ไฟล์เดียว ไม่ต้อง build) |
| `source/Reduction.dc.html` | ไฟล์ต้นฉบับจาก Claude Design canvas |
| `source/runtime.js` | ตัวแสดงผลขนาดเล็กที่ทำให้ไฟล์ต้นฉบับทำงานนอก canvas ได้ |
| `source/build_static.py` | สคริปต์สร้าง `index.html` ใหม่จากไฟล์ต้นฉบับ |
| `vercel.json` | ตั้งค่า Vercel (header ความปลอดภัย และไม่ให้ search engine เก็บหน้า) |

## ขึ้น GitHub

1. สร้าง repository ใหม่บน GitHub (แนะนำให้ตั้งเป็น Private)
2. อัปโหลดไฟล์ทั้งหมดในโฟลเดอร์นี้ (Add file → Upload files) หรือใช้คำสั่ง

```bash
git init
git add .
git commit -m "CarbonCal reduction prototype"
git branch -M main
git remote add origin https://github.com/<ชื่อบัญชี>/<ชื่อ-repo>.git
git push -u origin main
```

## ขึ้น Vercel

1. เข้า vercel.com → **Add New… → Project** → เลือก repository ที่เพิ่งสร้าง
2. Framework Preset เลือก **Other** · ไม่ต้องใส่ Build Command · Output Directory เว้นว่าง (ใช้ root)
3. กด **Deploy** จะได้ลิงก์ `https://<ชื่อ>.vercel.app`

หรือใช้ Vercel CLI จากในโฟลเดอร์นี้: `npx vercel` (ครั้งแรก) แล้ว `npx vercel --prod`

ถ้าไม่อยากให้คนทั่วไปเข้าได้ ให้เปิด **Deployment Protection** ในหน้า Settings ของโปรเจกต์บน Vercel

## แก้ไขแล้วสร้างใหม่

แก้ `source/Reduction.dc.html` แล้วรัน

```bash
python3 source/build_static.py
```

จะได้ `index.html` ใหม่ที่ root
