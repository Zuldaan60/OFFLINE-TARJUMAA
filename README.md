# Tarjumaa Mujahid

Tarjumaa Mujahid waa app desktop Windows ah oo loogu talagalay tarjumaad maxalli ah.

## Yoolka
- Windows 10 iyo Windows 11, 64-bit.
- Somali ilaa English iyo English ilaa Somali.
- English ilaa Arabic iyo Arabic ilaa English.
- Somali ilaa Arabic iyo Arabic ilaa Somali, iyadoo loo marayo English. Jihadan waa tijaabo, mana laha qiimeyn toos ah oo la xaqiijiyey.
- Installer buuxa oo wata app-ka, model-ka iyo runtime-ka.
- Internet looma baahna marka Setup la rakibayo ama app-ka la isticmaalayo.
- Qoraalka isticmaalaha laguma diro server.
- Interface fudud oo si dhaqso ah loo fahmi karo.

## Xaaladda horumarinta
Mashruucu weli waa prototype. UI-ga PySide6 iyo matoorka TranslatePsy waa la isku xiray, balse wali lama xaqiijin in installer nadiif ah lagu rakibo Windows aan internet lahayn, ama in xawaaraha iyo isticmaalka RAM-ku ku habboon yihiin kombiyuutarro kala duwan.

## Model-ka
TranslatePsy-AfriSLM-0.8B waxaa loo tababaray English iyo 19 luqadood oo Afrikaan ah, oo Soomaaligu ku jiro. Model card-ku wuxuu sidoo kale soo bandhigayaa cabbirro Arabic-English iyo English-Arabic, balse Carabigu kuma jiro liiska 19-ka luqadood ee bartilmaameedka ugu weyn. Sidaas darteed Somali-Arabic wuxuu adeegsanayaa laba tallaabo oo English dhex-dhexaad ka yahay, tayadiisana waa in lagu tijaabiyaa dad Soomaali iyo Carabi ku hadla.

- Model: https://huggingface.co/qvac/TranslatePsy-AfriSLM-0.8B
- GGUF Q4: https://huggingface.co/qvac/TranslatePsy-AfriSLM-0.8B-Q4-GGUF
- Model weights: Apache 2.0.
- Synthetic training dataset: CC-BY-NC 4.0. Dataset-ka iyo model weights-ku waa laba shay oo rukhsado kala duwan leh.

## Rakibid
Nooc rasmi ah oo la tijaabiyey weli lama sii deyn. RAKIB.bat waa qalab horumarineed, mana aha rakibe offline ah. Ujeeddada sii-deynta waa hal Setup.exe oo wata dhammaan faylasha loo baahan yahay.

## Shuruudaha tayada
Tayada tarjumaadda, RAM-ka ugu yar, xawaaraha iyo cabbirka installer-ka lama sheegi doono ilaa tijaabooyin dhab ah la sameeyo. Tarjumaadaha caafimaadka, sharciga, degdegga iyo arrimaha kale ee saamaynta sare leh waxay u baahan yihiin hubin bini'aadam oo aqoon u leh luqadaha.

## Dukumentiyada
- [Qorshaha mashruuca](docs/TARJUMAA_MUJAHID_PLAN.md)
- [Baaritaanka rakibidda offline-ka](docs/OFFLINE_INSTALL_AUDIT.md)
- [Xulashada model-yada iyo rukhsadaha](docs/MODEL_SELECTION.md)
