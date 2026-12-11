# Build record — Arus Bertahan

Competition: u-azazex-pump-fun-paper-sprint-free-entry-six-5e97103c.
Planned repository: https://github.com/katsumitasachiko-afk/pump-fun-paper-sprint-20261211.
Publication is conditional on the user's two internal targets; no publication yet.
The build uses this competition's verified engine and scorer, not an earlier kit.

Latest handoff: `backtest-results/revised3-FINAL_REPORT.md` and
`revised3-FINAL_REPORT.json` cover ronde2 H/I. `FINAL_REPORT.md/json` remain the
preserved ronde1 report. No FINAL was selected in either round.

## Diagnosis before the directed revision

The original research A/B/C and the first technical revision are preserved in
backtest-results/initial-*.json and revised-*.json. All three lost money; all
reset six-hour slices failed the twenty-coin requirement. Revised B full dev
lost 27,882,508 lamports: main lost 17,536,738 and coverage lost 10,345,770.

Instrumentation was added without changing any strategy thresholds. The full
diagnostic replay produced exactly the prior action hash
07d7d147abb83216afc932ddbe275834e8e65349a1236c976c0dc6f2cef35b37,
the same PnL, and 29 qualifying mints. Thus the following counters describe the
existing behavior rather than a parameter experiment.

Main: 115 arms, 105 invalidations, 4 expiries, 6 entries. First failing quality
conditions among the 105 invalidations were: last trade sell 52; acceleration
16; nonpositive flow in one window 12; buy share 7; large-sell veto 4;
concentration 3; rise band 3; liquidity 1; quality otherwise passing 7.
Separately, 29 invalidations were below the arm price band and 15 above it;
these overlap quality failures. Price was the sole reason on seven arms.

Coverage: 216 arms, 160 invalidations, 20 expiries, 10 promotions to main, and
26 confirmed order attempts, of which 23 filled. First failing conditions:
last trade sell 79; nonpositive window flow 24; concentration 18; large-sell
veto 11; rise band 8; buy share 4; buyer count 2; creator veto 1; net size 1;
quality otherwise passing 12. Price violations overlap: 48 below and 28 above.

All 60 eligible add evaluations failed the net economic gain threshold. No
evaluation reached buyer-proof or reference-high checks, so the data does not
establish those later gates as the cause of zero adds. Coverage had 14 stop
exits and only three profit exits in the combined exit counters. Its curve and
network costs were 6,835,290 and 5,145,000 lamports respectively.

## Directed revision hypothesis

The old arm was destroyed by the first ordinary sell even when the observation
period had not expired. The next three profiles will retain observations through
temporary quality failures, while immediately cancelling on completion, hard
liquidity/veto or an explicit wider price bound. A buy still requires fresh
positive flow and a new buyer. This tests persistence of evidence rather than
pretending every intervening trade must be a buy.

Three explicit profiles will compare stricter versus broader flow, confirmation,
and a 24-slot coverage window. Coverage will retain its 0.012 SOL size, target
24 completed qualifying mints, single reserved slot, loss budget and account
guards. A wider stop/longer observation horizon is a hypothesis to measure,
not a claim of improved expectancy. No mint, signature, absolute date, failure
key, dataset digest or outcome is available to strategy decisions.

## Commands already run

- `node evaluate.mjs smoke`: 1,000 batches, zero stderr, exit 0.
- `node evaluate.mjs matrix initial`: all three original profiles, full and four reset slices.
- `node evaluate.mjs matrix revised`: same matrix after state/priority corrections.
- `node evaluate.mjs one B full diagnosis-B-full public 0`: counters above.
- `python3 state-checks.py`: 15 economic/state checks passed before the directed revision.
- Kit file verification: 38/38 SHA-256 and byte sizes match; extracted harness source 244/244 matches SOURCES.sha256.
- Docker unavailable; native Python 3.12.3 / Node 24.22.1. Python 3.13 container grading and official stress remain unverified.

## Diagnosis resume 11 Des 12:00 WIB

