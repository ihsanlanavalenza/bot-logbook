# Bot Logbook Magang Stupor

## Deskripsi
Bot ini digunakan untuk menginput log aktivitas magang ke sistem Stupor IPB secara otomatis menggunakan data dari file Excel. Pastikan log aktivitas pada Stupor masih kosong sebelum menjalankan bot, karena bot hanya bisa dijalankan sekali dan tidak dapat membaca data duplikat dari Stupor.

## Persiapan
1. **Download Bot & Template Excel dari repo github ini**


2. **Struktur Folder**
	- Buat folder di lokal device.
	- Simpan `bot.py` dan file Excel (`logbook-magang-update.xlsx`) dalam satu folder yang sama.

## Cara Penggunaan
1. **Edit File Excel**
	- Pastikan nama kolom dan value cell sesuai dengan contoh format yang diberikan.
	- Ubah nama file Excel pada kode berikut di `bot.py` sesuai dengan nama file kalian:
	  ```python
	  df = pd.read_excel("logbook-magang-update.xlsx")
	  ```

2. **Edit Kredensial Login**
	- Pada bagian berikut di `bot.py`, isi dengan ID dan password akun IPB kalian:
	  ```python
	  username_input.send_keys("ID-AKUN-IPB")
	  password_input.send_keys("PASSWORD-AKUN-IPB")
	  ```

3. **Cari Nama Kegiatan Magang di Stupor**
	- Login ke [Stupor IPB](https://studentportal.ipb.ac.id/Kegiatan/AktivitasKampusMerdeka).
	- Pada tabel halaman tersebut, cari kolom "Nama Kegiatan".
	- Copy nama kegiatan magang yang sesuai.

4. **Edit Target Nama Kegiatan di Bot**
	- Pada bagian berikut di `bot.py`, ganti string dengan nama kegiatan magang yang sudah di-copy:
	  ```python
	  target_tr = wait.until(EC.presence_of_element_located((
			By.XPATH,
			"//tr[td[contains(text(), 'NAMA_KEGIATAN_MAGANG')]]"
	  )))
	  ```

5. **Jalankan Bot**
	- Pastikan jaringan internet stabil.
	- Jalankan bot menggunakan Python di VS Code:
	  ```bash
	  python bot.py
	  ```

## Catatan Penting
- Bot hanya bisa dijalankan sekali, pastikan data di Excel belum pernah diinput ke Stupor.
- Dokumen magang dalam bentuk gambar tetap harus diinput manual.

## Struktur Project
```
Logbook/
	 bot.py
README.md
```

## Kontak
Untuk pertanyaan lebih lanjut, silakan hubungi admin atau pembuat bot.
# bot-logbook