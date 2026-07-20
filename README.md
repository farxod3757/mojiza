# 🌿 Mojiza — Premium Bog'cha Boshqaruv Tizimi

**4-BOSQICH: Tarbiyachi Paneli + To'lov + Fikr-mulohaza + Yangiliklar + Reyting + Telegram Bot**

> 1, 2 va 3-bosqichdagi hech qanday kod o'zgartirilmagan yoki buzilmagan — faqat
> yangi funksiyalar qo'shildi va mavjud tizim bilan to'liq integratsiya qilindi.

## 📁 Loyiha tuzilmasi

```
mojiza/
├── config/            # Django sozlamalari, asosiy URL, WSGI/ASGI
├── accounts/          # User modeli, login, admin CRUD + YANGI: TelegramLoginToken
├── dashboard/         # Rol asosidagi Dashboard, Profil
├── core/              # Bosh sahifa, 404/500, dict_get shablon filteri
├── groups/            # Guruhlar CRUD — 2-bosqich
├── children/          # Bolalar CRUD + Ota-ona ko'rinishi — 2 va 3-bosqich
├── gallery/            # Guruh rasmlari/videolari — 3-bosqich
├── care_notes/         # Tarbiyachi izohlari + YANGI: Kunlik mashg'ulotlar
├── development/         # Bola rivojlanish ko'rsatkichlari — 3-bosqich
├── attendance/           # Davomat — 3-bosqich
├── notifications/         # Bildirishnomalar + YANGI: Admin broadcast
├── teacher_portal/        # YANGI (4-bosqich): Tarbiyachi paneli
├── payments/                # YANGI (4-bosqich): To'lov tizimi
├── feedback/                 # YANGI (4-bosqich): Fikr / Taklif / Murojaat
├── news/                      # YANGI (4-bosqich): Yangiliklar
├── ratings/                    # YANGI (4-bosqich): Reyting tizimi
├── bot/                          # YANGI (4-bosqich): Telegram bot (aiogram)
├── templates/, static/, media/
├── requirements.txt
├── .env.example
└── manage.py
```

## ✨ 4-bosqichda qo'shilgan funksiyalar

### 1. Tarbiyachi Paneli (`/teacher/`)
- **Mening guruhim** — faqat o'ziga biriktirilgan guruh(lar) va bolalar
- **Davomat** — kun va guruh bo'yicha barcha bolalarga bir vaqtda "Kelgan/Kelmagan/Kech qolgan" belgilash
- **Galereya yuklash** — guruh uchun rasm yoki video yuklash
- **Izoh yozish** — har bir bola uchun kundalik izoh
- **Rivojlanishni baholash** — 5 ta ko'rsatkich (0-100%) bo'yicha baholash
- **Kunlik mashg'ulotlar** — guruh uchun kunlik dars/faoliyat yozuvlari
- Xavfsizlik: tarbiyachi **faqat o'z guruhi/bolalariga** murojaat qila oladi — boshqa
  tarbiyachining bolasiga URL orqali kirishga urinish **404** bilan yakunlanadi
  (test qilingan)

### 2. To'lov tizimi (`/payments/`)
- Administrator **standart oylik narxni** belgilaydi (`Sozlamalar`)
- Har bir bola uchun oylik **to'lov hisobi (Invoice)** yaratiladi
- To'lovni **bo'lib-bo'lib** (installment) qabul qilish mumkin
- **To'langan summa**, **qolgan summa**, **to'lov foizi** avtomatik hisoblanadi
- Holat avtomatik aniqlanadi: **"To'liq to'landi"** / **"Qisman to'landi"** / **"To'lanmagan"**
- Ota-ona **faqat o'z farzandining** to'lovlarini ko'radi (test qilingan)

### 3. Fikr va takliflar (`/feedback/`)
- Ota-ona **Fikr / Taklif / Murojaat** yubora oladi
- Administrator barcha murojaatlarni ko'radi, turi/holati bo'yicha filtrlaydi va **javob yozadi**
- Ota-ona o'z murojaati va unga berilgan javobni ko'radi