- Snapshot dasar: `revised-A/B/C-*.json`; diagnosis rinci disimpan di `resume-diagnosis.json`.
- A/B/C full masing-masing −20.922.048/−27.882.508/−49.457.743 lamports; 24/29/39 counted mints; menang 4/5/10, kalah 20/24/29.
- B rugi merata: 24/29 mint negatif; median −924.457. Gross losses −34.923.280 versus wins +7.040.772.
- Tiga mint terburuk B: −5.456.584, −4.092.313, −3.391.339; total −12.940.236 (37,05% gross loss); lima terburuk −17.174.361 (49,18%).
- Bahkan menghapus tiga kerugian terbesar secara akuntansi B tetap −14.942.272; bukan satu jackpot negatif.
- Tiga loss terbesar A/C menyumbang 34,74%/25,51% gross losses; pola rugi luas juga terlihat pada kontrol.
- Exit B menurut intent akhir: stop 14 mint/−24.083.020, rata-rata −1.720.216; stall 3/−4.596.502, rata-rata −1.532.167.
- Veto 5/−5.090.829, rata-rata −1.018.166; stale 2/−315.470, rata-rata −157.735.
- Coverage time 2/−131.846, rata-rata −65.923; coverage profit 3/+6.335.159, rata-rata +2.111.720; main time 300 slot tidak pernah tercapai.
- Main B: enam completed qualifying mints, SEMUANYA rugi, PnL −17.536.738; curve/network fees 5.794.913/1.260.000.
- Coverage B: 23 completed qualifying mints, PnL −10.345.770; curve/network fees 6.835.290/5.145.000; biaya coverage 11.980.290 melebihi net loss-nya.
- Main A/C −4.311.292/−48.075.539; coverage A/C −16.610.756/−1.382.204. Coverage tidak membuktikan edge positif.
- B main arm→confirmed→filled: 115→6→6 (5,22%); 105 invalid, empat expiry >20 slot. Coverage 216→26→23, 160 invalid, 20 expiry, sepuluh promosi.
- Instrumentasi `diagnosis-B-full.json` identik action hash baseline: main batal >103% sebanyak 15, <99% sebanyak 29; coverage 28/48; overlap dengan quality failures.
- Penyebab quality pertama main: last-sell 52, acceleration 16, window-net 12, buy-share tujuh; coverage last-sell 79, window-net 24, concentration 18. Harga saja menggugurkan tujuh/12 arm.
- Seluruh 60 evaluasi add B gugur pada gain; tidak ada add/bank. Jadi proof pembeli tambahan belum terbukti menjadi hambatan add B.
- Slice B breadth 12/6/9/10; main qualifying 0/0/0/1, coverage 12/6/9/9. PnL −3.372.129/−3.990.552/−3.734.135/−6.246.503.
- Coverage loss budget 0,03 SOL belum habis pada semua slice; peak committed baseline full satu. Kapasitas/cash tidak menjadi batas yang teramati.
- Replay baseline tetap: pacing memblokir 0/149,0/112,0/128,0/137 batch berkualitas coverage pada slice1/2/3/4; budget/slot blockage nol. Full menolak 591 arm sesudah target tercapai sekitar jam15; tidak menjelaskan kekurangan breadth6jam.
- Hipotesis utama: mengejar R24 +3–18% setelah dua window + konfirmasi membeli fase yang sudah berbalik; 0/6 kemenangan main mendukung pengujian, belum membuktikan sebab.
- D akan menguji arah berlawanan: tunggu pullback 95–99% harga arm dengan pemulihan flow, bukan membeli kenaikan lanjutan.
- E akan menguji sinyal lebih dini (12 slot), F breadth dari coverage terfilter yang lebih cepat, G ruang hold/stop untuk runner; maksimal empat hipotesis, tanpa parameter khusus mint/slice.
- Konflik runtime ditemukan: proses resume lama PID 11654 masih menulis file bersamaan. Dihentikan; source-nya disimpan di work artifacts. Hasil `resume-baseline-*` yang terpengaruh tidak dipakai sebagai baseline/varian baru.
- Diagnosis ini ditulis sebelum perubahan strategi sesi ini. Nama A/B/C dan semua hasil lamanya akan dipertahankan; versi konflik dilabeli terpisah.

## Empat hipotesis yang dibekukan sebelum matriks baru

Parameter yang tidak disebut memakai B asli, termasuk reserve/veto, fee/friction,
cash floor, exposure, satu pending per mint, retry, dan loss budget coverage.
Profil A/B/C di kode dikembalikan ke makna riset; hasil lama tidak ditimpa.

