# PRD — Hack-mas Fly.io 2026

Disusun 26 Des 2026 dari halaman resmi https://fly.io/hackmas/ dan docs Fly.io.
Status: riset + PRD saja. Belum daftar akun, belum deploy, belum pakai kartu.

## 0. Koreksi premis (penting)

1. **Hack-mas Fly.io BUKAN hackathon OpenClaw.** Syarat resminya: agen pribadi
   yang berjalan di **Fly.io Sprite** + memakai **minimal 1 Sprites connector**.
   OpenClaw adalah proyek terpisah (asisten AI pribadi self-hosted, repo
   `openclaw/openclaw`, MIT, gateway Node.js port 18789, channel
   WhatsApp/Telegram/Discord dll). Hackathon OpenClaw sendiri (OpenClaw
   Challenge Round 2) sudah tutup 23 Des 2026. OpenClaw boleh jadi inspirasi
   pola (gateway + memori markdown + skills), tapi memasang OpenClaw penuh di
   Sprite tidak direkomendasikan: berat (Node, build besar), butuh kredensial
   channel + model, permukaan keamanan luas, dan menghabiskan kredit $1.
   Keputusan PRD: bangun agen ramping sendiri di Sprite, pola OpenClaw-lite.
2. **Deadline:** halaman resmi "before midnight PST on Friday, January 1".
   Dibaca sebagai akhir hari 1 Jan 2027 PST = **2 Jan 2027 17.00 JST**
   (00.00 PST 2 Jan). Target internal tetap submit **31 Des 2026** supaya
   aman dari tafsir lain dan dari gangguan hari terakhir.
3. **Hadiah:** Grand Prize $2.500, Second Place $1.500, Ugliest Sweater
   (paling norak: interface/desain/konsep) $1.000. Partner prizes: Box
   $1.500, Pinecone AirPods Pro 3, WorkOS M5Stack StopWatch, Deepgram
   Startup Program. Top 100 dapat stiker limited edition. Pengumuman
   4–7 Jan 2027 via email.
4. **Kelayakan:** developer di mana saja, 1 entri per orang. Daftar negara
   terlarang (sanksi AS) tidak memuat Malaysia/Indonesia. KYC tidak disebut
   di halaman resmi; metode payout/pajak bila menang belum diketahui —
   verifikasi saat menang, jangan asumsikan.
5. **Biaya:** akun baru Free plan: **$1 kredit tanpa kartu, kedaluwarsa
   7 hari** (pas untuk jendela 26 Des–2 Jan), maks 3 Sprites. Tambah kartu
   = $5 usage/bulan. Peserta bawa langganan model AI sendiri; Sprite sudah
   berisi Claude Code, Codex, Gemini CLI, Antigravity, Cursor, Copilot,
   Grok, Muse, Pi terpasang.

## 1. Syarat submit persis (halaman resmi)

1. **Build** selama Hack-mas (26 Des 2026–1 Jan 2027): agen berjalan di
   Sprite + minimal 1 Sprites connector. Proyek harus dibangun selama
   periode ini (commit bertimestamp jadi bukti).
2. **Share:** posting agen di X / Bluesky / LinkedIn / Reddit dengan demo
   singkat, tag **@flydotio**. Video demo "bonus points" tapi dinyatakan
   tidak memengaruhi skor.
3. **Submit** mulai 26 Des, sebelum deadline: **link kode + link demo +
   deskripsi 1–2 kalimat** tentang agennya.
   - Catatan: teks halaman resmi yang terbaca tidak menampilkan URL form
     submit. Tujuan submit persis (form di dashboard/halaman) wajib
     diverifikasi ulang di halaman resmi sebelum submit — jangan menebak.
4. Punya akun Fly.io (boleh dibuat sendiri atau oleh coding agent).
5. Boleh memakai AI tools apa pun untuk membangun.
6. Mengikuti Fly.io Terms of Service. Satu entri saja.

## 2. Konsep entri (satu entri, dua kategori)

**Nama kerja: "Sweater Elf — the ugliest useful agent on a Sprite"**

Agen pribadi untuk indie builder: memantau repo GitHub + peluang
(hackathon/bounty/deadline), lalu memberi briefing harian berisi 3 aksi
berikutnya — dibungkus antarmuka sweater Natal paling norak yang masih
bisa dipakai: lampu kelap-kelip, tinsel, salju jatuh, ornamen = tugas,
error = batu bara, jingle MIDI opsional (default mati), kursor kaki Santa.

Kenapa berpeluang di dua kategori:
- **Grand/Second:** fungsi nyata dan sempit (triage issue + radar peluang
  + memori persisten di disk Sprite), bukti keamanan connector (kunci
  tidak pernah masuk Sprite), demo 60 detik yang jelas, jalan di kredit $1.
