"""Applies the native speakers' reviewed CS-109 text (2027 election dates) and marks it approved.
Run from the backend folder:  python -m scripts.approve_cs109   then   python -m scripts.embed_all"""
import asyncio

from sqlalchemy import update

from app.dependencies.database import SessionLocal, engine
from app.models import CorpusDoc

T = {
    "ha": ("Yaushe za a gudanar da babban zaɓen shekarar 2027?",
           "Hukumar INEC ta sanya ranar Asabar, 16 ga Janairu, 2027, domin zaɓen Shugaban Ƙasa da na Majalisar Dokoki ta Ƙasa. "
           "Sannan za a gudanar da zaɓen Gwamnoni da na Majalisun Dokokin Jihohi ranar Asabar, 6 ga Fabrairu, 2027. "
           "Duba shafin yanar gizon INEC don samun labarin duk wani sauyi."),
    "yo": ("Ìgbà wo ni ìdìbò gbogbogbòò ọdún 2027 yóò wáyé?",
           "INEC ti yan ọjọ́ Àbámẹ́ta, ọjọ́ kẹrìndínlógún oṣù Kínní ọdún 2027 fún ìdìbò Ààrẹ àti ti Àpéjọ Orílẹ̀-èdè. "
           "Bákan náà, ọjọ́ Àbámẹ́ta, ọjọ́ kẹfà oṣù Kejì ọdún 2027 ni a ó ṣe ìdìbò Gómìnà àti ti àwọn Ilé Ìgbìmọ̀ Aṣòfin Ìpínlẹ̀. "
           "Ṣàyẹ̀wò ojú òpó wẹ́ẹ̀bù INEC fún ìròyìn nípa àyípadà èyíkéyìí."),
    "ig": ("Kedu mgbe a ga-eme ntuli aka izugbe nke afọ 2027?",
           "INEC edobela Satọdee, ụbọchị iri na isii n'ọnwa Jenụwarị afọ 2027 maka ntuli aka Onye isi ala na nke ndị omeiwu mba. "
           "A ga-eme ntuli aka Gọvanọ na nke ndị omeiwu steeti na Satọdee, ụbọchị isii n'ọnwa Febụwarị afọ 2027. "
           "Gaa na weebụsaịtị INEC ka ị mata ma e nwere mgbanwe ọ bụla."),
    "pcm": ("When dem go hold the 2027 general elections?",
            "INEC don fix Saturday, 16 January 2027, for the Presidential and National Assembly elections. "
            "Dem go hold the Governorship and State Houses of Assembly elections on Saturday, 6 February 2027. "
            "Check INEC website in case dem make any change."),
}


async def main():
    async with SessionLocal() as s:
        for lang, (q, a) in T.items():
            n = (await s.execute(update(CorpusDoc).where(CorpusDoc.faq_id == "CS-109", CorpusDoc.language == lang)
                                 .values(question=q, answer=a, review_status="approved"))).rowcount
            print(f"CS-109 {lang}: {'approved' if n == 1 else 'NOT FOUND'}")
        await s.commit()
    await engine.dispose()
    print("Next: python -m scripts.embed_all   (run it on the VM if your internet drops), then restart the server")


asyncio.run(main())
