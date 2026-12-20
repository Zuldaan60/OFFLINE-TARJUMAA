# Audit: Offline Installation and Runtime

## Waxa la arkay
- README-ga main branch wuxuu sheegayaa in model-ku ku jiro Setup.exe.
- OFFLINE_TARJUMAA.iss wuxuu baakadeeyaa dist\OFFLINE_TARJUMAA, balse ma xaqiijinayo in model weights iyo runtime-ku ku jiraan dist.
- RAKIB.bat wuxuu ku tiirsan yahay Python 3.11, pip iyo internet. Sidaas darteed ma aha installer offline ah.
- requirements.txt wuxuu ku xiran yahay PySide6, Transformers iyo PyTorch. Kuwaas iyo dependencies-kooda waa in lagu sii diyaariyaa build-ka, laguna dhex daraa installer-ka.
- README-gu wuxuu tilmaamayaa TranslatePsy-AfriSLM-0.8B. Taageerada Somali-English waa in la cabbiraa. Somali-Arabic hadda waxa lagu sheegay in English dhex-dhexaad laga dhigo, taasina waxay u baahan tahay tijaabo gaar ah.
- README-gu wuxuu sheegayaa 8 GB RAM oo lagu talinayo. Tani weli ma aha shuruud la xaqiijiyey oo tijaabooyin rasmi ahi taageereen.

## Waxyaabaha aan la xaqiijin
- In model weights oo dhammaystiran ay ku jiraan build artifacts.
- In app-ku furmayo kombiyuutar aan Python lahayn.
- In Setup.exe lagu rakibi karo Windows 10/11 iyadoo internet-ku dansan yahay.
- RAM-ka ugu yar iyo xawaaraha CPU ee loo baahan yahay.
- Tayada Somali-Arabic iyo Arabic-English ee qoraalka maalinlaha ah.

## Tallaabooyinka xiga
1. Akhri dhammaan source-ka ku jira tarjumaa/.
2. Hubi model loader-ka, download paths-ka iyo cache paths-ka.
3. Ka saar download-at-install iyo pip install runtime.
4. Samee build pipeline ku dara model-ka, tokenizer-ka, libraries-ka iyo VC/runtime dependencies.
5. Tijaabi setup-ka offline VM ama Windows PC nadiif ah.
6. Samee dataset tijaabo ah oo Somali-English iyo Somali-Arabic ah, kuna qor natiijooyinka.