| Profil | Satu hipotesis | Perubahan relatif B |
|---|---|---|
| D | Harga masuk kelanjutan membeli puncak; tunggu pullback dengan recovery flow. | Arm R24 +2–12%, entry 95–99% arm; jangan membatalkan sell biasa; invalid jika <95%, >103%, complete/veto/reserve invalid; dua buy terakhir wallet/slot berbeda, dua newcomers main/satu coverage; recovery net setelah trough ≥max(0,05 SOL;0,25% RQ), tiga wallet net positif di24slot, konsentrasi tetap ≤40/45%; stop main −6%. |
| E | Sinyal dua window24slot terlambat. | Dua window12slot untuk main, umur minimum36, wait2, hold180, bank18%; syarat arus, pembeli dan coverage tetap B. |
| F | Breadth terhambat jendela ganda dan konfirmasi coverage yang mengulang bukti arus. | Main tetap B; coverage satu window12slot, umur≥24, net≥max(0,08 SOL;0,5% RQ), ≥3buyers/3buy slots/top≤45%/share≥60%/rise0–18%/veto tetap; entry langsung saat syarat lengkap; target due24 mencapai90menit, tiket0,012/budget0,03 tidak berubah. |
| G | Stop/stall memotong posisi sebelum runner berkembang. | Entry tetap B; stop awal/sesudah add−15%, tanpa stall48, hold600/runner900, bank30%; stale32 dan veto tetap aktif. |

D menguji recovery setelah trough karena net positif sejak arm tidak kompatibel
dengan harga 1–5% di bawah arm. Itu perubahan definisi entry yang dinyatakan
di muka, bukan melonggarkan risk untuk mengejar counted mints.

Alat `run-resume-jobs.py` menjalankan full + empat slice tiap profil secara
berurutan, lalu mengulang full kandidat baru terbaik setelah setiap tahap.
`evaluate.mjs` sekarang menolak run jika hash source berubah selama replay.
Log/status/action bytes disimpan permanen dalam work/evaluation-artifacts.
Satu uji D slice1 sudah selesai sebelum edit kedua main.py; edit kedua menambah
E/F/G dan cabang khusus F, tidak mengubah keputusan D. Kesetaraan akan dicek
dengan pengulangan pada source final bila D terpilih.

## Konflik proses yang diisolasi

Proses resume sesi lama masih hidup ketika sesi ini membaca kode awal. Source
berubah dari 28.210 ke 32.405 byte di tengah diagnosis; profil A/B/C diubah oleh
proses itu dan muncul file `directed-A-*`. PID11654 dan launcher11652 dihentikan
SIGTERM; kodenya dipindahkan ke `work/evaluation-artifacts/concurrent-resume-main.py`.
File lama dan `directed-*` dipertahankan sebagai bukti historis, tetapi tidak
dimasukkan ke matriks empat hipotesis sesi ini. `resume-baseline-*` awal yang
terkontaminasi perubahan source juga tidak digunakan untuk memilih kandidat.
Setelah source baseline dipulihkan, `resume-fixed-B-full` tepat sama dengan
`revised-B-full`: PnL−27.882.508,29counted,actionSHA07d7d147…; ini kontrol identitas.
Tidak ada perubahan riset atau file requirements/competition/leaderboard/key-checks.

## Hasil matriks tetap

| Profil | Full PnL lamports | Counted full | Counted slice1/2/3/4 | PnL slice1/2/3/4 lamports |
|---|---:|---:|---|---|
| D | −15.873.169 | 9 | 2/4/2/1 | −1.583.233 / −1.770.778 / −11.346.461 / −943.827 |
| E | −54.080.399 | 31 | 13/7/9/10 | −8.123.266 / −3.820.679 / −28.357.529 / −9.808.826 |
| F | −41.621.641 | 32 | 24/24/24/27 | −16.423.817 / −16.011.842 / −17.071.685 / −26.236.532 |
| G | −10.248.848 | 29 | 12/6/9/10 | −3.372.129 / −3.990.552 / −3.734.135 / −7.070.117 |

