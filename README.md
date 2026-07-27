# EduPlatform - Asinxron FastAPI O'quv va Freelance Platformasi

Ushbu platforma zamonaviy IT-kurslarni o'rganish, kurslar sotuvini amalga oshirish va freelance bo'sh ish o'rinlari hamda mutaxassislar portfelini shakllantirish uchun mo'ljallangan. Kod to'liq **asinxron (async/await)** prinsiplarga asoslangan, sodda va tushunarli yozilgan.

Dizayn qismi zamonaviy **Vanilla CSS** orqali glassmorphism uslubida, to'q fon (dark mode) va yorqin ranglar uyg'unligida yasalgan.

---

## 🛠️ Texnologiyalar

- **Backend:** FastAPI (Python 3.12)
- **Ma'lumotlar bazasi:** SQLite (Asinxron `aiosqlite` drayveri orqali)
- **Frontend:** HTML5, Premium Vanilla CSS, JavaScript (AJAX + Interaktiv Video Player)
- **Konteynerizatsiya:** Docker & Docker Compose

---

## 📂 Foydalanuvchi Rollari va Imkoniyatlari

Ro'yxatdan o'tishda foydalanuvchilar 3 xil roldan birini tanlaydilar:

1. **O'quvchi (Student):**
   - Barcha ochiq (bepul) kurslarni tomosha qilishi mumkin.
   - Yopiq (pullik) kurslarni qulf statusi bilan ko'radi va ularning videosini ko'ra olmaydi.
   - Shaxsiy hisobini (balansini) to'ldirib, yetarli mablag' yig'ilganda kursni sotib olishi va darslarni ochishi mumkin.
   - Freelance hubdagi barcha bo'sh ish o'rinlari va freelancerlar ro'yxatini ko'ra oladi.

2. **O'qituvchi (Teacher):**
   - Kurs yaratish: nom, tavsif, narx (0 so'm - bepul) va video darslik havolasini belgilaydi.
   - O'zi yuklagan kurslar ro'yxatini va har bir kurs necha marta sotilganini ko'ra oladi.
   - Shaxsiy balansida kurslar sotuvidan tushgan umumiy daromadini kuzatadi.

3. **Freelancer & Ish beruvchi (Freelancer / Employer):**
   - O'z xizmatlarini reklama qilish uchun shaxsiy **Rezume** (mutaxassislik, ko'nikmalar, stavka, batafsil ma'lumot) yaratishi va tahrirlashi mumkin.
   - Ish beruvchi sifatida yangi **Vakansiya / Loyiha** (nomi, tavsifi, budjeti) e'lon qila oladi.
   - Boshqa freelancerlar va loyihalar bilan tanishishi mumkin.

---

## 🚀 Ishga Tushirish Yo'riqnomasi

Loyihani ishga tushirishning ikkita yo'li mavjud. Ustozingiz uchun **1-usul (Docker)** tavsiya etiladi.

### 🐳 1-Usul: Docker va Docker Compose orqali (Tavsiya etiladi)

Ushbu usulda kompyuteringizga Python yoki boshqa kutubxonalarni o'rnatish talab etilmaydi. Faqatgina kompyuterda **Docker Desktop** o'rnatilgan va yoniq bo'lishi kifoya.

1. Terminalni (yoki Powershell/CMD) oching va loyiha papkasiga o'ting:
   ```bash
   cd "d:\Fast Api edu"
   ```
2. Loyihani qurish va ishga tushirish buyrug'ini bering:
   ```bash
   docker compose up --build
   ```
3. Jarayon yakunlangach (u avtomatik tarzda kutubxonalarni yuklab oladi), brauzeringizda quyidagi manzilga kiring:
   👉 **[http://localhost:8000](http://localhost:8000)**

*Konteynerni to'xtatish uchun terminal oynasida `Ctrl + C` tugmalarini bosing yoki boshqa terminalda `docker compose down` buyrug'ini yuboring.*

---

### 🐍 2-Usul: Mahalliy Python muhitida ishga tushirish

Agar loyihani mahalliy kompyuteringizda Docker'siz, standart Python orqali ishga tushirmoqchi bo'lsangiz:

1. Terminalda loyiha papkasiga o'ting:
   ```bash
   cd "d:\Fast Api edu"
   ```
2. Virtual muhitni yarating va faollashtiring (Windows tizimi uchun):
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Kerakli barcha kutubxonalarni o'rnating:
   ```bash
   pip install -r requirements.txt
   ```
4. FastAPI serverini ishga tushiring:
   ```bash
   python -m uvicorn main:app --reload
   ```
5. Brauzerda quyidagi manzilni oching:
   👉 **[http://localhost:8000](http://localhost:8000)**
