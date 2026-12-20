# Tarjumaa Mujahid

Tarjumaa Mujahid waa app desktop Windows ah oo loo dhisayo tarjumaad offline ah.

## Yoolka
- Windows 10 iyo Windows 11, 64-bit.
- Somali <-> English.
- Somali <-> Arabic, marka model tayo leh oo rukhsaddiisu oggolaanayso qaybinta la xaqiijiyo.
- Installer buuxa oo wata app-ka, model-yada iyo runtime-ka.
- Internet looma baahna marka Setup la rakibayo ama app-ka la isticmaalayo.
- Qoraalka isticmaalaha laguma diro server.
- Interface fudud oo si dhaqso ah loo fahmi karo.

## Xaaladda horumarinta
Mashruucu weli waa prototype. Koodhka hadda jira wuxuu leeyahay UI PySide6 iyo tijaabo model TranslatePsy-AfriSLM. Lama xaqiijin weli in installer nadiif ah lagu rakibo Windows aan internet lahayn, ama in Somali-Arabic si tayo leh u shaqayso.

TranslatePsy-AfriSLM wuxuu taageeraa English iyo 19 luqadood oo Afrikaan ah oo Soomaaligu ku jiro. Carabi kuma jiro. Sidaas darteed waxaa loo adeegsan karaa oo keliya musharrax Somali-English, mana daboolayo Somali-Arabic.

## Rakibid
Nooc rasmi ah oo la tijaabiyey weli lama sii deyn. Ha u qaadan RAKIB.bat inuu yahay rakibe offline ah. Faylkaas waxaa loogu talagalay diyaarinta deegaanka horumarinta, wuxuuna u baahan yahay internet si uu u soo dejiyo Python packages.

Ujeeddada sii-deynta waa hal Setup.exe oo ka kooban dhammaan waxyaabaha app-ku u baahan yahay. Setup-kaas ayaa lagu tijaabin doonaa PC Windows ah oo internet-ka laga jaray.

## Dukumentiyada
- [Qorshaha mashruuca](docs/TARJUMAA_MUJAHID_PLAN.md)
- [Baaritaanka rakibidda offline-ka](docs/OFFLINE_INSTALL_AUDIT.md)
- [Xulashada model-yada iyo rukhsadaha](docs/MODEL_SELECTION.md)

## Shuruudaha tayada
Tayada tarjumaadda, RAM-ka ugu yar, xawaaraha iyo cabbirka installer-ka lama sheegi doono ilaa tijaabooyin dhab ah la sameeyo.

## Model-ka Somali-English
- TranslatePsy-AfriSLM: https://huggingface.co/qvac/TranslatePsy-AfriSLM-0.8B
- QVAC model family: https://qvac.tether.io/models/translatepsy
- Model weights: Apache 2.0 sida ku cad model card-ka.
- Xogta tababarka synthetic-ka waxay leedahay rukhsad ka duwan model weights-ka.

