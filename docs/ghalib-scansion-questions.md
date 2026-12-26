# Ghalib lines the engine still misses: questions for you

The engine fits 2,882 of Ghalib's 3,174 lines (90.8%). For each of the 292 lines it misses, it tries every word as a wildcard; where a single word fixes the line, that word is listed below with what the engine **scans** and what the bahr **needs**.
Codes run first syllable first: `=` long, `-` short, `x` either. The *needed* span comes from tiling the meter, so it can be off by a neighbouring syllable when the real fault is next door.

Answer the question under each group with the rule, and I will build it into the parser. Links open the ghazal in the studio (`/studio/ghalib/<n>`).

- Lines that one word fixes: **145** (below)
- Lines that need two or more changes: **69** (appendix A)
- Lines with no single-word fix found: **78** (appendix B)

## A. Verb stems like سمجھ، ٹپک، نکل before تا/تی/تے/نا/نے (14 lines)

**Question:** The engine reads سمجھتے as sam-jha-te (=-=). Is it always sa-majh-te (-==) when the stem is three letters with a fatha on the first two (samajh, ṭapak, nikal, guzar, jhagaṛ, chaṭak)? Does the same hold before ی/ے endings (سمجھیے sa-majh-i-ye)?

| Ghazal | Word | Engine scans | Bahr needs | Line |
|---|---|---|---|---|
| [194](http://localhost:5000/studio/ghalib/194) | جھگڑتے | `=-=` | `-==` | جلاّد سے ڈرتے ہیں نہ واعظ سے جھگڑتے |
| [22](http://localhost:5000/studio/ghalib/22) | سمجھتے | `=-= / =-x` | `-==-` | تجھے ہم ولی سمجھتے ، جو نہ بادہ خوار ہوتا |
| [109](http://localhost:5000/studio/ghalib/109) | سمجھتے | `=-=` | `-==` | قرض کی پیتے تھے مے لیکن سمجھتے تھے کہ ہاں |
| [117](http://localhost:5000/studio/ghalib/117) | سمجھتے | `=-= / =-x` | `-==` | ہے غیبِ غیب جس کو سمجھتے ہیں ہم شہود |
| [145](http://localhost:5000/studio/ghalib/145) | سمجھتے | `=-= / =-x` | `-=-` | ہم انجمن سمجھتے ہیں خلوت ہی کیوں نہ ہو |
| [148](http://localhost:5000/studio/ghalib/148) | سمجھتے | `=-= / =-x` | `-==` | ابھی ہم قتل گہ کا دیکھنا آساں سمجھتے ہیں |
| [172](http://localhost:5000/studio/ghalib/172) | سمجھنی | `=-= / =-x` | `-==` | خوش ہوں کہ میری بات سمجھنی محال ہے |
| [205](http://localhost:5000/studio/ghalib/205) | سمجھیے | `=-x` | `-==` | گنجینۂ معنی کا طلسم اس کو سمجھیے |
| [135](http://localhost:5000/studio/ghalib/135) | سےمجھے | `=-= / =-x` | `--=` | بوسے کو پُوچھتا ہوں مَیں، منہ سےمجھے بتا کہ یُوں |
| [258](http://localhost:5000/studio/ghalib/258) | نکلتی | `=-=` | `-=--` | نگاہ دل سے تری سُرمہ سا نکلتی ہے |
| [258](http://localhost:5000/studio/ghalib/258) | نکلتی | `=-=` | `-=--` | کہ زخمِ روزنِ در سے ہوا نکلتی ہے |
| [221](http://localhost:5000/studio/ghalib/221) | ٹپکتی | `=-=` | `-==` | نگہِ گرم سے ایک آگ ٹپکتی ہے ، اسد! |
| [86](http://localhost:5000/studio/ghalib/86) | چٹکنے | `=-= / =-x` | `-==` | گل کھلے غنچے چٹکنے لگے اور صبح ہوئی |
| [182](http://localhost:5000/studio/ghalib/182) | گزرتی | `=-=` | `-=-` | بے صرفہ ہی گزرتی ہے ہو گرچہ عمرِ خضر |

## B. Do-chashmi ھ (کھ، گھ، دکھ …) (8 lines)

**Question:** کھلتا is scanned --= (as if ک، ھ were two letters) but needs == (khul-tā). Should ھ always join the letter before it and never count, including in اُگتی and اتراتا? And رکھیو: rakh-yo (=-) or ra-khi-yo?

| Ghazal | Word | Engine scans | Bahr needs | Line |
|---|---|---|---|---|
| [210](http://localhost:5000/studio/ghalib/210) | اتراتا | `-=-x / ==-` | `=--=` | ہوا ہے شہ کا مصاحب پھرے ہے اتراتا |
| [41](http://localhost:5000/studio/ghalib/41) | اُگتی | `--=` | `==` | مشہدِ عاشق سے کوسوں تک جو اُگتی ہے حنا |
| [238](http://localhost:5000/studio/ghalib/238) | دکھلاوے | `==-` | `===` | منہ نہ دکھلاوے، نہ دکھلا، پر بہ اندازِ عتاب |
| [15](http://localhost:5000/studio/ghalib/15) | رکھیو | `-=-` | `=-` | رکھیو یارب یہ درِ گنجینۂ گوہر کھلا |
| [209](http://localhost:5000/studio/ghalib/209) | رکھیو | `-=-` | `--` | رکھیو غالب مجھے اس تلخ نوائی میں معاف |
| [15](http://localhost:5000/studio/ghalib/15) | کھاؤں | `=-` | `==` | گرچہ ہوں دیوانہ، پر کیوں دوست کا کھاؤں فریب |
| [184](http://localhost:5000/studio/ghalib/184) | کھُلتا | `--=` | `==` | رنگ کھُلتا جائے ہے جتنا کہ اڑتا جائے ہے |
| [239](http://localhost:5000/studio/ghalib/239) | گِھستا | `--=` | `==` | گِھستا ہے جبیں خاک پہ دریا مرے آگے |

## C. Verb endings ـائیں، ـاؤں، ـائے، ـانے (19 lines)

**Question:** How do ئیں / ؤں / ئے / ئی weigh after ا? For فرمائیں: fir-mā-eñ (===), or fir-mā-iñ with the last syllable short or nasal and weightless (==)? Is ئے after ا a long, a short, or either?

| Ghazal | Word | Engine scans | Bahr needs | Line |
|---|---|---|---|---|
| [159](http://localhost:5000/studio/ghalib/159) | آجائے | `=-= / =-x` | `==-` | لبوں پہ جان بھی آجاۓ گی جواب کے ساتھ |
| [238](http://localhost:5000/studio/ghalib/238) | آجائے | `=-= / =-x` | `==-` | کیا تعجب ہے کہ اُس کو دیکھ کر آجائے رحم |
| [130](http://localhost:5000/studio/ghalib/130) | آرائیاں | `===` | `==-=` | یاد تھیں ہم کو بھی رنگارنگ بزم آرائیاں |
| [184](http://localhost:5000/studio/ghalib/184) | آرائیاں | `===` | `==-=` | اس کی بزم آرائیاں سن کر دلِ رنجور، یاں |
| [134](http://localhost:5000/studio/ghalib/134) | آزمائے | `==x` | `=-=-` | اپنے پہ اعتماد ہے غیر کو آزمائے کیوں |
| [28](http://localhost:5000/studio/ghalib/28) | آزمانے | `==x` | `=-=--` | ہم کہاں قسمت آزمانے جائیں |
| [50](http://localhost:5000/studio/ghalib/50) | بتلائیں | `--=-` | `==` | کوئی بتلاؤ کہ ہم بتلائیں کیا |
| [15](http://localhost:5000/studio/ghalib/15) | بلاؤں | `-=-` | `-==` | کیوں اندھیری ہے شبِ غم، ہے بلاؤں کا نزول |
| [190](http://localhost:5000/studio/ghalib/190) | دکھائیں | `-==` | `-=` | تم کو بھی ہم دکھائیں کہ مجنوں نے کیا کِیا |
| [21](http://localhost:5000/studio/ghalib/21) | سمجھائیں | `==-` | `==` | کوئی مجھ کو یہ تو سمجھا دو کہ سمجھائیں گے کیا |
| [106](http://localhost:5000/studio/ghalib/106) | سِلوانے | `==-` | `===` | زخم سِلوانے سے مجھ پر چارہ جوئی کا ہے طعن |
| [233](http://localhost:5000/studio/ghalib/233) | غمخانے | `==-` | `===` | میرے غمخانے کی قسمت جب رقم ہونے لگی |
| [203](http://localhost:5000/studio/ghalib/203) | فرمائی | `==-` | `===` | وہ گل جس گلستاں میں جلوہ فرمائی کرے غالب |
| [21](http://localhost:5000/studio/ghalib/21) | فرمائیں | `==-` | `==` | ہم کہیں گے حالِ دل، اور آپ فرمائیں گے 'کیا'؟ |
| [27](http://localhost:5000/studio/ghalib/27) | فرماتی | `=--x / ==-` | `===` | گر نگاہِ گرم فرماتی رہی تعلیمِ ضبط |
| [16](http://localhost:5000/studio/ghalib/16) | ٹپکانے | `==-` | `===` | ناگہاں اس رنگ سے خوں نابہ ٹپکانے لگا |
| [50](http://localhost:5000/studio/ghalib/50) | پہنچائیں | `=-=` | `==` | یا رب اپنے خط کو ہم پہنچائیں کیا |
| [21](http://localhost:5000/studio/ghalib/21) | گھبرائیں | `==-` | `==` | ہیں گرفتارِ وفا، زنداں سے گھبرائیں گے کیا |
| [251](http://localhost:5000/studio/ghalib/251) | ہوجائیے | `==-` | `==-=` | بے تکلف اے شرارِ جستہ کیا ہوجائیے |

## D. Unwritten izafat (9 lines)

**Question:** Several lines fit only if a word ends in a short izafat that the text does not mark (داغِ، سوزِ، شاہِ، اہلِ). Should the engine try an unmarked izafat between two nouns when the line otherwise fails? Or should I mark the izafat in the text instead?

| Ghazal | Word | Engine scans | Bahr needs | Line |
|---|---|---|---|---|
| [130](http://localhost:5000/studio/ghalib/130) | اہل | `=-` | `==` | یوں ہی گر روتا رہا غالب تو اے اہل جہاں |
| [75](http://localhost:5000/studio/ghalib/75) | اہلَ | `=-` | `==` | آتش پرست کہتے ہیں اہلَ جہاں مجھے |
| [295](http://localhost:5000/studio/ghalib/295) | بحرِ | `-x` | `=-` | سفینہ چاہیے اس بحرِ بیکراں کے لئے |
| [77](http://localhost:5000/studio/ghalib/77) | خوںِ | `-x` | `=-` | ہے خوںِ جگر جوش میں دل کھول کے روتا |
| [78](http://localhost:5000/studio/ghalib/78) | داغ | `=-` | `==` | ہوا جامِ زُمرّد بھی مجھے داغ پِلنگ آخر |
| [6](http://localhost:5000/studio/ghalib/6) | سوز | `=-` | `==` | دل مرا سوز ِنہاں سے بے محابا جل گیا |
| [148](http://localhost:5000/studio/ghalib/148) | شاہ | `=-` | `==` | مرے شاہ سلیماں جاہ سے نسبت نہیں غالب |
| [49](http://localhost:5000/studio/ghalib/49) | صید | `=-` | `==` | صید ز دام جستہ ہے اس دام گاہ کا |
| [110](http://localhost:5000/studio/ghalib/110) | عارِدل | `==` | `=-=` | ہے عارِدل نفس اگر آذر فشاں نہیں |

## E. Final consonant after a long vowel (ūn, īn, īf) (11 lines)

**Question:** جنون is in the dictionary as ju-nū-n (-=-). The meter wants -= (the final ن dropped) in some lines and -== in others. Is the rule: a final consonant after a long vowel counts as a short syllable only when the meter needs it, is dropped at the end of a misra, and joins the next word (wasl) before a vowel? And is final ن in گریبان/گلستان/آسمان read as ں (ghunna, no weight)?

| Ghazal | Word | Engine scans | Bahr needs | Line |
|---|---|---|---|---|
| [248](http://localhost:5000/studio/ghalib/248) | آسمان | `=-=-` | `--=` | آسمان بیضۂ قمری نظر آتا ہے مجھے |
| [106](http://localhost:5000/studio/ghalib/106) | اندھیر | `-=-` | `==-` | کیا کہوں تاریکئِ زندانِ غم اندھیر ہے |
| [238](http://localhost:5000/studio/ghalib/238) | تلک | `-=` | `=` | وا ں تلک کوئی کسی حیلے سے پہنچا دے مجھے |
| [147](http://localhost:5000/studio/ghalib/147) | جنون | `-=-` | `-=` | ملی نہ وسعتِ جولان یک جنون ہم کو |
| [10](http://localhost:5000/studio/ghalib/10) | حریف | `-=-` | `-==` | ناتوانی سے حریف دمِ عیسی نہ ہوا |
| [64](http://localhost:5000/studio/ghalib/64) | ردیف | `-=-` | `-==` | ہے ردیف شعر میں غالب ز بس تکرارِ دوست |
| [96](http://localhost:5000/studio/ghalib/96) | رسول | `-=-` | `-=` | دونوں کے دل حق آشنا دونوں رسول ص پر فِدا |
| [49](http://localhost:5000/studio/ghalib/49) | نشاط | `-=-` | `-=` | مقتل کو کس نشاط سے جا تا ہو ں میں کہ ہے |
| [106](http://localhost:5000/studio/ghalib/106) | گریبان | `-==-` | `-==` | ہے گریبان ننگِ پیراہن جو دامن میں نہیں |
| [249](http://localhost:5000/studio/ghalib/249) | گلستان | `-==-` | `-==` | بُھوکے نہیں ہیں سیرِ گلستان کے ہم ولے |
| [247](http://localhost:5000/studio/ghalib/247) | یقین | `-=-` | `-=` | یقین ہے ہم کو بھی، لیکن اب اس میں دم کیا ہے |

## F. Final ہ and ـیہ (8 lines)

**Question:** غالیہ is scanned =-= but needs =--: is final ہ after a short vowel always a short (ghā-li-ya)? And فتنۂ / قطرہء: is the hamza on ہ an izafat that adds a short (fit-na-e)?

| Ghazal | Word | Engine scans | Bahr needs | Line |
|---|---|---|---|---|
| [259](http://localhost:5000/studio/ghalib/259) | آیئنہ | `=-x` | `==-` | آیئنہ فرشِ شش جہتِ انتظار ہے |
| [194](http://localhost:5000/studio/ghalib/194) | غالیہ | `=-=` | `=-` | کہتے تو ہو تم سب کہ بتِ غالیہ مو آئے |
| [11](http://localhost:5000/studio/ghalib/11) | قطرہء | `==-` | `=-=` | کہ ہر یک قطرہء خوں دانہ ہے تسبیحِ مرجاں کا |
| [136](http://localhost:5000/studio/ghalib/136) | ناصِیہ | `=-=` | `=--` | یہ ہم سے نہ پوچھو کہ کہاں ناصِیہ سا ہیں |
| [81](http://localhost:5000/studio/ghalib/81) | ناصیہ | `=-=` | `=--` | ہوں در پہ ترے ناصیہ فرسا کوئی دن اور |
| [77](http://localhost:5000/studio/ghalib/77) | نبانہ | `-=x` | `=-` | ہوتے جو کئی دیدۂ خو نبانہ فشاں اور |
| [23](http://localhost:5000/studio/ghalib/23) | نگہ | `-x` | `=-=-` | شہیدانِ نگہ کا خوں بہا کیا |
| [138](http://localhost:5000/studio/ghalib/138) | گہ | `=` | `-` | گہ نالۂ کشیدہ، گہ اشکِ چکیدہ ہوں |

## G. Prefixes and compounds (بے، نا، بیخود …) (23 lines)

**Question:** بیخودی needs =-= (be-khu-dī) but gets ==- : should بے / بیخود be split off as a prefix? Several entries (میںطاقت، ہونےتک، کاروبارپہ، حشرونشر) are two words written without a space: should I fix those in the text, or teach the engine to split them?

| Ghazal | Word | Engine scans | Bahr needs | Line |
|---|---|---|---|---|
| [138](http://localhost:5000/studio/ghalib/138) | آئینے | `==x` | `=-=` | ڈرتا ہوں آئینے سے کہ مردم گزیدہ ہوں |
| [130](http://localhost:5000/studio/ghalib/130) | بخیئہ | `-==` | `=-=` | میری آہیں بخیئہ چاکِ گریباں ہو گئیں |
| [3](http://localhost:5000/studio/ghalib/3) | برہنگی | `-==` | `-=-=` | ڈھانپا کفن نے داغِ عیوبِ برہنگی |
| [11](http://localhost:5000/studio/ghalib/11) | بیخودوں | `==-` | `=-=` | وہ اک گلدستہ ہے ہم بیخودوں کے طاقِ نسیاں کا |
| [135](http://localhost:5000/studio/ghalib/135) | بیخودی | `==-` | `=-=-` | دیکھ کے میری بیخودی، چلنے لگی ہوا کہ یُوں |
| [162](http://localhost:5000/studio/ghalib/162) | بیخودی | `==-` | `=-=` | اک گونہ بیخودی مجھے دن رات چاہیے |
| [141](http://localhost:5000/studio/ghalib/141) | بےحاصل | `==-` | `=--=` | مے کشی کو نہ سمجھ بےحاصل |
| [116](http://localhost:5000/studio/ghalib/116) | تیوری | `-=x` | `=-=` | ہے تیوری چڑھی ہوئی اندر نقاب کے |
| [247](http://localhost:5000/studio/ghalib/247) | حشرونشر | `==-` | `=-=-` | نہ حشرونشر کا قائل نہ کیش و ملت کا |
| [126](http://localhost:5000/studio/ghalib/126) | سامنے | `=-=` | `=--` | جو آؤں سامنے اُن کے تو مرحبا نہ کہیں |
| [135](http://localhost:5000/studio/ghalib/135) | سامنے | `=-=` | `=--` | سامنے آن بیٹھنا، اور یہ دیکھنا کہ یُوں |
| [22](http://localhost:5000/studio/ghalib/22) | مسائل | `-==` | `-=-=` | یہ مسائل تصّوف یہ ترا بیان غالبؔ |
| [104](http://localhost:5000/studio/ghalib/104) | میںطاقت | `==-` | `-==` | دل میں‌طاقت، جگر میں حال کہاں |
| [119](http://localhost:5000/studio/ghalib/119) | میںک | `=-` | `--` | تُو تغافل میں‌کسی رنگ سے معذور نہیں |
| [96](http://localhost:5000/studio/ghalib/96) | نامور | `==-` | `=-=` | مملکتِ کمال میں ایک امیرِ نامور |
| [247](http://localhost:5000/studio/ghalib/247) | واسطے | `=-=` | `=--` | خدا کے واسطے ایسے کی پھر قسم کیا ہے؟ |
| [262](http://localhost:5000/studio/ghalib/262) | پلاسکو | `-==` | `-=-=` | واعظ! نہ تم پیو نہ کسی کو پلاسکو |
| [98](http://localhost:5000/studio/ghalib/98) | کاروبارپہ | `==-` | `=-=--` | بُلبُل کے کاروبارپہ ہیں خندہ ہائے گُل |
| [47](http://localhost:5000/studio/ghalib/47) | کرلیا | `==-` | `-=-=` | تا کرے نہ غمازی، کرلیا ہے دشمن کو |
| [65](http://localhost:5000/studio/ghalib/65) | کھولتے | `=-=` | `=--` | مند گئیں کھولتے ہی کھولتے آنکھیں غالب |
| [88](http://localhost:5000/studio/ghalib/88) | کھولتے | `=-=` | `=--=` | مُند گئیں کھولتے ہی کھولتے آنکھیں ہَے ہَے |
| [95](http://localhost:5000/studio/ghalib/95) | ہونےتک | `==-` | `=--=` | دل کا کیا رنگ کروں خونِ جگر ہونےتک |
| [61](http://localhost:5000/studio/ghalib/61) | ہوہوکر | `-==` | `=--=` | بس کہ دوڑے ہے رگِ تاک میں خوں ہوہوکر |

## H. Short words the meter wants short or long (23 lines)

**Question:** پر and کر are scanned as long but the meter wants them short. Are monosyllables like پر، کر، گہ، کہ always flexible (x)? نزع / رخم / سبک: is the middle letter moving (na-za') or still (naz')?

| Ghazal | Word | Engine scans | Bahr needs | Line |
|---|---|---|---|---|
| [261](http://localhost:5000/studio/ghalib/261) | اگر | `-=` | `--` | یا رب اگر ِان کردہ گناہوں کی سزا ہے |
| [37](http://localhost:5000/studio/ghalib/37) | تیرے | `=x` | `-=` | پھر تیرے کوچے کو جاتا ہے خیال |
| [100](http://localhost:5000/studio/ghalib/100) | دل | `=` | `=-=-` | بہ نالہ دل بستگی فراہم کر |
| [106](http://localhost:5000/studio/ghalib/106) | ذرّے | `x=` | `=-` | ذرّے اُس کے گھر کی دیواروں کے روزن میں نہیں |
| [132](http://localhost:5000/studio/ghalib/132) | رخم | `-=` | `=-` | نہیں ہے رخم کوئی بخیے کے درخُور مرے تن میں |
| [198](http://localhost:5000/studio/ghalib/198) | سبُک | `=-` | `-=` | بے اعتدالیوں سے سبُک سب میں ہم ہوئے |
| [77](http://localhost:5000/studio/ghalib/77) | سُبُک | `=-` | `-=` | ہر چند سُبُک دست ہوۓ بت شکنی میں |
| [96](http://localhost:5000/studio/ghalib/96) | لایا | `==` | `=-` | لایا ہے کہہ کے یہ غزل، شائبۂ رِیا سے دور |
| [39](http://localhost:5000/studio/ghalib/39) | لب | `=` | `-=` | لب خشک در تشنگی، مردگاں کا |
| [263](http://localhost:5000/studio/ghalib/263) | م | `-` | `=` | زمزم ہی پہ چھوڑو، مجھے کیا طوفِ حر م سے؟ |
| [194](http://localhost:5000/studio/ghalib/194) | نزع | `-=` | `=-` | ہوں کشمکشِ نزع میں ہاں جذبِ محبّت |
| [201](http://localhost:5000/studio/ghalib/201) | وائے | `==` | `=-` | وائے اگر عہد استوار نہیں ہے |
| [10](http://localhost:5000/studio/ghalib/10) | پر | `=` | `-` | ہوں ترے وعدہ نہ کرنے پر بھی راضی کہ کبھی |
| [118](http://localhost:5000/studio/ghalib/118) | چھتا | `-= / xx` | `-` | ہر اک سے پُو چھتا ہوں کہ “ جاؤں کدھر کو مَیں“ |
| [135](http://localhost:5000/studio/ghalib/135) | کر | `=` | `-` | سُن کر ستم ظریف نے مجھ کو اُٹھا دیا کہ یُوں ؟ |
| [135](http://localhost:5000/studio/ghalib/135) | کر | `=` | `-` | جو یہ کہے کہ ریختہ کیوں کر ہو رشکِ فارسی |
| [110](http://localhost:5000/studio/ghalib/110) | کہتے | `=x` | `=` | کہتے ہو “ کیا لکھا ہے تری سرنوشت میں“ |
| [190](http://localhost:5000/studio/ghalib/190) | کہیو | `==` | `=-` | میرا سلام کہیو اگر نامہ بر ملے |
| [182](http://localhost:5000/studio/ghalib/182) | کیے | `-=` | `--` | مانا کہ تم کہا کیے اور وہ سنا کیے |
| [259](http://localhost:5000/studio/ghalib/259) | گنوا | `==` | `-=` | دل مت گنوا، خبر نہ سہی سیر ہی سہی |
| [227](http://localhost:5000/studio/ghalib/227) | گُذر | `=-` | `-=` | شادی سے گُذر کہ ، غم نہ ہووے |
| [176](http://localhost:5000/studio/ghalib/176) | ہاے | `=-` | `==` | اثر فریادِ دل ہاے حزیں کا کس نے دیکھا ہے |
| [231](http://localhost:5000/studio/ghalib/231) | یعنی | `x=` | `=-` | یعنی اس بیمار کو نظارے سے پرہیز ہے |

## Z. Everything else (30 lines)

**Question:** Anything you recognise here: tell me the reading.

| Ghazal | Word | Engine scans | Bahr needs | Line |
|---|---|---|---|---|
| [208](http://localhost:5000/studio/ghalib/208) | آئیو | `=-=` | `=--` | تمہارے آئیو اے طرّہ ہاۓ خم بہ خم آگے |
| [259](http://localhost:5000/studio/ghalib/259) | اعِ | `-x` | `==` | اے عندلیب وقتِ ود اعِ بہار ہے |
| [227](http://localhost:5000/studio/ghalib/227) | اُردی | `--= / --x` | `==` | اُردی جو نہ ہو  تو دَے نہیں ہے |
| [62](http://localhost:5000/studio/ghalib/62) | بوقتِ | `=-x` | `-==` | خالی مجھے دکھلا کے بوقتِ سفر انگشت |
| [221](http://localhost:5000/studio/ghalib/221) | تغافلِ | `-=-x` | `-==-` | درسِ عنوانِ تماشا ، بہ تغافلِ خُوشتر |
| [183](http://localhost:5000/studio/ghalib/183) | تَدَر | `--x` | `-=` | بالِ تَدَر و جلوۂ موجِ شراب ہے |
| [242](http://localhost:5000/studio/ghalib/242) | جوئبارِ | `=--x` | `=-==` | شیشۂ مے سروِ سبزِ جوئبارِ نغمہ ہے |
| [142](http://localhost:5000/studio/ghalib/142) | خسروِ | `x=x` | `=--` | پیتا ہوں دھو کے خسروِ شیریں سخن کے پاؤں |
| [24](http://localhost:5000/studio/ghalib/24) | خونناب | `=-= / =-=-` | `--=` | ہر بُنِ مو سے دمِ ذکر نہ ٹپکے خونناب |
| [132](http://localhost:5000/studio/ghalib/132) | ربطیٔ | `---x / --=x` | `=-=` | نکو ہش مانعِ بے ربطئ شورِ جنوں آئی |
| [154](http://localhost:5000/studio/ghalib/154) | رہیے | `--x / ==` | `=-` | رہیے اب ایسی جگہ چل کر جہاں کوئی نہ ہو |
| [190](http://localhost:5000/studio/ghalib/190) | ساکنانِ | `==x` | `=-=-` | اے ساکنانِ کوچۂ دل دار دیکھنا |
| [127](http://localhost:5000/studio/ghalib/127) | سروپا | `-=x` | `--=` | اشک کو بے سروپا باندھتے ہیں |
| [259](http://localhost:5000/studio/ghalib/259) | سعتِ | `=x` | `-` | گردام یہ ہے و سعتِ صحرا شکار ہے |
| [75](http://localhost:5000/studio/ghalib/75) | سمجھے | `--x / ==` | `=-` | طوطی کا عکس سمجھے ہے زنگار دیکھ کر |
| [261](http://localhost:5000/studio/ghalib/261) | شہیدانِ | `-=-x` | `-==-` | معلوم ہوا حالِ شہیدانِ گزشتہ |
| [36](http://localhost:5000/studio/ghalib/36) | صقیلِ | `-=x` | `=--` | یک الِف بیش نہیں صقیلِ آئینہ ہنوز |
| [240](http://localhost:5000/studio/ghalib/240) | طرواتِ | `==x` | `-=-` | طرواتِ چمن و خوبئِ ہوا کہیے |
| [126](http://localhost:5000/studio/ghalib/126) | فتنۂ | `x--x` | `=-` | کہ ’ آج بزم میں کچھ فتنۂ و فساد نہیں‘ |
| [96](http://localhost:5000/studio/ghalib/96) | قاسسم | `==x` | `=-` | ہم سخن اور ہم زباں، حضرتِ قاسسم و طباں |
| [272](http://localhost:5000/studio/ghalib/272) | مستعدِ | `x--x` | `=-==` | مستعدِ قتلِ یک عالم ہے جلاّدِ فلک |
| [120](http://localhost:5000/studio/ghalib/120) | نہیں“ | `==` | `=` | دی ہی جائے دہن اس کو دمِ ایجاد “ نہیں“ |
| [66](http://localhost:5000/studio/ghalib/66) | وبست | `==` | `=-` | گلشن میں بند وبست بہ رنگِ دگر ہے آج |
| [11](http://localhost:5000/studio/ghalib/11) | پرتوِ | `x=x` | `=-=` | ہنوز اک "پرتوِ نقشِ خیالِ یار" باقی ہے |
| [152](http://localhost:5000/studio/ghalib/152) | پرستوں | `=-=` | `-=--` | تمہیں کہو کہ گزارا صنم پرستوں کا |
| [99](http://localhost:5000/studio/ghalib/99) | چراغانِ | `-=-x` | `-===` | ہیں "چراغانِ شبستانِ دلِ پروانہ" ہم |
| [46](http://localhost:5000/studio/ghalib/46) | چشمکہاے | `=-= / =-x` | `===-` | گردشِ مجنوں بہ چشمکہاے لیلیٰ آشنا |
| [1](http://localhost:5000/studio/ghalib/1) | کاوکاوِ | `==x` | `=-==` | کاوکاوِ سخت جانی ہائے تنہائی نہ پوچھ |
| [107](http://localhost:5000/studio/ghalib/107) | گراک | `-= / -=-` | `==` | گراک ادا ہو تو اُسے اپنی قضا کہوں |
| [96](http://localhost:5000/studio/ghalib/96) | گُلکدۂ | `x` | `=--=` | گُلکدۂ تلاش کو، ایک ہے رنگ، اک ہے بو |

## Appendix A. Lines that need two or more changes

| Ghazal | Candidate words (scans → needs) | Line |
|---|---|---|
| [6](http://localhost:5000/studio/ghalib/6) | آتش `=x`→`=-=`; خاموش `==-`→`===-` | آتش خاموش کی مانند، گویا جل گیا |
| [8](http://localhost:5000/studio/ghalib/8) | پیشہ `=x`→`=--==`; طلبگارِ `x`→`-==-`; مرد `=-`→`==-=-` | "عشقِ نبرد پیشہ" طلبگارِ مرد تھا |
| [8](http://localhost:5000/studio/ghalib/8) | کفن `--/-=`→`-=-`; اسد `-=`→`--=` | یہ لاشِ بے کفن اسد خستہ جاں کی ہے |
| [10](http://localhost:5000/studio/ghalib/10) | سرمنزلِ `x`→`==--`; تقوی `x=/xx`→`=--==`; نہ `-`→`-==-`; ہوا `-x`→`==--=` | گر نفَس جادۂ سرمنزلِ تقوی نہ ہوا |
| [11](http://localhost:5000/studio/ghalib/11) | بیدادِکاوش `==-`→`==-==`; ہائے `=-/=x`→`===-`; مژگاں `x=`→`=-==` | بیاں کیا کیجئے بیدادِکاوش ہائے مژگاں کا |
| [15](http://localhost:5000/studio/ghalib/15) | پرہے `-=-/x-x`→`=-`; عالم `=x`→`=` | منہ نہ کھلنے پرہے وہ عالم کہ دیکھا ہی نہیں |
| [17](http://localhost:5000/studio/ghalib/17) | تھا `x`→`=-===`; سپندِبزمِ `x`→`-===-`; گو `=/x`→`===-=`; تھا `x`→`===-=` | تھا سپندِبزمِ وصلِ غیر ، گو بیتاب تھا |
| [20](http://localhost:5000/studio/ghalib/20) | قدم `-=`→`-==`; وحشت `xx`→`==-`; سے `x`→`-=`; درسِ `=x`→`===`; دفتر `xx`→`=-=`; امکاں `==/x=`→`===`; کھلا `-=/-x/xx`→`=-=` | یک قدم وحشت سے درسِ دفتر امکاں کھلا |
| [33](http://localhost:5000/studio/ghalib/33) | بحر `x`→`--=`; گر `=`→`-==` | بحر گر بحر نہ ہوتا تو بیاباں ہوتا |
| [36](http://localhost:5000/studio/ghalib/36) | شبستان `-==-`→`-==--`; سمجھا `=x`→`-=` | ہر قدم سائے کو میں اپنے شبستان سمجھا |
| [41](http://localhost:5000/studio/ghalib/41) | رشتۂٴ `x`→`=-=`; ہر `=`→`-==` | رشتۂٴ ہر شمع خارِ کِسوتِ فانوس تھا |
| [45](http://localhost:5000/studio/ghalib/45) | حاصل `=x`→`==-`; سواے `==/=x`→`-=-` | حاصل سواے حسرتِ حاصل نہیں رہا |
| [47](http://localhost:5000/studio/ghalib/47) | ان `=`→`=-`; کو `x`→`-=`; دکھلادوں `==-`→`===` | در دِ دل لکھوں کب تک جاؤں ان کو دکھلادوں |
| [47](http://localhost:5000/studio/ghalib/47) | ہم `=`→`-=-`; نے `x`→`-=`; ہمزباں `-=-/-==`→`=-=` | دوست کی شکایت میں ہم نے ہمزباں اپنا |
| [57](http://localhost:5000/studio/ghalib/57) | ہے `x`→`===-=`; مُہرنوازش `x`→`==-==`; ہے `x`→`=-===` | مِسی آلود ہے مُہرنوازش نامہ ظاہر ہے |
| [57](http://localhost:5000/studio/ghalib/57) | بامیّدِ `=-x/x=x`→`-===`; نگاہِ `-=x`→`=-==` | بامیّدِ نگاہِ خاص ہوں محمل کشِ حسرت |
| [58](http://localhost:5000/studio/ghalib/58) | نقص `=-`→`=--`; پر `-/=`→`-=`; اپنے `xx`→`==-`; ہوا `-x`→`--=`; جو `x`→`==`; مطلعِ `x-x`→`=--=`; کامل `=x`→`==-`; ہوا `-x`→`--=` | نقص پر اپنے ہوا جو مطلعِ کامل ہوا |
| [61](http://localhost:5000/studio/ghalib/61) | ہے `x`→`--==`; گزرگاہِ `x`→`-==-`; خیال `-=-`→`==--=` | موجۂ گل سے چراغاں ہے گزرگاہِ خیال |
| [63](http://localhost:5000/studio/ghalib/63) | علٰی `-=`→`-==`; الرّغم `x`→`=-`; دشمن `xx`→`-==`; شہیدِ `-=x`→`=-==` | علٰی الرّغم دشمن، شہیدِ وفا ہوں |
| [78](http://localhost:5000/studio/ghalib/78) | حیرت `=x`→`=-=`; آئینہ `=xx`→`===-`; ہے `x`→`-=`; سامانِ `==x`→`===-`; زنگ `=/=-`→`-=` | صفاۓ حیرت آئینہ ہے سامانِ زنگ آخر |
| [78](http://localhost:5000/studio/ghalib/78) | ماندہ `=-x`→`=-`; پاتا `==/=x`→`=`; آخر `==`→`=` | تغیر " آبِ برجا ماندہ" کا پاتا ہے رنگ آخر |
| [81](http://localhost:5000/studio/ghalib/81) | مانا `=x`→`==-`; کہ `-`→`--`; ھمیشہ `=x`→`-==` | مانا کہ ھمیشہ نہیں اچھا کوئی دن اور |
| [87](http://localhost:5000/studio/ghalib/87) | نہ `-`→`--`; گل `=`→`-=` | نہ گل نغمہ ہوں نہ پردۂ ساز |
| [92](http://localhost:5000/studio/ghalib/92) | ترے `-x`→`-`; لرزنے `=-=/=-x`→`-=-` | ترے لرزنے سے ظاہر ہے ناتوانیِ شمع |
| [92](http://localhost:5000/studio/ghalib/92) | ریزیٔ `=-x`→`====-`; باد `=x`→`==-=-`; و `x`→`-=-=`; بہ `-`→`=-=-` | بہ جلوہ ریزئ باد و بہ پرفشانیِ شمع |
| [94](http://localhost:5000/studio/ghalib/94) | کنارِ `-=x`→`-===`; بحر `x`→`=-`; پر `=`→`-=` | شورِ جولاں تھا کنارِ بحر پر کس کا کہ آج |
| [94](http://localhost:5000/studio/ghalib/94) | نہ `-`→`-=`; کھینچوں `-==/=-=/==`→`===`; گا `x`→`=-`; پَے `x`→`-=`; توفیرِ `==x`→`===-`; درد `=-`→`-=` | غیر کی منت نہ کھینچوں گا پَے توفیرِ درد |
| [96](http://localhost:5000/studio/ghalib/96) | تازگئِ `=-x`→`-=--=`; بساطِ `-=x`→`=-=-` | ایک وفا و مہر میں تازگئِ بساطِ دہر |
| [101](http://localhost:5000/studio/ghalib/101) | حلقۂ `x-x`→`=-`; ہائے `=-/=x`→`-` | وہ حلقۂ ہاۓ زلف کمیں میں ہیں اے خدا |
| [108](http://localhost:5000/studio/ghalib/108) | ہوںک `=-`→`=`; سکوں `-x`→`=` | میں گیا وقت نہیں ہوں‌کہ پھر آ بھی نہ سکوں |
| [110](http://localhost:5000/studio/ghalib/110) | قہروعتاب `==-`→`==-=-`; ہے `x`→`=-=` | ہر چند جاں گدازئِ قہروعتاب ہے |
| [110](http://localhost:5000/studio/ghalib/110) | ھَل `-`→`-=`; مِن `=`→`==`; مَزِید `-=-`→`=-=-` | جاں مطربِ ترانہ ھَل مِن مَزِید ہے |
| [113](http://localhost:5000/studio/ghalib/113) | گئی `-x`→`-==`; ماندِ `=x`→`==-`; گلُ `=`→`-=` | کھِل گئی ماندِ گلُ سوَ جا سے دیوارِ چمن |
| [116](http://localhost:5000/studio/ghalib/116) | کام `=-`→`=-=`; نہ `-`→`=-` | وہ سحر مدعا طلبی میں کام نہ آئے |
| [117](http://localhost:5000/studio/ghalib/117) | سُوء `=`→`=-`; ظن `=`→`-=` | یہ سُوء ظن ہے ساقئ کوثر کے باب میں |
| [118](http://localhost:5000/studio/ghalib/118) | پہچانتا `--x-x/==-`→`==-=`; نہیں `-x`→`=-=` | پہچانتا نہیں ہُوں ابھی راہبر کو مَیں |
| [120](http://localhost:5000/studio/ghalib/120) | تسلیم `x=-`→`==--`; وبداحالِ `==x`→`-==-` | وائے مظلومئ تسلیم وبداحالِ وفا |
| [123](http://localhost:5000/studio/ghalib/123) | کافر `=x`→`==-=`; کو `x`→`-==`; اُلفت `xx`→`===-`; آزمانے `==x`→`=-==` | نہ کر سرگرم اس کافر کو اُلفت آزمانے میں |
| [130](http://localhost:5000/studio/ghalib/130) | بنات `-=/-=-`→`-===`; النعشِ `x`→`==-`; گردوں `xx`→`=-==`; دن `=`→`===`; کو `x`→`==-`; پردے `xx`→`=-==`; میں `x`→`===`; نہاں `-=`→`==-=` | تھیں بنات النعشِ گردوں دن کو پردے میں نہاں |
| [131](http://localhost:5000/studio/ghalib/131) | سادگی `=-x`→`=-=-`; پہ `x`→`-=`; کوں `x`→`=-`; نہ `-`→`--`; مر `=`→`-=` | اس سادگی پہ کوں نہ مر جائے اے خُدا! |
| [132](http://localhost:5000/studio/ghalib/132) | ہُوا `-x`→`-==`; ہے `x`→`==`; خندہ `xx`→`=-=`; احباب `x=-`→`===` | ہُوا ہے خندہ احباب بخیہ جَیب و دامن میں |
| [138](http://localhost:5000/studio/ghalib/138) | دردمند `=-=/==-`→`=-=-`; جبر `=-`→`-=-` | ہوں دردمند، جبر ہو یا اختیار ہو |
| [144](http://localhost:5000/studio/ghalib/144) | سعی `=-`→`=--`; سے `x`→`-=`; لہنا `x`→`==`; نہیں `-x`→`=-=` | غالب کچھ اپنی سعی سے لہنا نہیں مجھے |
| [148](http://localhost:5000/studio/ghalib/148) | فریدون `-==x`→`-`; کیخسرو `==x`→`-` | فریدون و جم و کیخسرو و داراب و بہمن کو |
| [156](http://localhost:5000/studio/ghalib/156) | گیا `-x`→`-====`; ہے `x`→`--==-`; خمِ `xx`→`==-=-`; جعدِ `=x`→`=-=-=`; پُرشکن `x`→`=-=-`; تکیہ `xx`→`-=--=` | کہ بن گیا ہے خمِ جعدِ پُرشکن تکیہ |
| [156](http://localhost:5000/studio/ghalib/156) | روارکھونہ `-=x`→`-=-=-`; رکھو `-=/-x`→`=--=` | روارکھونہ رکھو، تھاجو لفظ تکیہ کلام |
| [162](http://localhost:5000/studio/ghalib/162) | خرابات `-==`→`-==-`; چاہیے `=-=/=-x`→`-=-=` | مسجد کے زیرِ سایہ خرابات چاہیے |
| [178](http://localhost:5000/studio/ghalib/178) | کہ `-`→`-=`; دودِ `=x`→`===`; شعلہ `xx`→`=-=`; آواز `==-`→`===-` | سرمہ تو کہوے کہ دودِ شعلہ آواز ہے |
| [184](http://localhost:5000/studio/ghalib/184) | قدر `--/-=/=/=-`→`-`; اتنا `xx`→`=`; کھنچتا `-==/=-x`→`==` | کھینچتا ہے جس قدر اتنا ہی کھنچتا جائے ہے |
| [192](http://localhost:5000/studio/ghalib/192) | معین `-=-/-==`→`-=--=`; ھے `-`→`-=` | موت کا ایک دن معین ھے |
| [195](http://localhost:5000/studio/ghalib/195) | بیقراری `=-=`→`=-=--`; ہے `x`→`--=` | پھر کچھ اس دل کو بیقراری ہے |
| [195](http://localhost:5000/studio/ghalib/195) | بیقراری `=-=`→`=-=--`; ہے `x`→`--=` | محشرستانِ بیقراری ہے |
| [195](http://localhost:5000/studio/ghalib/195) | جہان `-=-`→`-=-=`; میں `x`→`=-`; اندھیر `-=-`→`--=` | ہو رہا ہے جہان میں اندھیر |
| [200](http://localhost:5000/studio/ghalib/200) | نائے `--x/=-x`→`=`; نوش `=-`→`=` | زنہار اگر تمہیں ہوسِ ناۓ و نوش ہے |
| [205](http://localhost:5000/studio/ghalib/205) | وائے `==`→`=-`; اگر `-=`→`=` | اے وائے اگر معرضِ اظہار میں آوے |
| [223](http://localhost:5000/studio/ghalib/223) | گِرانجانی `-==/-=x`→`-===`; کرے `-x`→`=-=` | آبگینہ کوہ پر عرضِ گِرانجانی کرے |
| [224](http://localhost:5000/studio/ghalib/224) | اُس `=`→`-`; ”ذرا `==`→`-=`; میرے `=x`→`-` | کہا جو اُس نے  ”ذرا میرے پاؤں داب تو دے“ |
| [227](http://localhost:5000/studio/ghalib/227) | بوتے `==/=x`→`=--=`; ہیں `x`→`-=-`; باغباں `=-=`→`=-=-`; تونبے `=x`→`-==` | کیوں بوتے ہیں باغباں تونبے |
| [227](http://localhost:5000/studio/ghalib/227) | کیا `-=/=`→`-`; ”اَے `-=/-x`→`=` | آخر تُو کیا ہے  ”اَے نہیں ہے“ |
| [239](http://localhost:5000/studio/ghalib/239) | حال `=-`→`=--`; ہے `x`→`-=`; میر `=/=-`→`==`; ا `-`→`=` | مت پوچھ کہ کیا حال ہے میر ا ترے پیچھے |
| [240](http://localhost:5000/studio/ghalib/240) | مرض `-=/=-`→`=-=--`; لکھیے `=x`→`=--=` | کہیں حقیقتِ جانکاہئِ مرض لکھیے |
| [245](http://localhost:5000/studio/ghalib/245) | بیکاریٔ `-=--x/==x`→`==-=`; جنوں `-x`→`=-=` | بیکارئ جنوں کو ہے سر پیٹنے کا شغل |
| [246](http://localhost:5000/studio/ghalib/246) | سنو `-=`→`-==`; اگر `-=`→`=-=` | نہ سنو اگر برا کہے کوئی |
| [247](http://localhost:5000/studio/ghalib/247) | داد `=-`→`=`; ودید `-=-`→`=-` | وہ داد ودید گراں مایہ شرط ہے ہمدم |
| [249](http://localhost:5000/studio/ghalib/249) | کوکبہ `=-x`→`=--=`; شہریار `=-=-`→`==-=-` | روندی ہوئی ہے کوکبہ شہریار کی |
| [257](http://localhost:5000/studio/ghalib/257) | چراغِ `-=x`→`-===-`; روشن `=x`→`=-=`; اپنا `xx`→`===`; قلزم `xx`→`=-=`; ِصرصر `xx`→`===`; کا `x`→`=-`; مرجاں `==/x=`→`-==`; ہے `x`→`==` | چراغِ روشن اپنا قلزم ِصرصر کا مرجاں ہے |
| [261](http://localhost:5000/studio/ghalib/261) | آئینہ `=xx`→`==`; اند `--/-=`→`=` | آئینہ بہ اند ازِ گل آغوش کشا ہے |
| [261](http://localhost:5000/studio/ghalib/261) | پرتوِ `x=x`→`=--`; خورشیدِ `x=x`→`=-` | اے پرتوِ خورشیدِ جہاں تاب اِدھر بھی |
| [261](http://localhost:5000/studio/ghalib/261) | بیگانگ `=-=-/==-`→`==--`; ئِ `x`→`-=`; خلق `=-`→`==-` | بیگانگئِ خلق سے بیدل نہ ہو غالب |

## Appendix B. Lines with no single-word fix

| Ghazal | Line | Engine code |
|---|---|---|
| [3](http://localhost:5000/studio/ghalib/3) | سرگشتۂ خمارِ رسوم و قیود تھا | `` |
| [9](http://localhost:5000/studio/ghalib/9) | شمار سبحہ مرغوبِ بتِ مشکل پسند آیا | `-=-xxx=xxxxx-===` |
| [9](http://localhost:5000/studio/ghalib/9) | تماشائے بہ یک کف بُردنِ صد دل، پسند آیا | `` |
| [9](http://localhost:5000/studio/ghalib/9) | ہوائے سیرِگل آئینۂ بے مہرئ قاتل | `-xx==-=x-x=xxx=x` |
| [9](http://localhost:5000/studio/ghalib/9) | کہ اندازِ بخوں غلطیدنِبسمل پسند آیا | `` |
| [11](http://localhost:5000/studio/ghalib/11) | کرے جو پرتوِ خُورشید عالم شبنمستاں کا | `` |
| [13](http://localhost:5000/studio/ghalib/13) | جوتو دریائے مے ہے تو میں خمیازہ ہوں ساحل کا | `=xx=xxxxxx=xx=xx` |
| [19](http://localhost:5000/studio/ghalib/19) | واۓ دیوانگئ شوق کہ ہر دم مجھ کو | `` |
| [21](http://localhost:5000/studio/ghalib/21) | دوست غمخواری میں میری سعی فرمائیں گے کیا | `` |
| [23](http://localhost:5000/studio/ghalib/23) | نفس موجِ محیطِ بیخودی ہے | `` |
| [34](http://localhost:5000/studio/ghalib/34) | ہوئی مدت کہ غالب مرگیا، پر یاد آتا ہے | `` |
| [36](http://localhost:5000/studio/ghalib/36) | وہ میری چینِ جبیں سے غمِ پنہاں سمجھا | `x=x=x-=xxxx==x` |
| [38](http://localhost:5000/studio/ghalib/38) | پیشے میں عیب نہیں رکھیے نہ فرہاد کو نام | `==--=--=--=--=--=-` |
| [44](http://localhost:5000/studio/ghalib/44) | فنا کو عشق ہے بے مقصداں حیرت پرستاراں | `` |
| [47](http://localhost:5000/studio/ghalib/47) | دے وہ جس قد ر ذلت ہم ہنسی میں ٹالیں گے | `xx==-xx=-xx=xx` |
| [52](http://localhost:5000/studio/ghalib/52) | مِٹ گیا گھِسنے میں اُس عُقدے کا وا ہو جانا | `=-x-=-x=xxxxx==` |
| [54](http://localhost:5000/studio/ghalib/54) | رنگ اڑتا ہے گُلِستاں کے ہواداروں کا | `===--===--===` |
| [76](http://localhost:5000/studio/ghalib/76) | کہ فرقت میں تری آتش برستی تھی گلِستاں پر | `` |
| [79](http://localhost:5000/studio/ghalib/79) | اسد بسمل ہے کس انداز کا قاتل سے کہتا ہے | `-=xx=x=-x=xx=xx` |
| [82](http://localhost:5000/studio/ghalib/82) | کہ دیجئے آئینۂ انتظار کو پرواز | `` |
| [83](http://localhost:5000/studio/ghalib/83) | ہے نازِ مفلساں "زرِ ا ز دست رفتہ" پر | `` |
| [95](http://localhost:5000/studio/ghalib/95) | دیکھیں کیا گُزرے ہے قطرے پہ گُہر ہونے تک | `=====--=--====` |
| [95](http://localhost:5000/studio/ghalib/95) | پرتوِ خُور سے  ہے شبنم کو فنا کی تعلیم | `x=xxxxxxx-=xx=-` |
| [96](http://localhost:5000/studio/ghalib/96) | ایک مُحبِّ چار یار، عاشقِ ہشت و چار ایک | `` |
| [102](http://localhost:5000/studio/ghalib/102) | نگاہ آشناۓ گل و خار ہیں ہم | `` |
| [105](http://localhost:5000/studio/ghalib/105) | ہوتی آئی ہے کہ اچھوں کو برا کہتے ہیں | `=====--=--====` |
| [105](http://localhost:5000/studio/ghalib/105) | وحشت و شیفتہ اب مرثیہ کہویں شاید | `=--=--=--=====` |
| [109](http://localhost:5000/studio/ghalib/109) | ہم سے کھل جاؤ بوقتِ مے پرستی ایک دن | `` |
| [116](http://localhost:5000/studio/ghalib/116) | وہ نالہ دل میں خس کے برابر جگہ نہ پائے | `x=x=x=x-=x-=-=x` |
| [117](http://localhost:5000/studio/ghalib/117) | جاں کیوں نکلنے لگتی ہے تن سے دمِ سماع | `x==-===x=xxx-=-` |
| [118](http://localhost:5000/studio/ghalib/118) | لو، وہ بھی کہ رہے ہیں کہ بے ننگ و نام ہے‘ | `` |
| [119](http://localhost:5000/studio/ghalib/119) | کس رعونت سے وہ کہتے ہیں کہ “ ہم حور نہیں“ | `` |
| [120](http://localhost:5000/studio/ghalib/120) | گر چراغانِ سرِ راہ گُزرِ باد نہیں | `` |
| [126](http://localhost:5000/studio/ghalib/126) | یہ کیا؟ کہ تم کہو، اور وہ کہیں کہ“یاد نہیں“ | `` |
| [129](http://localhost:5000/studio/ghalib/129) | لعل و زمرّد و زر و گوھر نہیں ہُوں میں | `=--=--===--===` |
| [135](http://localhost:5000/studio/ghalib/135) | میں نے کہا کہ “ بزمِ ناز چاہیے غیر سے تہی“ | `` |
| [139](http://localhost:5000/studio/ghalib/139) | جس دن سے کہ ہم خستہ گرفتارِ بلا ہیں | `==x-=xx-==x-xx` |
| [142](http://localhost:5000/studio/ghalib/142) | دھوتا ہوں جب میں پینے کو اس سیم تن کے پاؤں | `=xx=x==x==-=x=x` |
| [142](http://localhost:5000/studio/ghalib/142) | رکھتا ہے ضد سے کھینچ کے باہر لگن کے پاؤں | `==x=x=-x=x-=x=x` |
| [142](http://localhost:5000/studio/ghalib/142) | دی سادگی سے جان پڑوں کوہکن کے پاؤں | `` |
| [142](http://localhost:5000/studio/ghalib/142) | ہیہات کیوں نہ ٹوٹ گیے پیر زن کے پاؤں | `` |
| [142](http://localhost:5000/studio/ghalib/142) | ہو کر اسیر دابتے ہیں راہ زن کے پاؤں | `` |
| [142](http://localhost:5000/studio/ghalib/142) | تن سے سوا فِگار ہیں اس خستہ تن کے پاؤں | `` |
| [142](http://localhost:5000/studio/ghalib/142) | ہلتے ہیں خود بہ خود مرے، اندر کفن کے، پاؤں | `` |
| [142](http://localhost:5000/studio/ghalib/142) | اڑتے ہوئے الجھتے ہیں مرغِ چمن کے پاؤں | `==-x-=xx=xxxx=x` |
| [142](http://localhost:5000/studio/ghalib/142) | دکھتے ہیں آج اس بتِ نازک بدن کے پاؤں | `--xx=-=xx==-=x=x` |
| [146](http://localhost:5000/studio/ghalib/146) | برق ہنستی ہے کہ فرصت کوئی دم دے ہم کو | `` |
| [153](http://localhost:5000/studio/ghalib/153) | سبک سر بن کے کیا پوچھیں کہ ہم سے سر گراں کیوں ہو | `` |
| [158](http://localhost:5000/studio/ghalib/158) | دشوارئِ رہ و ستمِ ہمرہاں نہ پوچھ | `` |
| [173](http://localhost:5000/studio/ghalib/173) | ۔۔۔۔۔۔۔۔۔دد۔۔۔۔۔۔۔۔۔۔۔۔۔۔۔۔ | `` |
| [173](http://localhost:5000/studio/ghalib/173) | کر ۔ نسخۂ مہر | `` |
| [175](http://localhost:5000/studio/ghalib/175) | کندھا بھی کہاروں کو بدلنے نہیں دیتے | `xxx-==x=-=-x==` |
| [192](http://localhost:5000/studio/ghalib/192) | پر طبعیت ادھر نہیں آتی | `===--=--==` |
| [206](http://localhost:5000/studio/ghalib/206) | وہ سمجھتے ہیں کہ بیمار کا حال اچّھا ہے | `` |
| [209](http://localhost:5000/studio/ghalib/209) | آستاں پر ترے مہ ناصیہ سا ہوتا ہے | `=-==-x==-=x=xx` |
| [212](http://localhost:5000/studio/ghalib/212) | دیکھو اے ساکنانِ خطّۂ خاک | `==x==xx-x=-` |
| [221](http://localhost:5000/studio/ghalib/221) | بیخودی بسترِ تمہیدِ فراغت ہو جو | `==-=-xx=x-=xxx` |
| [230](http://localhost:5000/studio/ghalib/230) | اسد ہے نزع میں ، چل بیوفا ! برائے خُدا! | `` |
| [232](http://localhost:5000/studio/ghalib/232) | رہے ہے یوں گِہ و بے گہِ  کہ کُوئے دوست کو اب | `--=--===--===--=` |
| [232](http://localhost:5000/studio/ghalib/232) | اُنہیں سوال پہ زعمِ جنوں ہے ، کیوں لڑیئے | `` |
| [235](http://localhost:5000/studio/ghalib/235) | وہ آیا بزم میں ، دیکھو ، نہ کہیو پھر کہ ”غافل تھے“ | `` |
| [235](http://localhost:5000/studio/ghalib/235) | نہیں کچھ سُبحۂ و زُنّار کے پھندے میں گیرائی | `` |
| [235](http://localhost:5000/studio/ghalib/235) | مگر پھر تابِ زُلفِ پُرشکن کی آزمائش ہے | `-===x=x` |
| [235](http://localhost:5000/studio/ghalib/235) | رگ و پَے میں جب اُترے زہرِ غم ، تب دیکھیے کیا ہو! | `` |
| [236](http://localhost:5000/studio/ghalib/236) | کبھی نیکی بھی اُس کے جی میں ، گر آجائے ہے ، مُجھ سے | `` |
| [236](http://localhost:5000/studio/ghalib/236) | کہ جتنا کھینچتا ہوں  اور کِھنچتا جائے ہے مُجھ سے | `-xx=-=x=-` |
| [238](http://localhost:5000/studio/ghalib/238) | یاں تلک میری گرفتاری سے وہ خو ش ہے کہ مَیں | `` |
| [239](http://localhost:5000/studio/ghalib/239) | سچ کہتے ہو خود بین و خود آرا ہوں، نہ کیو ں ہوں | `` |
| [240](http://localhost:5000/studio/ghalib/240) | رہے نہ جان تو قاتل کو خونبہا دیجے | `` |
| [248](http://localhost:5000/studio/ghalib/248) | مدّعا محوِتماشائے شکستِ دل ہے | `` |
| [250](http://localhost:5000/studio/ghalib/250) | بھر م کھل جائے ظالم تیرے قامت کی درازی کا | `` |
| [250](http://localhost:5000/studio/ghalib/250) | ذرا کر زور سینے پر کہ تیر پر ستم نکلے | `` |
| [253](http://localhost:5000/studio/ghalib/253) | قیامت کشتۂٴ لعل بتاں کا خواب سنگیں ہے | `` |
| [256](http://localhost:5000/studio/ghalib/256) | مر ی قسمت میں یو ں تصویر ہے شب ہائے ہجرا ں کی | `` |
| [258](http://localhost:5000/studio/ghalib/258) | خموشی میں تماشا ادا نکلتی ہے | `` |
| [258](http://localhost:5000/studio/ghalib/258) | صبا جو غنچے کے پردے میں‌جا نکلتی ہے | `` |
| [295](http://localhost:5000/studio/ghalib/295) | بلا سے!گر مژۂ یار تشنۂ خوں ہے | `` |
| [295](http://localhost:5000/studio/ghalib/295) | کہ میرے نطق نے بوسے مر ی زباں کے لئے | `` |