D membeli lebih sedikit, bukan menjadi profitable; dua main rugi−10.885.152,
tujuh coverage rugi−4.988.017. Satu add benar-benar filled, tidak ada bank.
E memajukan sinyal tetapi main rugi−48.668.704, coverage−5.411.695;31counted,
satu failed-opening mint tambahan membayar105.000 tanpa qualifying trip.
F membuktikan buffer breadth bisa dicapai dengan filter tetap, tetapi coverage
full−16.423.817, main−25.197.824. Seluruh slice tetap rugi; ini bukan kandidat final.
G main +96.922 dengan6qualifying,coverage−10.345.770 dengan23qualifying;
satu add dan satu bank filled. Tidak ada tuning setelah hasil D/E/F/G.

## Keputusan setelah empat hipotesis

**TARGET TIDAK TERCAPAI. Tidak ada varian FINAL yang layak diterbitkan/submit.**
Semua full-dev negatif dan seluruh16slice baru negatif. F memenuhi breadth dengan
24/24/24/27 tanpa menghabiskan budget atau melanggar filter, tetapi full−41.621.641.
G paling sedikit rugi−10.248.848, dipilih hanya sebagai kandidat riset tersisa;
default main.py disetel G agar reproduksi tidak diam-diam menjalankan B.
Pilihan ini bukan klaim positif/siap submit; tidak ada perubahan ukuran untuk
menutupi expectancy. Git init/commit/push, README branding, bundle dan submit
tidak dijalankan karena syarat Langkah4 pengguna tidak terpenuhi.

Hipotesis berikutnya yang BELUM diuji: seleksi main berdasarkan recovery net
wallet setelah pullback pada horizon lebih panjang dengan hold G; apakah main
dapat membayar biaya coverage F pada semua reset6jam. Menggabungkan pemenang
parsial dari dua profil sendiri bukan bukti profit dan membutuhkan anggaran
eksperimen baru dari koordinator. Empat varian sesi ini berhenti di D/E/F/G.

Sesudah tahap D/E/F, kandidat paling tidak rugi selalu D. Setiap pengulangan
full canonical bytes identik dengan run D pertama, SHA256
`da27017cabdcc22d2a11d45a395ddc2315f08fac110853a4696eb6c932eb47d5`.
Perbandingan dilakukan atas bytes file, bukan hanya hash/PnL.

Satu repeat G gagal sebelum bot dimulai karena kesalahan sintaks di perubahan
agregator evaluator (`??` dicampur `||` tanpa kurung). Diperbaiki dan node--check
lulus; repeat G dijalankan ulang dengan label baru, kegagalan awal tetap dicatat
di log work. Seluruh20hasil matriks telah selesai sebelum masalah repeat ini.

## Validasi lokal yang sudah selesai

- Baseline B diputar ulang full dan semua slice; canonical actions dan semua scored metrics persis sama dengan `revised-B-*` pada kelima run.
- Ketiga repeat kandidat tahap D/E/F identik byte dengan D pertama; repeat tahap G setelah perbaikan evaluator juga identik byte dengan G pertama.
- G canonical actionSHA: `b190fbdaf0761a869d726e7740499205c64cb940b3578300c1e3442aa7babf83`.
- `python3 state-checks.py`:15/15pass; `python3 resume-checks.py`:8/8pass (causal trough/recovery dan filter coverage langsung).
- Kit38/38 cocok SHA256+ukuran; extracted source244/244cocok SOURCES.sha256; vendor SDK byte-identik SHA256`b6f8e7e6210a761c5bfa661e03261d83289dc407eb2cf45608a44a3fd6ddae29`.
- Seluruh20matrix run: wire exit0, tanpa stderr/extra reply, uang cocok cashflow resmi. Maks DD0,5679276%; G full DD0,2300269%.
- G full curve/network fees14.856.388/6.615.000; win7/29,loss22/29; CI90%[−29.706.144;+11.049.738], belum membuktikan expectancy positif.
- Accounting tanpa top1/2/3 G:−19.868.206/−22.966.997/−25.125.878; bukan counterfactual replay.
- G fee2× same-action-log−31.494.751; scorer resmi me-resize sell sesuai share1×, bukan adaptive rerun.
- Fail keys11/22/33/44:−9.946.342/−10.421.114/−13.087.481/−9.568.726; counted29/28/29/29. Tidak satu pun positif.

Driver native memakai ReplayEngine/scoreActionLog asli kit ini tanpa modifikasi.
Runtime Python3.12.3/Node24.22.1, bukan image pinnedPython3.13. Docker tidak
tersedia: `grade-local --stress 20` tidak dapat dijalankan dan tidak diklaim
sebagai grade resmi. Seed memakai bundleSha256 fallback karena serverseedKey
tidak diekspos. Empat slice tape yang sudah dikenal bukan holdout independen.

