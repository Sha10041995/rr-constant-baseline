# Scopus-2: oddiy taxmin radio usuldan yaxshiroqmi?

Yozilgan sana: 2026-12-10. Ma'lumot hali yuklanmagan va ko'rilmagan.

**Ishchi nom (EN):** Do radio-based respiratory rate estimators beat a constant guess? A re-evaluation of Wi-Fi and UWB sensing on 20 overnight polysomnographies

## Savol

Uxlayotgan odamning nafasi tor oraliqda o'zgaradi. Shuning uchun "har doim bir xil son" deb javob beradigan taxmin ham kichik xato berishi mumkin. Wi-Fi va radar usullari shu taxmindan qancha yaxshi ishlaydi?

## Nega yangi bo'lishi mumkin

- Hillyard va boshq. (arXiv 1807.06767; MobiCom 2018): 20 bemor, 160 soat. Eng yaxshi Wi-Fi CSI natijasi: mediana xato 0,60/daq, 95-persentil 11,88/daq. Oddiy taxmin bilan solishtirish va bo'sh yotoq sinovi yo'q (to'liq matn tekshirildi).
- Ali va boshq. (arXiv 2003.09386): 80 dan ortiq tun. Oddiy taxmin bilan solishtirish yo'q (to'liq matn tekshirildi).
- WiRM (arXiv 2507.23419): shu ma'lumotning 10 tuni ishlatilgan. Oddiy taxmin va bo'sh xona sinovi topilmadi (matnning bir qismi faqat qisqacha ko'rildi).
- 2026-12-10 dagi qidiruvda aynan shu savolga bag'ishlangan maqola topilmadi. Bu yo'qligini isbotlamaydi: yuborishdan oldin Scopus va Google Scholar'da qayta qidiriladi.

## Ma'lumot

RF Respiration Monitoring Dataverse, https://dataverse.harvard.edu/dataverse/rf_respiration_monitoring

- Har tun alohida to'plam. Birinchisi: https://doi.org/10.7910/DVN/X7AYXQ
- Wi-Fi CSI (9,9 Hz, 114 subcarrier, 2x2), UWB CIR (18,9 Hz), ikki xil RSS; etalon 25 Hz polisomnografiya.
- Bitta tunning CSI fayli taxminan 1,4 GB (qidiruv natijasidan, tekshirilmagan).

Sahifadan tekshirildi (2026-12-10, signal fayllari hali yuklanmagan):

- Litsenziya: CC0, qo'shimcha so'rov sifatida MobiCom 2018 maqolasini keltirish. Etik ruxsat: University of Utah, IRB_00084836. Ma'lumot anonimlashtirilgan.
- 20 kunning hammasi ochiq, jami 65,7 GB. Sub-dB RSS fayllarisiz taxminan 42 GB.
- **13-kunda polisomnografiya fayli yo'q**, demak etalon bilan solishtirish 19 bemorda. **10-kunda CIR yo'q**, demak UWB uchun 18 bemor.
- Vaqt belgilari moslanmagan: har faylga `ts_offsets.ini` dagi `add_sec` qo'shilishi shart.
- CSI faylida `transmission_rate` bor, shuning uchun MCS ta'sirini ham tekshirish mumkin.
- README: radio yozuv polisomnografiyadan oldin boshlanib, keyin tugagan. 00-kunda radio 19:50 da, polisomnografiya 21:27 da boshlangan. Bu vaqtda yotoq bo'sh bo'lgan bo'lishi mumkin, lekin buni tasdiqlovchi belgi yo'q.

## Oldindan belgilangan qoidalar

**Usullar:**
1. Asl maqoladagi PSD cho'qqisi: 30 s oyna, 0,1-0,4 Hz, har 5 s da baho.
2. Asl maqoladagi oqim tanlash bilan va usiz.
3. Bizning v2 usulning MCS'ga bog'liq bo'lmagan qismi: 60 s oyna, eng yuqori cho'qqi nisbatli subcarrier.

**Oddiy taxminlar:**
- B1: 15/daq (0,1-0,4 Hz bandning o'rtasi, hech qanday ma'lumot kerak emas).
- B2: qolgan bemorlarning mediana tezligi (leave-one-patient-out).
- B3: shu bemorning o'z medianasi. Etalonni biladi, shuning uchun faqat yuqori chegara sifatida beriladi, raqib sifatida emas.

**Nazorat sinovlari:**
- Almashtirilgan bemor: A bemorning radiosignali B bemorning etaloni bilan solishtiriladi. Bu signalda foydali ma'lumot bo'lmagandagi xatoni ko'rsatadi.
- Vaqtni surish: signal shu bemorning o'zida 30 daqiqaga suriladi.
- Polisomnografiyadan oldingi va keyingi radio yozuv: usul qancha oynada ishonch bilan "nafas" topadi. Xonada odam bor-yo'qligi belgilanmagan, shuning uchun bu faqat qo'shimcha sinov, "bo'sh yotoq" deb da'vo qilinmaydi. Odamsizligi aniq sinov: o'zimizning ESP32 bo'sh xona yozuvlari.

**Ko'rsatkichlar:**
- Asosiy: ustunlik = 1 - MAE(usul) / MAE(B2). Noldan katta bo'lsa, usul taxmindan yaxshi.
- Qo'shimcha: mediana va 95-persentil xato, 1 va 2/daq ichidagi ulush, bemor ichidagi korrelyatsiya.
- Ishonchsiz oynalarni tashlab yuborganda xato va qamrov egri chizig'i.
- Ishonch oralig'i bemorlar bo'yicha bootstrap bilan (oynalar mustaqil emas).

**Etalon:** RIP kamaridan ikki xil yo'l bilan (PSD va nafas oralig'i) olinadi. Ikkalasi 2/daq dan ko'p farq qilgan oynalar alohida hisobot qilinadi. Asl ishda etalon ham, radio ham bir xil PSD usuli bilan hisoblangan.