- **Ugliest Sweater:** kenorakan disengaja total di interface + konsep
  (elf bersweater yang mengomel soal deadline), bukan sekadar tema tempelan:
  status tugas = ornamen menyala/padam, urgensi = kecepatan kedip lampu.
- **Partner (bonus, bukan target utama):** GitHub connector adalah jalur
  utama; bila Box/Pinecone connector mudah diaktifkan tanpa akun berbayar,
  tambahkan sebagai ekspor briefing (Box) atau memori vektor (Pinecone)
  hanya bila tidak mengganggu jadwal.

Fitur MVP (wajib jadi):
1. Tambah watch: repo GitHub `owner/name` + kata kunci tujuan.
2. Ambil issue/PR terbuka lewat **GitHub connector** (OAuth, scope
   read-only seminimal mungkin), peringkat urgensi deterministik
   (label, umur, jumlah komentar), keluaran: 3 aksi berikutnya + alasan.
3. Radar peluang: pencarian web lewat connector kedua (Tavily) bila
   tersedia gratis; bila tidak, fitur ini dipotong, bukan diganti scraping.
4. Memori persisten SQLite di disk Sprite: watch, briefing, dedupe,
   riwayat — bertahan sesudah Sprite tidur/bangun.
5. Panel bukti connector: status `connected` + gateway teredaksi,
   menunjukkan tidak ada token di Sprite/repo.
6. Mode demo juri: data contoh berlabel jelas bila connector belum
   terhubung, supaya URL publik tetap bisa dinilai; data live ditandai.
7. Sakelar "serious mode": matikan animasi/kedip (aksesibilitas + juri
   Grand Prize), tanpa mengubah fungsi.

Di luar scope: menulis ke GitHub (komentar/PR), channel chat
(WhatsApp/Telegram), eksekusi shell dari teks issue, multi-user, pembayaran.
Teks issue/web diperlakukan tidak tepercaya (anti prompt-injection):
agen hanya membaca dan meringkas, tidak menjalankan perintah dari konten.

Model AI: ringkasan memakai connector model (OpenRouter managed bila
tersedia di org, atau BYOK) dengan cap token keras per briefing.
Fallback deterministik (ekstraktif, tanpa LLM) wajib ada supaya demo
tetap jalan bila kuota model habis. Kunci model tidak pernah masuk
Sprite/repo/chat — Tama menempelnya sendiri di dashboard connector Fly.

## 3. Arsitektur deploy di Fly.io

- **1 Sprite saja** (Free plan maks 3; hemat kredit). Sprite = komputer
  Linux terisolasi hardware, disk persisten, tidur saat idle, bangun saat
  command/HTTP request.
- **Runtime:** Python 3 stdlib + SQLite (tanpa dependensi berat), satu
  HTTP service di port 8080 didaftarkan sebagai service `http` di Sprite
  (`sprite-env services create ... --http-port 8080`), URL publik Sprite
  untuk demo juri. Rate-limit per IP + cap briefing/hari di aplikasi.
- **Connector:** GitHub (OAuth) sebagai connector wajib; Tavily/OpenRouter
  opsional. Di dalam Sprite, temukan connector dengan
  `sprite-env connectors find github --json`, panggil
  `connector.gateway_base_url` tanpa header Authorization — gateway Fly
  yang menyisipkan kredensial. Policy connector dibatasi hanya Sprite ini
  (deny-by-default, prefix nama Sprite), path GitHub dibatasi read-only
  sebisa policy.
- **Kode:** repo GitHub publik baru atas nama tamagoxx (link kode untuk
  submit), README berisi cara jalan, arsitektur, bukti connector, dan
  pernyataan dibangun selama Hack-mas. Nol secret di repo.
- **Deploy:** dari akun Fly Tama; CLI `fly sprites` (flyctl) atau
  dashboard. Checkpoint Sprite sesudah versi demo pertama jalan.
- **Postingan demo:** X @tamag0x78 (bahasa Inggris, Crypto × AI builder,
  tanpa menyebut lini lain), video 60–90 detik, tag @flydotio.

## 4. Rencana build per hari (target submit 31 Des)

- **26 Des (hari ini):** PRD ini. Langkah Tama: daftar akun Fly.io +
  set spend alert $1 (lihat §6). Tim: scaffold repo lokal, UI norak v0,
  skema SQLite, logika ranking + fallback tanpa LLM. Cek partner/challenge
  harian di halaman resmi (partner baru tiap hari; jangan pivot kecuali
  cocok dengan konsep).
- **27 Des:** Sprite pertama dibuat, connector GitHub dihubungkan
  (OAuth oleh Tama di dashboard), bukti gateway jalan dari dalam Sprite.
  Deploy v0, URL publik hidup. Gerbang: bila connector gagal total,
  ganti connector wajib ke Tavily/OpenRouter hari itu juga.
