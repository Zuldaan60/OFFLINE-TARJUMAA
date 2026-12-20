# Xulashada model-yada

## Model A: Somali iyo English
TranslatePsy-AfriSLM-0.8B waa musharrax ku habboon Somali-English. Model-ka waxaa loo sameeyay English iyo 19 luqadood oo Afrikaan ah, oo Af-Soomaaligu ku jiro. QVAC wuxuu bixiyaa GGUF Q4 iyo Q8 si loogu adeegsado llama.cpp. Q4 wuxuu leeyahay cabbir la soo sheegay oo ku dhow 0.7 GB. Tani waxay ka dhigaysaa musharrax ka fudud full-precision weights.

- Model: https://huggingface.co/qvac/TranslatePsy-AfriSLM-0.8B-Q4-GGUF
- License: Apache 2.0 sida ku qoran model card-ka.
- Waxa aan weli la xaqiijin: xawaaraha iyo RAM-ka app-ka Windows marka model-ka la dhex geliyo.
- Tijaabada loo baahan yahay: Somali -> English iyo English -> Somali, jumlado maalinle ah iyo qoraallo dhaadheer.

## Model B: Somali iyo Carabi
TranslatePsy-AfriSLM kuma jiro Carabi. Looma adeegsan doono inuu daboolayo Somali-Arabic.

NLLB-200 distilled 600M wuxuu leeyahay taageero luqado badan oo ay ku jiraan Somali iyo Arabic, balse model card-ku wuxuu xambaarsan yahay rukhsad CC-BY-NC-4.0. Rukhsaddan waxay xaddidaysaa dib-u-qaybin ama adeegsi ganacsi. Sidaas darteed looma dhex gelin doono installer dadweyne ama ganacsi ilaa rukhsaddu si cad u oggolaato.

- Model: https://huggingface.co/facebook/nllb-200-distilled-600M
- Xaalad: musharrax tijaabo oo keliya, ma aha doorasho kama dambays ah.
- Shuruud: hel model kale oo Somali iyo Arabic taageera, rukhsaddiisuna oggolaanayso dib-u-qaybin.

## Go'aanka hadda
Ha isku darin labada luqadood hal model oo aan taageerin. Somali-English iyo Somali-Arabic waa laba waddo oo kala gaar ah. App-ku waa inuu si cad u muujiyaa luqadaha model kasta taageero, mana samaynayo tarjumaad been-abuur ah ama marin-dhexaad aan la tijaabin.

## Tijaabada tayada
- Ugu yaraan 300 jumladood Somali-English labada jiho.
- Ugu yaraan 300 jumladood Somali-Arabic labada jiho marka model ku habboon la helo.
- Qiimeyn bini'aadam oo eegta macnaha, naxwaha, dabiicinnimada iyo ereyada.
- Cabir RAM-ka ugu sarreeya, CPU, waqtiga tarjumaadda iyo booska disk-ga.