### 4. Yangiliklar va Bildirishnomalar
- **Yangiliklar** (`/news/`) — Administrator e'lon/yangilik joylaydi (rasm bilan),
  barcha foydalanuvchilarga (Admin/Tarbiyachi/Ota-ona) ko'rinadi
- **Bildirishnoma yuborish** (`/notifications/admin/send/`) — Administrator
  **barcha ota-onalarga** yoki **tanlangan guruh ota-onalariga** xabar yuboradi
  (bir martalik amal — `bulk_create` orqali barcha qabul qiluvchilarga yaratiladi)

### 5. Reyting tizimi (`/ratings/`)
- Ota-ona farzandining tarbiyachisiga **1-5 yulduz + izoh** bilan baho beradi
  (bitta ota-ona bitta tarbiyachiga bir oyda faqat bitta baho beradi — qayta
  baholasa, avvalgi baho yangilanadi)
- Administrator panelida oylik **TOP 3 eng yaxshi tarbiyachi** (o'rtacha yulduz bo'yicha)
  va **TOP 10 eng faol bola** ko'rinadi

  > ⚠️ **Muhim izoh**: loyihada bolalar uchun alohida "faollik balli" tizimi
  > (masalan o'yin yoki mashg'ulot ballari) mavjud emasligi sababli, "eng faol
  > bola" mezoni sifatida **shu oydagi davomat (necha kun kelgani)** ishlatildi —
  > bu haqiqiy, tizimda mavjud ma'lumotlarga asoslangan yagona ob'ektiv mezon.
  > Agar boshqa mezon (masalan alohida "faollik" tizimi) kerak bo'lsa, buni
  > alohida topshiriq sifatida bering.

### 6. Telegram Bot (`bot/`)
Professional, saytning umumiy PostgreSQL bazasi bilan **bitta bazada** ishlaydigan bot:
- **Telefon raqami orqali aniqlash** — foydalanuvchi kontaktini ulashganda, tizimdagi
  shu raqamli akkountga (Ota-ona/Tarbiyachi) `telegram_id` avtomatik bog'lanadi
