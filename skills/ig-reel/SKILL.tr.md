# Reels senaryosu

> Türkçe kullanım rehberi. Betikler çoğunlukla İngilizce sözcük listeleri ve yer yer ASCII karakter kuralları kullanır. Türkçe kural desteği yalnızca `ig-reel/hookscore.py` içindedir ve doğrulanmış bir ölçüm değildir (kapsam: `README.tr.md`); diğer betiklerin Türkçe puanlarını geçerli sayma. Türkçe konuşma süresini sesli prova ile doğrula; anlam, açıklık ve marka sesini elle değerlendir. `--lang` seçeneği yalnızca `hookscore.py` aracında vardır.

## Ortak bağlam

Varsa `~/.claude/instagram/voice.md`, `swipe.md`, `plan.md` ve `log.md` içinden yalnızca görevle ilgili dosyaları oku. Marka sesi yoksa `templates/voice.tr.md` şablonunu öner; verilen bağlamla ilerle. Kişisel/müşteri verilerini herkese açık Git deposuna ekleme. Diğer becerileri `/ig-reel` gibi çağır veya ilgili `SKILL.md` dosyasını oku.

Veri, müşteri sonucu ve alıntı uydurma. Bilinmeyen değeri `{{doğrulanacak bilgi}}` ile işaretle. İçerik ve yanıt taslakları hazırla; Instagram'a gönderi/yorum/DM gönderme. Platform sayılarını değişmez kural gibi sunma; güncel iddia gerekiyorsa resmî kaynaktan doğrula.


1. Konuyu, hedef izleyiciyi, tek somut sorunu, doğrulanmış örneği ve istenen süreyi belirle. Tek videoya tek fikir koy.
2. `hooks.json` içindeki İngilizce formülleri oku ve Türkçe anlatıma uyarla. Varsa `swipe.md` içindeki kullanıcı verisini genel önerilerin önüne koy.
3. Birbirinden farklı üç formülle üç açılış yaz. Her biri için konuşulan cümleyi ve en fazla altı sözcüklük ekran metnini ayrı ver.
4. Üç Türkçe açılışı kısalık, somutluk, açıklık ve izleyiciye uygunluk açısından elle karşılaştır. Ardından bu klasörde `python3 hookscore.py hooks.txt --lang tr` çalıştır. Puan sezgisel bir kontroldür: Türkçe için doğrulanmadı, izlenme tahmini değildir; puan uydurma.
5. Seçilen açılışla senaryoyu satır başına bir sahne olacak biçimde yaz: açılış, sorunun önemi, açıklama, karşılık ve tek eylem çağrısı. Son satır uygunsa ilk satırdaki fikre bağlansın.
6. Hedef süreyi talebe göre ayarla. Türkçe metni sesli oku ve gerçek süreyi ölç. İlk cümleyi kısa tut, uzun durağan sahneleri böl. Kaynak `beats.py` ASCII sözcük sayımı Türkçe karakterleri bölebilir; Türkçe süreyi bu araçla doğrulanmış sayma.
7. Metni `ig-human` ile düzenle. İki düzeltme turundan sonra puanı zorlamak yerine kalan sorunu açıkla.

Çıktı: üç açılış ve araç puanları, seçimin nedeni, kopyalanabilir konuşma metni, zamanlı ekran metinleri, sahne/görüntü önerileri ve tek CTA. 1080×1920 tasarımda metni arayüz alanlarından uzak tut; önizlemede doğrula. Bu iş akışı video render etmez.

Kullanıcı içerik kaydı isterse tarih, formül ve açılışı `log.md` dosyasına ekle. Yayınlanmamış taslağı yayınlanmış gibi kaydetme.

## Türkçe puanlama: örnek ve kapsam

Abdullah Karaman’ın PR #26 üzerindeki testi: sesli söylendiğinde aynı olan iki cümle, yalnızca sayı yazıyla yazıldığı için 17,6 puan ayrışıyordu.

| Açılış | Önce (`d03c56b`) | Sonra |
| --- | ---: | ---: |
| Bu hata bana 5000 dolara mal oldu. | 47,6 | 84,4 |
| Bu hata bana beş bin dolara mal oldu. | 30,0 | 84,4 |
| This mistake cost me 5000 dollars. | 84,4 | 84,4 |
| This mistake cost me five thousand dollars. | 84,4 | 84,4 |

Yükselişin iki nedeni var: sayı artık tanınıyor; ayrıca önceden hiç görülmeyen “hata”, “mal oldu”, “dolar” ve “bana” sözcükleri, İngilizce karşılıklarıyla aynı kurallara giriyor. Ağırlıklar ve eşikler değişmedi.

Kapsam (`hookscore_tr.py`):

- Rakam ve yazıyla sayılar (“5.000”, “5 bin”, “iki buçuk milyon”, “yüzde elli”) ile TL/₺, dolar, euro, sterlin. Konuşma uzunluğu söylendiği gibi sayılır.
- Bağlama bağlı sözcükler: “yüz”, “bin”, “altı”, “yedi”, “yarım” yalnızca sayılabilir bir sözcük veya sayı yanındaysa sayıdır.
- Türkçe karakterler, sık kullanılan risk ifadeleri, zayıf girişler, selamlama/video ön sözü, sen/siz hitabı, birinci tekil/çoğul ve cümle başı veya sonu emir kipi.

Sınırlar:

- Sözcük listesi sınırlıdır; listede olmayan ifade veya fiil çekimi kaçabilir.
- Türkçe karaktersiz yazım (“bes bin”) desteklenmez.
- Tek başına “bir” sayı sayılmaz (İngilizcedeki “one” gibi): “1 dakikada” ile “bir dakikada” farklı puanlanabilir.
- İngilizcedeki `$` için “fiyat” ek işareti Türkçede verilmez; böylece “$5000” ve “5000 dolar” aynı kalır.
- Dil otomatik algılanır; kısa satırlarda yanılabilir, `--lang tr` kullan.
- `beats.py`, `swipe.py` ve `humanize.py` bu değişikliğin dışındadır.
- Windows’ta metni pipe ile veriyorsan `python -X utf8` kullan.

Testler (depo kökünde): `python3 -m unittest discover -s tests -v`