**Ajratish:** 00- va 01-kun faqat kodni sozlash uchun. Yakuniy natijada qolgan 17 bemor asosiy (UWB uchun 16), 19 bemor qo'shimcha. B2 taxmini ham shu ro'yxatdan, sinalayotgan bemorsiz hisoblanadi.

## Davom etish yoki to'xtash

2 tunlik sinovdan so'ng:
- Asl maqola natijasi tartibi takrorlanmasa (CSI medianasi 1,5/daq dan katta), avval kod xatosi qidiriladi.
- Usul taxmindan ancha yaxshi chiqsa ham ish davom etadi: "qachon va qancha yaxshi" degan natija ham chop etishga arziydi. Natija qanday chiqsa, shunday yoziladi.

### 2 tunlik sinov natijasi (2026-12-10, faqat kodni sozlash uchun, xulosa emas)

Kod: `nafas.py`, `pilot.py`; to'liq chiqish: `pilot_natija.txt`. Etalon: RIP PSD, chiroq o'chiq davr. MAE, marta/daq:

| Usul | 00-kun | 01-kun |
| --- | --- | --- |
| CSI, oqim tanlash bilan | 1,95 | 2,30 |
| CSI, tanlashsiz | 2,98 | 2,91 |
| RSS, oqim tanlash bilan | 5,23 | 3,72 |
| B1 doimiy 15 | 3,38 | 2,85 |
| B2 boshqa bemor medianasi | 4,06 | 4,75 |
| B3 o'z medianasi (etalonni biladi) | 1,27 | 2,79 |
| Nazorat: CSI 30 daqiqaga surilgan | 3,12 | 3,53 |