- **"🌐 Saytga kirish"** — saytga kirish havolasini yuboradi
- **Farzandlarim** — bola(lar) haqida qisqacha ma'lumot (yosh, guruh, tarbiyachi)
- **To'lov holati** — har bir bola uchun joriy to'lov holati
- **Bildirishnomalar** va **Yangiliklar** — so'nggi xabarlarni ko'rsatadi
- **Administratorga murojaat** — botda yozilgan xabar to'g'ridan-to'g'ri
  Fikr-mulohaza tizimiga (`Feedback`) saqlanadi, admin panelda ko'rinadi

  > 🔒 **Xavfsizlik bo'yicha muhim qaror**: spetsifikatsiyada "Login ma'lumotlarini
  > xavfsiz tarzda taqdim etish" talab qilingan edi. **Parolni Telegram orqali
  > ochiq matnda yuborish OWASP tavsiyalariga to'g'ridan-to'g'ri zid** (har qanday
  > uchinchi tomon botni o'qishi, xabarlar tarixida saqlanib qolishi mumkin).
  > Shu sababli buning o'rniga **bir martalik, 10 daqiqa amal qiluvchi maxfiy
  > havola (magic link)** tizimi qurildi — `TelegramLoginToken` modeli orqali:
  > foydalanuvchi hech qachon o'z parolini ko'rmaydi/yubormaydi, faqat tugmani
  > bosib avtomatik kiradi. Bu yechim ancha xavfsizroq va zamonaviy standartlarga mos.

## 🚀 O'rnatish

### Django sayt (agar birinchi marta o'rnatayotgan bo'lsangiz)

```bash
python -m venv venv
venv\Scripts\activate          # Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env         # Linux/Mac: cp .env.example .env
```

`.env` faylni to'ldiring, so'ng:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### Agar oldingi bosqichdan yangilanayotgan bo'lsangiz

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### Telegram botni ishga tushirish

1. [@BotFather](https://t.me/BotFather) orqali yangi bot yarating, tokenni oling
2. `.env` faylga qo'shing:
   ```
   TELEGRAM_BOT_TOKEN=sizning-tokeningiz
   SITE_URL=http://127.0.0.1:8000
   ```
3. Alohida terminalda (loyiha papkasi ildizidan, venv faol holatda):
   ```bash
   python bot/main.py
   ```

Bot va sayt **bitta PostgreSQL bazasi** orqali ishlaydi — bot orqali bog'langan
akkount saytda ham, sayt orqali kiritilgan ma'lumot botda ham bir xilda ko'rinadi.

> Botdan foydalanish uchun foydalanuvchining (Ota-ona/Tarbiyachi) profilida
> **telefon raqami** to'g'ri kiritilgan bo'lishi shart — bot shu raqam orqali
> akkountni aniqlaydi.

## 💰 To'lov tizimidan foydalanish

1. **Sozlamalar** (`/payments/admin/settings/`) — standart oylik narxni belgilang
2. **Yangi hisob** (`/payments/admin/create/`) — bola va oy tanlab hisob yarating
3. Hisob sahifasida to'lovlarni **bo'lib-bo'lib** kiritishingiz mumkin — tizim
   avtomatik "To'liq/Qisman to'landi" holatini hisoblaydi

## 🔒 Xavfsizlik

- CSRF, XSS, SQL Injection himoyasi — o'zgarishsiz (Django ORM va shablon tizimi)
- Har bir yangi view'da rol tekshiruvi (`role_required`)
- **Obyekt darajasidagi ruxsat** — barcha yangi view'lar tegishlilik bo'yicha
  filtrlanadi:
  - Tarbiyachi → faqat `teacher=request.user` yoki `group__teacher=request.user`
    bo'lgan bolalar
  - Ota-ona → faqat `parent=request.user` bo'lgan bolalar/to'lovlar
  - Reyting → ota-ona faqat o'z farzandining tarbiyachisiga baho bera oladi
- Telegram bot → parol hech qachon uzatilmaydi, faqat bir martalik xavfsiz havola
- Barcha testlar **URL orqali begona ma'lumotga kirishga urinish 404 bilan
  yakunlanishini** tasdiqladi

## ✅ Ushbu bosqichda nima tayyor (va sinovdan o'tgan)

- [x] Tarbiyachi paneli — guruh, davomat, galereya, izoh, rivojlanish, kunlik mashg'ulotlar
- [x] To'lov tizimi — hisob yaratish, bo'lib-bo'lib to'lash, avtomatik holat hisoblash
- [x] Fikr-mulohaza — yuborish, ro'yxat, filter, admin javobi
- [x] Yangiliklar — CRUD, barcha rollarga ko'rinadi
- [x] Bildirishnoma broadcast — barchaga yoki guruhga
- [x] Reyting — tarbiyachini baholash, TOP 3/TOP 10 dashboard
- [x] Telegram bot — telefon orqali aniqlash, xavfsiz login, to'lov/bildirishnoma/yangilik/murojaat
- [x] Xavfsizlik: barcha rol-asosli va obyekt-asosli tekshiruvlar test qilingan
- [x] Migratsiyalar, `runserver` — xatosiz
- [x] 1, 2, 3-bosqich funksiyalari — buzilmagan, qayta tekshirilgan

## ⏭️ Keyingi bosqich uchun

4-bosqich to'liq va xatosiz tugallangan deb hisoblanadi. Mumkin bo'lgan keyingi
yo'nalishlar: real vaqtli chat, PDF/Excel hisobotlar, avtomatik zaxira (backup),
mobil ilova, to'lov tizimlariga (Payme/Click) integratsiya.
