# 🤖 WhatsApp Auto-Pilot V2.4 (Stable)

WhatsApp Auto-Reply Bot menggunakan **Python**, **Selenium**, dan **Selenium-Stealth**. Bot ini didesain pintar untuk tidak membalas orang yang sama berulang kali dan memiliki persistensi sesi login.

## ✨ Fitur utama
- **Smart Response**: Bot hanya membalas sekali per kontak (disimpan di database lokal).
- **Persistent Session**: Menggunakan profil Chrome lokal agar tidak perlu scan QR Code setiap kali menjalankan bot.
- **Stealth Engine**: Dilindungi dengan `selenium-stealth` agar tidak mudah terdeteksi sebagai bot oleh WhatsApp.
- **Turbo/Balanced Mode**: Kecepatan respon yang optimal dan dapat disesuaikan.
- **Robust Detection**: Mencari nama kontak langsung dari list chat untuk akurasi tinggi.
- **Fallback Logic**: Memiliki cadangan metode deteksi jika WhatsApp mengubah struktur tampilannya.

## 🛠️ Persyaratan
- Python 3.10 atau lebih baru.
- Google Chrome terinstal di komputer.
- Library Python: `selenium`, `selenium-stealth`.

## 🚀 Cara Penggunaan
1. **Clone Repository**:
   ```bash
   git clone https://github.com/username/bot_WA_balas_otomatis.git
   cd bot_WA_balas_otomatis
   ```
2. **Instal Dependensi**:
   ```bash
   pip install selenium selenium-stealth
   ```
3. **Jalankan Bot**:
   ```bash
   python auto_reply_wa.py
   ```
4. **Scan QR Code**:
   Scan QR Code hanya dilakukan **sekali** pada saat pertama kali menjalankan bot. Sesi akan tersimpan otomatis di folder `chrome_profile`.

## 📂 Struktur File
- `auto_reply_wa.py`: Script utama bot.
- `responded_contacts.txt`: Database nama orang yang sudah pernah dibalas (Auto-generated).
- `chrome_profile/`: Folder penyimpanan sesi login WhatsApp (Auto-generated).
- `.gitignore`: Memastikan data pribadi Anda tidak terunggah ke GitHub.

## ⚠️ Peringatan
Bot ini dibuat untuk tujuan pembelajaran dan asisten pribadi. Penggunaan berlebihan untuk spamming dapat menyebabkan nomor WhatsApp Anda diblokir. Gunakan dengan bijak!

## 📄 Lisensi
[MIT License](LICENSE)
