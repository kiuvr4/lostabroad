# Lost Abroad (APK)

Aplikasi belajar bahasa Inggris pribadi kaaiya, dari A2+ sampai C1.

## Cara dapat APK-nya

1. Setiap kali ada perubahan di repo ini, GitHub otomatis membuat APK baru (sekitar 10 menit).
2. Buka tab **Releases** di repo ini, pilih versi paling atas, lalu unduh **LostAbroad.apk**.
3. Buka file itu di HP atau tablet dan pilih **Install**. Kalau diminta, izinkan "instal dari sumber ini".

Versi baru bisa langsung dipasang di atas versi lama tanpa menghapus aplikasinya, jadi progres tetap aman.

## Isi repo

- `www/`: aplikasinya (index.html, materi s1 sampai s5, dan kamus dict.json).
- `assets/`: ikon, layar pembuka, dan ikon kecil notifikasi.
- `www/assets/mascots/`: semua gambar maskot (Mochi, Mia, Dan, Sunny).
- `mascot-sheets/`: lembar karakter asli, sumber gambar maskot.
- `scripts/`: font offline, izin mikrofon dan penyimpanan, ikon notifikasi, dan nomor versi.
- `keystore/`: kunci tanda tangan aplikasi. Jangan dihapus, supaya update bisa dipasang di atas versi lama.
- `.github/workflows/build-apk.yml`: resep pembuat APK.

## Tips

Untuk pengingat harian, buka **Me → Daily reminder**, lalu izinkan notifikasi saat diminta. Pengingat otomatis tidak muncul di hari kamu sudah latihan.


Sebelum ganti HP atau menghapus aplikasi, buka **Me → Back up progress**, lalu simpan kodenya.
