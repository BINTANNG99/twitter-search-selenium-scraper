# Twitter Search Selenium Scraper

Project ini mengumpulkan hasil pencarian live dari Twitter melalui browser Chrome yang sudah dibuka dengan remote debugging. Implementasi menggunakan Selenium untuk terhubung ke sesi browser tersebut, membaca elemen posting yang tampil, menghindari duplikasi berdasarkan kombinasi handle dan timestamp, lalu menulis hasil secara bertahap ke file CSV. Data yang dicatat oleh implementasi saat ini adalah `username`, `handle`, `content`, `likes`, `retweets`, `replies`, dan `timestamp`.

Alur eksekusi dimulai dari sesi Chrome yang dapat diakses pada `127.0.0.1:9222`. Program kemudian meminta search term dan jumlah maksimum posting, membuka halaman pencarian live, melakukan scrolling untuk memuat konten tambahan, menunggu elemen posting tersedia, mengekstrak atribut yang ditentukan, lalu menyimpan baris baru ke direktori `data/`. Selenium memang menyediakan dukungan untuk alamat debugger pada opsi Chromium, sehingga mekanisme koneksi yang dipakai program memiliki dasar pada API Selenium, bukan mekanisme buatan project semata ([Selenium documentation](https://www.selenium.dev/selenium/docs/api/py/selenium_webdriver_chromium/selenium.webdriver.chromium.options.html)).

Output menggunakan modul `csv` dari Python dan file dibuka dengan `newline=''`, sesuai pola penulisan CSV yang didokumentasikan Python ([Python `csv` documentation](https://docs.python.org/3/library/csv.html)). Nama file output memuat timestamp eksekusi dan search term yang sudah dibersihkan, sehingga satu eksekusi tidak secara default menimpa hasil eksekusi lain. File CSV dibuat dengan encoding `utf-8-sig`.

## Requirements

- Python 3
- Google Chrome
- Selenium
- sesi Chrome yang dijalankan dengan remote debugging pada port `9222`

Versi Python, Chrome, ChromeDriver, dan Selenium yang digunakan ketika project ini dibuat tidak tercatat di source yang tersedia. Karena itu, repository ini belum dapat disebut reproducible secara ketat pada level environment. `requirements.txt` hanya mencatat dependency Python yang dapat diverifikasi dari import source dan sengaja tidak mengarang versi yang tidak diketahui.

## Menjalankan project

Jalankan Chrome dengan remote debugging pada port `9222`, buka Twitter pada browser tersebut, dan login jika diperlukan. Setelah itu jalankan `twitter_scraper.py`, masukkan search term, lalu masukkan jumlah maksimum posting yang ingin dikumpulkan. Hasil akan dibuat otomatis di direktori `data/`.

Program mengandalkan sesi browser yang sudah tersedia, bukan proses login yang dikelola oleh script. Konsekuensinya, keberhasilan eksekusi bergantung pada browser, status sesi, halaman yang berhasil dimuat, dan struktur elemen halaman pada saat program dijalankan.

## Data yang dikumpulkan

| Field | Dasar dalam implementasi |
|---|---|
| `username` | teks dari elemen informasi pengguna |
| `handle` | teks handle dari elemen informasi pengguna |
| `content` | teks posting; menjadi string kosong jika elemen tidak ditemukan |
| `likes` | teks metrik yang dicari oleh selector |
| `retweets` | teks metrik yang dicari oleh selector |
| `replies` | teks metrik yang dicari oleh selector |
| `timestamp` | atribut `datetime` pada elemen `time` |

Nilai metrik diinisialisasi sebagai string `"0"` dan tetap bernilai tersebut ketika selector metrik tidak ditemukan. Karena itu, nilai `"0"` pada output tidak selalu dapat dibedakan antara metrik yang benar-benar nol dan metrik yang gagal ditemukan. Ini adalah keterbatasan representasi data pada implementasi saat ini dan dapat memengaruhi interpretasi hasil.

## Batasan implementasi

Selector halaman seperti `data-testid`, elemen `time`, dan struktur elemen pengguna ditulis langsung di source. Ketergantungan ini membuat scraper sensitif terhadap perubahan DOM atau atribut antarmuka. Repository ini tidak memiliki pengujian otomatis yang membuktikan bahwa selector masih cocok dengan antarmuka Twitter pada versi tertentu, sehingga keberhasilan scraping harus diverifikasi melalui eksekusi aktual.

Search term dimasukkan langsung ke parameter `q` pada URL pencarian tanpa tahap URL encoding eksplisit. Query sederhana mungkin tetap dapat diproses browser, tetapi source tidak memberikan bukti bahwa karakter khusus dan seluruh bentuk query akan dipertahankan sesuai maksud pengguna. Karena itu, dukungan terhadap query kompleks tidak boleh dianggap telah teruji.

Mekanisme deduplikasi menggunakan gabungan `handle` dan `timestamp`. Strategi ini mencegah baris dengan pasangan tersebut ditulis kembali selama satu proses, tetapi source tidak membuktikan bahwa pasangan itu merupakan identifier unik universal untuk seluruh kemungkinan posting. Deduplication juga hanya hidup di memori selama satu eksekusi; file hasil eksekusi sebelumnya tidak dibaca kembali untuk mendeteksi duplikasi lintas-run.

Loop berhenti ketika jumlah posting mencapai target atau ketika beberapa percobaan berturut-turut tidak menghasilkan posting baru. Mekanisme tersebut merupakan aturan penghentian implementasi, bukan bukti bahwa seluruh hasil pencarian yang tersedia telah dikumpulkan. Karena urutan dan pemuatan konten dikendalikan halaman, output tidak boleh ditafsirkan sebagai sampel lengkap tanpa pemeriksaan tambahan.

## Struktur repository

```text
twitter-search-selenium-scraper/
├── twitter_scraper.py
├── requirements.txt
├── .gitignore
└── README.md
```

Direktori `data/` tidak disimpan sebagai folder kosong. Program membuatnya sendiri ketika dijalankan, dan CSV hasil scraping dikecualikan dari Git karena merupakan artifact hasil eksekusi yang dapat berbeda antar-run dan dapat memuat konten serta identifier akun dari hasil pencarian.

## Referensi

- Selenium Project. *Chromium Options — Selenium Python API*. https://www.selenium.dev/selenium/docs/api/py/selenium_webdriver_chromium/selenium.webdriver.chromium.options.html
- Python Software Foundation. *csv — CSV File Reading and Writing*. https://docs.python.org/3/library/csv.html

## Merged experiments

Related experiments from earlier repositories were consolidated here. Each is preserved with its full commit history on its own branch:

- [`merged/twitter-search-scraper-selenium`](https://github.com/BINTANNG99/twitter-search-selenium-scraper/tree/merged/twitter-search-scraper-selenium), formerly `BINTANNG99/twitter-search-scraper-selenium`