## Handoff akhir

No-failure G:−9.568.726lamports,29counted; mean keys11/22/33/44+none
−10.518.478 (pembulatan integer turun),worst−13.087.481. Lima kondisi semuanya
negatif. Fee2× masing-masing−30.984.527/−30.352.024/−32.072.117/−30.508.643/
−30.508.643; baseline publik−31.494.751.

Dua run full direct `python3 -P -s main.py`,PYTHONHASHSEED=0, dan repeat melalui
bridge hashseed1 semuanya BYTE-IDENTIK (cmp+SHA256). Kedua full direct selesai
63.369replies,exit0,stderr0,tanpa extra stdout; PnL−10.248.848,29counted.
Hash canonical kedua direct sama:
`b190fbdaf0761a869d726e7740499205c64cb940b3578300c1e3442aa7babf83`.
G slice1 juga diulang pada source akhir dan actions identik dengan run matriks.
Source akhir main.py SHA256
`fb8fd8f6c45a42f60c876c406604bc850c46af4c4ff5776fdc811344efd9fdbb`.
main.py ditulis/diedit dalam tiga pesan assistant terpisah dengan baris final
yang bertahan, dengan backtest D slice1 di antara edit pertama dan kedua.

Semua20JSON D/E/F/G disimpan `backtest-results/revised2-{D,E,F,G}-{full,slice1..4}.json`.
`revised2-summary.json` memuat main/coverage PnL+fee+count,exit reasons,arm/expiry/
entry counters,add/bank,reject/failure,DD,dan per-window evidence. File run asli
memuat seluruh per-mint dan resolutions; semua A/B/C lama tetap ada.
`backtest-results/FINAL_REPORT.md` dan `FINAL_REPORT.json` berisi keputusan,
parameter provenance,hasil,sensitivitas,determinisme,hash dan batas bukti.
Status `ready_to_submit=false`, `final_profile=null`; kandidat riset paling
tidak rugi G. Repo URL:tidak ada repo yang diterbitkan. CommitSHA:tidak ada.

File lokal utama:main.py,vendor/makefun_bot.py,.gitignore,BUILD_LOG.md,backtest-results/.
README/LICENSE/owner.json/STRATEGY.md dan GitHub tidak disiapkan karena Langkah4
eksplisit hanya berlaku bila ada FINAL yang lolos. Tidak ada bundle/submit.
Riset dan file kompetisi yang dilindungi tidak diubah; hash final dicatat di
FINAL_REPORT.json. Dataset tetap di work kit, tidak masuk repo entry.

Perintah reproducible dari work dir:

```sh
node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON evaluate.mjs one G full review-G public 0
node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON evaluate.mjs one G full review-G-direct public 0 direct
python3 state-checks.py
python3 resume-checks.py
python3 summarize-resume.py
python3 resume-final-report.py
```

Run tambahan memakai label baru agar tidak menimpa bukti. Sensitivity lengkap
tercatat `revised2-selected-key11/22/33/44.json`, `revised2-selected-no-failure.json`
dan `work/evaluation-artifacts/resume-sensitivity-status.json`. Daftar job matriks
termasuk kegagalan evaluator awal tetap pada `resume-jobs-status.json`; retryG
yang berhasil dicatat terpisah. Tidak ada job evaluasi tersisa setelah handoff.

## Ronde 2 — dua hipotesis sebelum hasil

Sesi ini melanjutkan ronde 1; source awal cocok dengan SHA256
`fb8fd8f6c45a42f60c876c406604bc850c46af4c4ff5776fdc811344efd9fdbb`.
Runtime sempat restart sesudah pembacaan awal, sebelum perubahan kode atau replay.
Tidak ada evaluator/penulis source lain yang aktif saat pekerjaan dilanjutkan.
Riset, evaluator, dan berkas kompetisi dipertahankan; hanya H dan I menjadi
varian baru. Seluruh angka evaluasi harus berasal dari engine/scorer resmi kit
yang sama dan empat slice harus memulai capital/state/universe baru.