- **28 Des:** fitur watch + briefing end-to-end dengan data live;
  memori persisten teruji sesudah Sprite tidur/bangun. Cek pemakaian
  kredit; keputusan kartu hanya bila perlu (gerbang §6).
- **29 Des:** radar peluang (bila connector kedua gratis) atau poles
  triage; serious mode; rate-limit; uji prompt-injection dari issue
  contoh; checkpoint.
- **30 Des:** bekukan fitur. README final, rekam video demo, draf post X
  + deskripsi submit 1–2 kalimat, verifikasi form submit resmi.
- **31 Des:** submit. Cadangan 1 Jan hanya untuk perbaikan submit,
  bukan fitur baru.

## 5. Batas usaha

- Satu entri, satu Sprite, satu repo. Maks ±4 jam kerja tim per hari;
  fitur yang tidak jalan dalam 2 jam dipotong, bukan dikejar.
- Tidak membeli langganan model baru; pakai yang sudah ada atau fallback
  deterministik. Tidak ada deposit/fee.
- Berhenti dan laporkan ke Tama bila: akun Fly meminta kartu untuk lanjut,
  connector wajib tidak bisa diaktifkan gratis, atau kredit $1 habis
  sebelum 30 Des.
- Pending/hadiah belum tentu menang: ini entri spekulatif berbiaya nol,
  bukan penghasilan.

## 6. Risiko biaya

- Tanpa kartu: risiko uang = $0; kredit $1 kedaluwarsa 7 hari; sesudah
  habis/kedaluwarsa tidak bisa membuat resource baru. Tarif Sprite
  berbasis pemakaian (CPU/RAM/storage saat bangun) — $1 hanya cukup
  belasan jam bangun, jadi: Sprite tidur saat idle, jangan loop polling,
  briefing on-demand, satu Sprite, hapus Sprite percobaan.
- **Spend alert wajib dipasang segera sesudah daftar: $1** (dashboard
  Billing → Spend Alert; email di 90% dan 100% pemakaian sebelum kredit).
  Catatan: spend alert hanya memperingatkan, **tidak menghentikan
  resource dan tidak membatasi tagihan**.
- **Kartu hanya atas keputusan Tama.** Bila kartu ditambah: $5/bulan,
  tapi melewati $5 membuat org pindah otomatis ke Developer dan seluruh
  bulan ditagih tarif standar dari sen pertama — pantau Billing tiap
  hari, dan sesudah submit pertimbangkan hapus kartu/destroy Sprite.
- URL publik bisa disalahgunakan untuk membakar kredit/model: rate-limit,
  cap harian, mode demo tanpa panggilan model untuk pengunjung anonim.

## 7. Kriteria submit (semua wajib)

- [ ] Agen terbukti jalan di Sprite (URL publik hidup saat submit).
- [ ] Minimal 1 connector berstatus connected dan benar-benar dipakai
      fitur inti (bukan tempelan), kunci tidak ada di Sprite/repo.
- [ ] Repo kode publik, README lengkap, commit dalam periode Hack-mas.
- [ ] Post demo di X @tamag0x78 + tag @flydotio, video singkat.
- [ ] Submit berisi link kode + link demo + deskripsi 1–2 kalimat,
      lewat kanal resmi yang terverifikasi di halaman Hack-mas.
- [ ] Spend alert $1 terpasang; pemakaian kredit tercatat; tidak ada
      kartu terpasang tanpa keputusan Tama.
- [ ] Submit selesai target 31 Des 2026, jauh sebelum deadline
      2 Jan 2027 17.00 JST.

## 8. Langkah pertama yang butuh Tama

1. **Daftar akun Fly.io** (email yang Tama pilih) — atau perintahkan Tin
   mendaftarkan dengan email Tin; halaman resmi mengizinkan coding agent
   membuatkan akun, tapi pilihan email/akun adalah keputusan Tama.
2. **Set spend alert $1** di dashboard Billing sesudah akun jadi
   (atau izinkan Tin melakukannya sesudah login tersedia).
3. **Hubungkan GitHub connector** lewat OAuth di dashboard Fly
   (satu-satunya langkah yang menyentuh akun GitHub Tama; scope
   read-only seminimal mungkin).
4. Keputusan kartu **tidak dibutuhkan sekarang**; hanya bila kredit $1
   tidak cukup, dan itu keputusan Tama saat itu.

Sumber: https://fly.io/hackmas/ · https://docs.fly.io/about/free-plan ·
https://docs.fly.io/about/billing · https://docs.fly.io/sprites/concepts/connectors ·
https://github.com/openclaw/openclaw/blob/HEAD/README.md