- CSI uchun takrorlash sharti bajarildi: ikki tun umumiy medianasi 0,36/daq (asl ishda 20 tun bo'yicha 0,60), 95-persentil 8,76 (asl ishda 11,88).
- RSS avval takrorlanmagan edi (medianasi 3,24). Sababi: fayldagi 127 qiymati yo'qolgan paket belgisi ekan (2 foiz). Tuzatilgach MAE 2,68 va 2,45, umumiy mediana 0,48 (asl ishda 1,56). Yuqoridagi jadvaldagi RSS qatori tuzatishdan oldingi.
- CIR (UWB): MAE 2,05 va 2,48, umumiy mediana 0,60 (asl ishda 1,32).

### Muzlatilgan tahlil (2026-12-10)

Qolgan 17 tun hisoblanishidan oldin qotirildi: yakuniy hisob `asosiy.py` bilan, kunlar 2-12 va 14-19. Asosiy ko'rsatkich: CSI, CIR va RSS (oqim tanlash bilan) uchun 1 - MAE/MAE(B2), bemorlar o'rtachasi bo'yicha, 10 000 bootstrap. Qolgan usullar va jadvallar qo'shimcha.

SHA-256: `nafas.py` 4621A0BFDD1F0D900C142EF2516A1A180DD1848AB91DB59EE71D3FE1D797A3A8, `asosiy.py` 29BB68E4270EE16B61DE157C67CC8132DC163A48499F9636781E8B2A39414117
- CSI ustunligi B1 ga nisbatan 0,42 va 0,19. 00-kunda CSI bemorning o'z medianasidan yomonroq.
- B2 bu yerda faqat bitta boshqa bemordan olingan, shuning uchun yakuniy B2 ni ifodalamaydi.
- 01-kunda ikki etalon oynalarning 86 foizida mos (00-kunda 96 foiz).

### YAKUNIY NATIJA (2026-12-10, muzlatilgan kod, 17 bemor, 99 612 oyna)

Nazorat summalari hisobdan oldin tekshirildi va o'zgarmagan. To'liq chiqish: `natija_17.txt`, `natija_19.txt`.

| Usul | Mediana xato | MAE | B2 ning MAE | Ustunlik B2 ga [95% IO] | B2 dan yaxshi bemorlar |
| --- | --- | --- | --- | --- | --- |
| **CSI** (asosiy) | 0,48 | 2,63 | 3,22 | +0,18 [+0,01; +0,34] | 12/17 |
| **CIR, UWB** (asosiy) | 0,60 | 2,86 | 3,25 | +0,12 [-0,10; +0,33] | 6/16 |
| **RSS** (asosiy) | 0,48 | 2,86 | 3,21 | +0,11 [-0,11; +0,30] | 11/17 |
| CSI v2, 60 s (qo'shimcha) | 0,48 | 2,35 | 3,22 | +0,27 [+0,10; +0,44] | 15/17 |
| Oqim tanlashsiz CSI / CIR / RSS | 2,04 / 2,76 / 1,68 | 3,45 / 3,88 / 3,49 | | manfiy | 7 / 5 / 6 |

- B3 (bemorning o'z medianasi, etalonni biladi): MAE 2,07, ya'ni uchala asosiy usuldan kichik.
- Nazorat: CSI signali 30 daqiqaga surilganda 3,78, boshqa bemor signali bilan 4,62.
- Bemor ichidagi korrelyatsiya medianasi: CSI 0,33, CIR 0,31, RSS 0,31, CSI v2 0,42.
- Eng ishonchli 25 foiz oynada: CSI 1,20, CSI v2 0,79, CIR 1,50, RSS 1,86.
- Sezgirlik: ikki etalon mos oynalarda CSI ustunligi +0,13 [-0,09; +0,33], ya'ni noldan ishonchli farq qilmaydi.
- Cheklovlar: bitta klinika; bir bemorda ikki etalon atigi 39 foiz mos; RSS oynalarining 72 foizi yaroqli; asl kod ochiq emas, usul matndan tiklangan (asl medianalar 0,60 / 1,32 / 1,56, bizda 0,48 / 0,60 / 0,48).

## Qo'shimcha (izlanish) tahlillar, qoidasi hisobdan OLDIN yozilgan (2026-12-10)

Asosiy natija ko'rilgandan keyin o'ylab topilgan, shuning uchun qo'lyozmada "exploratory, not pre-specified" deb yoziladi. Muzlatilgan `nafas.py` va `asosiy.py` o'zgarmaydi; kod: `qoshimcha.py`. Natija qanday chiqsa, shunday yoziladi.

- **E1. Uyqu bosqichi va nafas hodisalari.** Oyna markazidagi bosqich (W, N1, N2, N3, R) va oyna apnoe, gipopnoe yoki RERA bilan kesishadimi. Har guruhda bemor bo'yicha MAE, so'ng o'rtacha. Guruhda 60 tadan kam oynasi bor bemor o'sha guruhga kirmaydi.
  - Aniqlik kiritish (hisobdan oldin): bosqich faqat izohli qatorlarda yozilgan. Oynaga bosqich beriladi, agar markazidan oldingi va keyingi izohlar bosqichi bir xil va orasi 5 daqiqadan oshmasa. Qolgan oynalar "noma'lum"; ulushi hisobot qilinadi. Nafas hodisalari esa to'liq yozilgan.
- **E2. Nima uchun mediana yaxshi, MAE esa yo'q.** Xato = "tutdi" (e_lock) yoki "signaldan mustaqil javob" aralashmasi. Mustaqil javob xatosi boshqa bemor signalidagi MAE dan olinadi. Taxmindan o'tish uchun kerakli tutish ulushi: p* = (E_ind - E_B2) / (E_ind - e_lock). Haqiqiy ulush: p = (E_ind - MAE) / (E_ind - e_lock). e_lock = 2/daq ichidagi xatolarning o'rtachasi.
- **E3. Ishonch bilan almashtirish.** Cho'qqi keskinligi chegaradan past bo'lsa, radio o'rniga taxmin beriladi. Chegara qolgan bemorlarda MAE ni eng kichik qiladigan qilib tanlanadi (leave-one-patient-out; 0 dan 95 gacha persentil, 5 qadam). Ikki variant: (a) taxmin = B2; (b) taxmin = shu bemorning shu vaqtgacha ishonchli radio baholarining medianasi (etalonsiz, faqat o'tmish), 60 ta ishonchli oyna yig'ilguncha B2. CSI, CSI v2, CIR, RSS uchun ikkalasi ham hisobot qilinadi.

### Natija (to'liq: `natija_qoshimcha.txt`)

- E1: bedorlik va N1 da ustunlik eng katta, REM da nolga yaqin yoki manfiy. CSI v2 nafas hodisalarida 0,29 dan 0,11 ga tushadi.
- E2: tutish ulushi CSI 46, CSI v2 53, CIR 41, RSS 44 foiz; taxminga tenglashish uchun 31-37 foiz kerak. Model 2/daq ichidagi ulushni 2-4 foiz aniqlikda bashorat qildi.
- E3: B2 ga almashtirish bilan ustunlik CSI 0,20 [0,09; 0,32], CIR 0,20 [0,08; 0,33], RSS 0,22 [0,09; 0,34], CSI v2 0,31 [0,21; 0,42]. O'zining oldingi holatiga nisbatan ishonchli yaxshilanish faqat RSS da (va CIR ning shaxsiy variantida).
- 17 bemordan 7 tasi to'liq tun CPAP, 5 tasi split-night, 5 tasi diagnostika. Skript: `qoshimcha.py`; hisob tezligi uchun mediana hisoblash usuli o'zgartirildi, qoida o'zgarmadi.

### Qo'lyozma (2026-12-10)

`qolyozma\Manuscript.docx` (18 bet), `Highlights.docx`, `Cover_letter.docx`, `Figure_1..6` (PDF va PNG). Yig'uvchi: `rasmlar.py`, `qolyozma_build.py`. Yuborilmagan. Qoldi: muallif o'qib chiqishi, universitet manzilini tasdiqlash, kod uchun ochiq repozitoriy havolasi.

## Jurnal tanlovi (2026-12-10, rasmiy sahifalardan)

1. **Biomedical Signal Processing and Control** (Elsevier): obuna yo'lida bepul; "benchmark or dataset papers" doirasida; CiteScore 13,0; IF 5,7; birinchi qaror 10 kun, taqrizdan keyin 66 kun, qabulgacha 203 kun; to'liq maqola 5 000 so'z; annotatsiya 250 so'zgacha. SCImago 2025: Q1 (qidiruv natijasidan).
2. Zaxira: Smart Health (Elsevier; SCImago 2025 eng yaxshisi Q2; bepulligi tasdiqlanmagan), Computer Methods and Programs in Biomedicine (obuna yo'lida bepul).
3. Physiological Measurement: bepul, Q2, mavzu mos, lekin **har guruhda 30+ odam** talab qiladi. Faqat tahririyatdan oldindan so'rab.
4. Rad etildi: Medical & Biological Engineering & Computing (ochiq ma'lumotga mavjud usulni qo'llagan ishlarni taqrizga yubormaydi), J Clin Monit Comput (to'liq pullik ochiq nashr), Computers in Biology and Medicine (sahifada impakt-faktor va SCIE ko'rsatilmagan, qabul 12 foiz), IEEE Sensors Journal (8 betdan ortig'i har bet 175 dollar).

## Muddat

| Bosqich | Muddat |
| --- | --- |
| Litsenziya, 2 ta tunni yuklash | 2026-12-17 |
| Asl natijani takrorlash | 2026-12-31 |
| 20 tun to'liq hisob | 2027-01-25 |
| Qo'lyozma | 2027-02-20 |
| Yuborish | 2027-02-28 |

## Jurnal nomzodlari (kvartili va to'lovi hali tekshirilmagan)

Physiological Measurement; Biomedical Signal Processing and Control; IEEE Journal of Biomedical and Health Informatics; IEEE Sensors Journal.

## Zaxira g'oya

CSI-Bench (Kaggle, 81,5 GB, CC BY-NC-ND 4.0): nafas bor/yo'qligini aniqlash bo'yicha 97,6% aniqlik faqat 3 foydalanuvchida olingan va bir tunning qo'shni 10 soniyalik bo'laklari o'qitish va sinovga birga tushgan-tushmagani maqolada aytilmagan. Yozuv bo'yicha ajratib qayta tekshirish mumkin.