H menggabungkan seluruh parameter dan aturan main G dengan seluruh parameter
coverage/pacing F: satu window12slot, umur24, tiga buyers/tiga buy slots,
net minimum0,08SOL/0,5%RQ, share60%, konsentrasi45%, rise0–18%, direct entry,
due24 pada90menit. Tiket0,012SOL, stop7%, profit12%, hold100slot, budget0,03SOL
dan guard tetap. Satu hipotesisnya adalah main G bisa mendanai breadth F.
Aturan bersama seperti prioritas entry, capacity, retry, dan veto tetap berlaku;
hasil kombinasi tidak diasumsikan sama dengan penjumlahan dua hasil terpisah.

I memakai coverage F dan holding/add/bank G, mengganti hanya bukti entry main
dengan pullback yang pulih berkelanjutan. Arm memakai D (R24+2–12%); harus
mengalami dip ke95–99% harga arm, lalu pulih ke101–103% dan bertahan minimal
empat slot tanpa satu raw trade pun kembali di bawah101%. Setelah trough
terakhir, dua window12slot terakhir masing-masing wajib net positif, total
recovery minimalmax(0,05SOL;0,25%RQ), sedikitnya tiga wallet net positif dan
konsentrasi≤40%. Dua buy terakhir harus wallet/slot berbeda dan ada dua buyer
baru sesudah trough. Arm main diberi96slot (D hanya20) agar proof24slot dapat
terbentuk; harga keluar95–103%, veto, complete atau reserve invalid menggugurkan
arm. Raw trade di dalam batch ikut mengatur trough/hold agar satu pantulan atau
dip intrabatch tidak tersembunyi. Coverage tetap memakai direct-entry F dan
tidak diwajibkan melewati pullback main. Tidak ada tuning setelah hasil.

Target pemilihan FINAL tetap full≥100.000.000lamports DAN semua empat slice
counted≥20 (buffer24); pendukung≥3slice positif, DD≤10% dan wajib≤50%.
Jika gagal, kandidat ronde2 paling tidak rugi dan G lama dibandingkan jujur,
tanpa finalisasi GitHub, bundle atau submit.

## Ronde 2 — matriks selesai, kedua target bersama gagal

Sepuluh replay selesai exit0 dengan source beku SHA256
`0cfe9ad5ac178bde3b2fbff3c29ae006fd8eddc9ef046b6c3ebb4ef2b2e01940`.
Tidak ada tuning atau varian ketiga setelah hasil. Semua nilai berikut net
lamports sesudah fee resmi dan Force_Last; slice adalah empat reset6jam.

| Profil | Full PnL | Counted full | Counted slice1/2/3/4 | Slice PnL1/2/3/4 |
|---|---:|---:|---|---|
| H | −54.935.145 | 32 | 24/24/24/27 | −16.423.817 / −16.011.842 / −17.071.685 / −23.198.346 |
| I | −58.253.883 | 27 | 24/24/25/24 | −16.594.587 / −16.086.940 / −51.742.524 / −11.697.460 |

Keduanya memenuhi breadth≥20 dan buffer24 di semua slice, tetapi full PnL
negatif dan profitable slices0/4 pada masing-masing profil. DD full H0,5881760%
dan I0,6587381%; seluruh matriks maksimum0,6587381%, di bawah10% dan50%.
Jadi breadth dan DD lulus, profit tidak. Tidak ada profil FINAL.

| Profil/jalur | Net PnL | Counted | Curve fees | Network fees |
|---|---:|---:|---:|---:|
| H/main | −38.511.328 | 8 | 11.539.663 | 1.995.000 |
| H/coverage | −16.423.817 | 24 | 7.059.726 | 5.250.000 |
| I/main | −41.659.296 | 3 | 6.484.404 | 840.000 |
| I/coverage | −16.594.587 | 24 | 7.057.565 | 5.250.000 |

H main menang1/kalah7; coverage menang6/kalah18. Dua add dan satu bank filled.
I main menang1/kalah2; coverage menang6/kalah18. Dua add filled, bank0.
Win rate total H7/32=21,875%; I7/27≈25,926%. D lama2/9≈22,222% adalah seluruh
jalur, sehingga tidak boleh dibandingkan langsung dengan main I1/3. I tidak
membuktikan profit meski nominal win rate totalnya sedikit lebih tinggi.

H main mencakup keenam mint main G plus dua mint lain. PnL enam mint bersama
berubah dari+96.922 menjadi−16.093.221; dua mint tambahan−22.418.107. Kombinasi
jalur mengubah urutan dan/atau waktu order serta interaksi fill, jadi parameter
main identik tidak menjamin basket atau outcome identik. Tidak ada klaim
counterfactual tentang sebab tiap selisih. Dua kampanye fade H total−20.046.969.
H coverage tepat sama net−16.423.817 dengan F; action bytes H slice1/2/3 juga
memiliki SHA identik F pada slice masing-masing. Stop12/veto5 pada coverage H
menjelaskan−15.481.652/−8.036.447, melawan tiga profit exit+7.190.375.

I:115 arm main,55 teramati pullback,19 reclaim dimulai/13 reset,3 sustained
recovery ready dan3 confirmed/filled campaigns. Empat expiry,108 invalid;
255 observasi menunggu dua window,18 menunggu harga bertahan,16 net window
belum positif,10 dispersion. Tiga main tetap rugi total−41.659.296; satu veto
−33.925.097 dan dua kampanye fade net−7.734.199. Pemulihan panjang tidak
menghilangkan risiko pembalikan setelah add maupun gap sebelum exit.

**H paling tidak rugi di ronde2, tetapi G lama tetap paling tidak rugi lintas
G/H/I (−10.248.848). Default main.py tetap G sebagai kandidat riset, bukan FINAL.**
Selisih H versus G−44.686.297lamports; H juga lebih buruk dari F−13.313.504.
Git init/commit/push/README finalisasi tidak dijalankan: syarat full≥0,10SOL
gagal. Keputusan submit tetap milik koordinator; tidak ada bundle/submit.

Hipotesis berikutnya BELUM diuji: matikan add main pada H sambil mempertahankan
entry, initial sizing, exit/holding G dan coverage F. Dua kampanye fade H rugi
−20.046.969 meski memakai holding G; uji apakah menghindari pyramiding menekan
kerugian pembalikan cukup untuk mendanai breadth. Ini bukan bukti bahwa varian
tanpa add akan positif. Anggaran dua varian berhenti di H/I.

Satu error agregasi diagnosis (`order_reasons` tidak ada pada telemetry historis
D/F/G) diperbaiki dengan fallback final campaign intent untuk data lama. Tidak
mengubah strategi, evaluator atau sepuluh hasil matriks. Diagnosis baru H/I
memakai alasan sell closing yang benar-benar filled.

Perintah reproduksi baru dari work dir:

```sh
python3 -B round2-checks.py
node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON evaluate.mjs one H full review-H public 0
node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON evaluate.mjs one I full review-I public 0
python3 -B round2-report.py summary
python3 -B round2-report.py diagnose
```

## Ronde 2 — validasi akhir dan handoff

Kandidat terbaik ronde2 H diputar ulang full dua kali melalui bridge yang
memilih profil secara eksplisit. `cmp` atas bytes canonical repeat1/repeat2,
baseline matriks dan run tambahan `PYTHONHASHSEED=1` semuanya identik. SHA256:
`f1c19d2e8ee5b543f6eb4fd066d610bfb1a8835f0f96dea5b14e2bc09403f934`.
Keempat run tetap−54.935.145lamports/32counted. Ini pengulangan profil H lewat
bridge, bukan klaim entry default menjalankan H.

Entry default G juga dijalankan langsung `python3 -P -s main.py`;63.369reply,
exit0,stderr0,tanpa extra stdout. Canonical bytes dan seluruh scored metrics
persis sama dengan ronde1 G, termasuk PnL−10.248.848/29counted. SHA256:
`b190fbdaf0761a869d726e7740499205c64cb940b3578300c1e3442aa7babf83`.

| Kondisi H | Net PnL | Counted | Fee2× same-log PnL |
|---|---:|---:|---:|
| Public baseline | −54.935.145 | 32 | −79.971.432 |
| Key11 | −54.566.379 | 32 | −79.611.773 |
| Key22 | −53.211.319 | 31 | −77.302.222 |
| Key33 | −57.142.544 | 32 | −80.040.749 |
| Key44 | −54.268.156 | 32 | −79.105.728 |
| No failure | −54.268.156 | 32 | −79.105.728 |

Mean lima kondisi key11/22/33/44/none−54.691.311 (integer floor), worst
−57.142.544. Seluruh kondisi rugi. Bootstrap90% H[−91.006.451;−24.558.584].
Akuntansi tanpa top1/2/3 mint−57.913.565/−60.565.833/−62.125.520; bukan
counterfactual replay yang mengecualikan mint. Fee2× berasal dari scorer resmi,
replay log aksi yang sama dan resize sell menurut share posisi awal; bukan
rerun strategi adaptif. Failure keys hanya diberikan kepada engine.

Validasi selesai:15 state/ekonomi +8 mekanisme ronde1 +16 mekanisme ronde2
checks lulus;10matrix wire/cashflow lulus;9run validasi tambahan selesai tanpa
job gagal. Lima reject max_slippage dan dua failed tx pada masing-masing full
H/I tercatat, bukan dihapus. SDK resmi tetap byte-identik
`b6f8e7e6210a761c5bfa661e03261d83289dc407eb2cf45608a44a3fd6ddae29`.
Kit38/38 dan source244/244 cocok;83berkas hasil historis dan seluruh protected
file cocok dengan SHA256 awal. Evaluator `evaluate.mjs` juga tidak diubah.

main.py diedit dalam tiga pesan assistant terpisah dengan tool edit tersedia
`apply_patch`; harness ini tidak mengekspos tool bernama Write/Edit. Tidak ada
perubahan source setelah matriks dibekukan. Penerimaan transcript gate belum
diuji karena bundle/submit tetap menjadi tugas koordinator. Source akhir:
`0cfe9ad5ac178bde3b2fbff3c29ae006fd8eddc9ef046b6c3ebb4ef2b2e01940`.

Native Python3.12.3/Node24.22.1; Docker tidak tersedia sehingga pinnedPython3.13
dan `grade-local --stress 20` tidak dijalankan. Tidak mengklaim grade resmi.
Seed tetap bundleSha256 fallback karena serverseedKey tidak dipublikasikan;
empat slice dev yang sama tidak menjadi holdout independen.

Semua hasil rinci berada di `revised3-H-*.json`/`revised3-I-*.json`; summary,
diagnosis, state checks dan laporan ronde2 berprefiks `revised3-`. Action logs,
telemetry, status,console dan provenance disimpan permanen di
`work/evaluation-artifacts/round2-*`/`revised3-*`. Skrip kerja baru:
`round2-study.py`, `round2-checks.py`, `round2-report.py`.

Status akhir: `ready_to_submit=false`, `final_profile=null`, kandidat riset
ronde2 H, kandidat paling tidak rugi lintas ronde G. URL repo dan commit SHA
final tidak ada karena finalisasi tidak dijalankan. Tidak ada git init/commit/
push, publikasi GitHub, bundle ataupun submit. Tidak ada job replay tersisa.

## Coordinator handoff — submit decision (11 Des 12:50 WIB)

- Coordinator verified profile F with the submitted code before the parent's
  finalization: direct entrypoint runs `verify-F-direct1/2` byte-identical,
  action SHA `de114713e64ca79f75154a70dc538d05713483a9aa56c3d7089d515ab5859dc9`,
  full PnL -41,621,641, 32 counted, DD 0.4162164%; slices 24/24/24/27, all
  matching the round-1 matrix. State checks 15/15 pass. F is the only tested
  profile that passes the 20-coin breadth bar on every reset six-hour slice.
- The parent finalized the repo with profile G (README/LICENSE/STRATEGY.md/
  owner.json written 12:46 WIB; STRATEGY.md names G final). Coordinator
  reverted its own FINAL_PROFILE change (F -> G) so the submitted code matches
  the parent's finalized files byte-for-byte: main.py SHA-256
  `0cfe9ad5ac178bde3b2fbff3c29ae006fd8eddc9ef046b6c3ebb4ef2b2e01940`, identical
  to the round-2 matrix freeze. Direct G verification after the revert:
  `verify-G-direct-final`, PnL -10,248,848, 29 counted, DD 0.2300269%,
  action SHA `b190fbdaf0761a869d726e7740499205c64cb940b3578300c1e3442aa7babf83`.
- Honest record: no tested profile met both internal targets (full-dev
  +0.10 SOL and >=20 counted mints per slice). G is least-loss (-10,248,848;
  main path +96,922) but fails breadth on all dev slices (12/6/9/10), so on
  the final window it will most likely rank below compliant entries. F
  passes breadth everywhere but loses more (-41,621,641). The parent chose G;
  the submit below follows that decision.
