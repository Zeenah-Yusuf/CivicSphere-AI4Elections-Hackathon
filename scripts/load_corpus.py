"""Load the approved FAQ corpus (8 entries x 5 languages) plus paraphrase variants and decoys.
English answers are drafted from INEC public documents (see PROC/CVR). Non-English text is a DRAFT pending native review."""
import asyncio

from sqlalchemy import text

from app.dependencies.database import SessionLocal, engine
from app.models import CorpusDoc
from scripts.corpus_extra import DECOYS, VARIANTS

PROC = "INEC, 2023 General Election Voting Procedures (inecnigeria.org). Based on the 2023 procedure; confirm for the 2027 election."
CVR = "INEC Continuous Voter Registration portal (cvr.inecnigeria.org), accessed 2026-11-27."

E = [
 ("CS-001", "registration", CVR, {
  "en": ("How do I check if I am registered to vote and find my polling unit?",
         "Use INEC's official Continuous Voter Registration portal at cvr.inecnigeria.org. There you can check your voter status and use the polling unit locator to see where your polling unit is."),
  "pcm": ("How I fit check say I don register and find where my polling unit dey?",
          "Use INEC official Continuous Voter Registration portal: cvr.inecnigeria.org. Na there you go fit check your voter status and use the polling unit locator find where your polling unit dey."),
  "ha": ("Ta yaya zan duba ko na yi rajistar zabe kuma in gano rumfar zabe ta?",
         "Yi amfani da shafin hukumar INEC na Continuous Voter Registration a cvr.inecnigeria.org. A can za ka iya duba matsayinka na mai zabe kuma ka yi amfani da na'urar gano rumfar zabe don ganin inda rumfar zabenka take."),
  "yo": ("Báwo ni mo ṣe lè mọ̀ bóyá mo ti forúkọ sílẹ̀ láti dìbò kí n sì rí ibùdó ìdìbò mi?",
         "Lo ojú òpó Continuous Voter Registration ti INEC ní cvr.inecnigeria.org. Níbẹ̀ ni o ti lè ṣàyẹ̀wò ipò olùdìbò rẹ kí o sì lo olùwárí ibùdó ìdìbò láti mọ ibi tí ibùdó ìdìbò rẹ wà."),
  "ig": ("Kedu ka m ga-esi lelee ma edebara m aha dị ka onye na-atụ vootu, ma chọta ebe m na-atụ vootu?",
         "Jiri weebụsaịtị INEC nke Continuous Voter Registration na cvr.inecnigeria.org. N'ebe ahụ ị nwere ike lelee ọnọdụ gị dị ka onye na-atụ vootu ma jiri ngwa ọchụchọ ebe a na-atụ vootu chọta ebe ị ga-atụ vootu."),
 }),
 ("CS-002", "voting", PROC, {
  "en": ("Where can I vote?", "You vote in the polling unit where your name is enlisted in the Register of Voters."),
  "pcm": ("Where I fit vote?", "You go vote for the polling unit where dem write your name for Register of Voters."),
  "ha": ("A ina zan iya yin zabe?", "Za ka yi zabe a rumfar zaben da aka rubuta sunanka a rajistar masu zabe."),
  "yo": ("Ibo ni mo ti lè dìbò?", "Ibùdó ìdìbò tí orúkọ rẹ wà nínú Ìwé Ìforúkọsílẹ̀ Àwọn Olùdìbò ni wàá ti dìbò."),
  "ig": ("Ebee ka m nwere ike itụ vootu?", "Ị ga-atụ vootu n'ebe a na-atụ vootu ebe e dere aha gị n'ime Akwụkwọ Ndebanye Aha Ndị Na-atụ Vootu."),
 }),
 ("CS-003", "eligibility", PROC, {
  "en": ("What do I need to be allowed to vote?",
         "To vote you must be a Nigerian aged 18 or above, a registered voter, in possession of your Permanent Voter's Card (PVC), and appear in person at your polling unit. No PVC, no voting."),
  "pcm": ("Wetin I need make I fit vote?",
          "To vote, you must be Nigerian wey don reach 18 years or more, you don register, you get your Permanent Voter's Card (PVC), and you must show face for your polling unit. No PVC, no voting."),
  "ha": ("Me nake bukata domin a ba ni damar yin zabe?",
         "Don yin zabe dole ne ka zama Ba'Nijeriye mai shekara 18 ko fiye, ka yi rajista, kana da Katin Zabe na dindindin (PVC), kuma ka bayyana da kanka a rumfar zabenka. Ba PVC, ba zabe."),
  "yo": ("Kí ni mo nílò kí wọ́n tó jẹ́ kí n dìbò?",
         "Láti dìbò, o gbọ́dọ̀ jẹ́ ọmọ Nàìjíríà tó pé ọmọ ọdún méjìdínlógún tàbí jù bẹ́ẹ̀ lọ, o gbọ́dọ̀ ti forúkọ sílẹ̀, o gbọ́dọ̀ ní Káàdì Olùdìbò Pípẹ́ (PVC), kí o sì wá ní ara rẹ sí ibùdó ìdìbò rẹ. Kò sí PVC, kò sí ìdìbò."),
  "ig": ("Gịnị ka m chọrọ ka e kwe m tụọ vootu?",
         "Ka ị tụọ vootu, ị ga-abụrịrị onye Naịjirịa dị afọ 18 ma ọ bụ karịa, edebanyela aha gị, nwee Kaadị Onye Na-atụ Vootu (PVC), ma bịa n'onwe gị n'ebe ị na-atụ vootu. Enweghị PVC, enweghị ntụ vootu."),
 }),
 ("CS-004", "accreditation", PROC, {
  "en": ("What is BVAS and how will I be accredited?",
         "BVAS is the Bimodal Voter Accreditation System, an electronic device that uses your fingerprint or your face to confirm you are the owner of the PVC and that your name is on the register at that polling unit. After accreditation an official ticks your name, applies indelible ink to your finger and gives you a ballot paper."),
  "pcm": ("Wetin be BVAS and how dem go take accredit me?",
          "BVAS na Bimodal Voter Accreditation System, one machine wey de use your fingerprint or your face confirm say you be the owner of the PVC and say your name dey the register for that polling unit. After dem accredit you, official go tick your name, put indelible ink for your finger and give you ballot paper."),
  "ha": ("Menene BVAS kuma yaya za a tantance ni?",
         "BVAS na'urar tantance masu zabe ce ta lantarki wadda ke amfani da yatsan hannunka ko fuskarka don tabbatar da kai ne mai PVC kuma sunanka yana cikin rajista a wannan rumfar zabe. Bayan tantancewa, jami'i zai yi alama a sunanka, ya shafa tawada a yatsanka, ya ba ka takardar zabe."),
  "yo": ("Kí ni BVAS, báwo ni wọ́n sì ṣe máa yẹ̀ mí wò?",
         "BVAS jẹ́ ẹ̀rọ ìgbàlódé tó ń lo ìka ọwọ́ tàbí ojú rẹ láti jẹ́rìí sí pé ìwọ ni olóni PVC àti pé orúkọ rẹ wà nínú ìwé orúkọ ní ibùdó ìdìbò náà. Lẹ́yìn ìyẹ̀wò, òṣìṣẹ́ yóò fi àmì sí orúkọ rẹ, yóò fi tàǹtí tí kì í parẹ́ kan ìka rẹ, yóò sì fún ọ ní bébà ìdìbò."),
  "ig": ("Gịnị bụ BVAS, olee otú a ga-esi nyochaa m?",
         "BVAS bụ ngwa eletrọnịkị nke na-eji mkpịsị aka gị ma ọ bụ ihu gị gosi na ọ bụ gị bụ onye nwe PVC, na aha gị dị n'akwụkwọ ndebanye aha n'ebe ahụ a na-atụ vootu. Mgbe e nyochachara gị, onye ọrụ ga-akaa aha gị akara, tinye ink na mkpịsị aka gị, nye gị akwụkwọ ntụ vootu."),
 }),
 ("CS-005", "accreditation", PROC, {
  "en": ("What if the BVAS cannot read my fingerprint?",
         "If the BVAS does not recognise your fingerprint, its facial recognition is used to verify you. If it fails to recognise both your fingerprint and your face, you will not be allowed to vote."),
  "pcm": ("Wetin go happen if BVAS no fit read my fingerprint?",
          "If BVAS no recognise your fingerprint, dem go use the face recognition take verify you. If e fail to recognise both your fingerprint and your face, dem no go allow you vote."),
  "ha": ("Idan BVAS ta kasa karanta yatsana fa?",
         "Idan BVAS ba ta gane yatsanka ba, za a yi amfani da tantance fuska don tabbatar da kai. Idan ta kasa gane yatsanka da fuskarka duka, ba za a bar ka ka yi zabe ba."),
  "yo": ("Kí ló máa ṣẹlẹ̀ tí BVAS kò bá lè kà ìka ọwọ́ mi?",
         "Tí BVAS kò bá dá ìka ọwọ́ rẹ mọ̀, wọn yóò lo ìdámọ̀ ojú láti jẹ́rìí rẹ. Tí kò bá lè dá ìka ọwọ́ àti ojú rẹ méjèèjì mọ̀, wọn kò ní jẹ́ kí o dìbò."),
  "ig": ("Gịnị ga-eme ma BVAS enweghị ike ịgụ mkpịsị aka m?",
         "Ọ bụrụ na BVAS amaghị mkpịsị aka gị, a ga-eji ngwa njirimara ihu nyochaa gị. Ọ bụrụ na ọ amaghị mkpịsị aka gị na ihu gị abụọ, a gaghị ekwe gị ka ị tụọ vootu."),
 }),
 ("CS-006", "voting", PROC, {
  "en": ("How do I cast my vote?",
         "After accreditation, go to the voting cubicle and mark your choice on the ballot paper in secret. Take care that the ink does not smear other parts of the ballot paper, fold it vertically, and drop it into the ballot box in full view of everyone present. You are not allowed to photograph your ballot paper."),
  "pcm": ("How I go take cast my vote?",
          "After dem accredit you, go the voting cubicle mark your choice for ballot paper for secret. Make sure say the ink no smear other part of the ballot paper, fold am vertically, then drop am inside the ballot box where everybody wey dey there fit see. You no dey allowed to snap photo of your ballot paper."),
  "ha": ("Yaya zan kada kuri'a ta?",
         "Bayan tantancewa, shiga rumfar kada kuri'a ka yi alama a zabinka a kan takardar zabe a asirce. Ka tabbata tawadar ba ta shafi sauran sassan takardar ba, ka nade ta a tsaye, ka jefa ta cikin akwatin zabe a gaban kowa. Ba a yarda ka ɗauki hoton takardar zabe ba."),
  "yo": ("Báwo ni mo ṣe máa dìbò?",
         "Lẹ́yìn ìyẹ̀wò, lọ sí inú àgọ́ ìdìbò kí o sì fi àmì sí ẹni tí o yàn lórí bébà ìdìbò ní ìkọ̀kọ̀. Rí i dájú pé tàǹtí kò kan àwọn apá mìíràn lára bébà náà, ká a ní ìdúró, kí o sì jù ú sínú àpótí ìdìbò lójú gbogbo ènìyàn tó wà níbẹ̀. A kò gbà láàyè láti yá fọ́tò bébà ìdìbò."),
  "ig": ("Kedu ka m ga-esi tụọ vootu m?",
         "Mgbe e nyochachara gị, gaa n'ime ụlọ ntụ vootu ma maa akara n'ihe i họọrọ na akwụkwọ ntụ vootu n'ezoghị ọnụ. Hụ na ink adịghị ete n'akụkụ ndị ọzọ nke akwụkwọ ahụ, kpụkọta ya n'ụzọ ogologo, tụbà ya n'ime igbe ntụ vootu n'anya mmadụ niile nọ ebe ahụ. A naghị ekwe ka ị se foto akwụkwọ ntụ vootu."),
 }),
 ("CS-007", "registration", CVR, {
  "en": ("How do I transfer to another polling unit or replace a lost PVC?",
         "Registered voters can update their information, transfer their registration to another polling unit, or replace a damaged or lost PVC through INEC's Continuous Voter Registration portal at cvr.inecnigeria.org. Whether these services are open depends on INEC's current registration schedule, so check INEC's announcements."),
  "pcm": ("How I go take move go another polling unit or replace PVC wey I don lose?",
          "Registered voters fit update their information, transfer their registration go another polling unit, or replace PVC wey spoil or wey dem lose, through INEC Continuous Voter Registration portal: cvr.inecnigeria.org. Whether these services dey open depend on INEC current registration schedule, so check INEC announcements."),
  "ha": ("Yaya zan koma wata rumfar zabe ko in maye PVC da na rasa?",
         "Masu rajista na iya sabunta bayanansu, canja rajistarsu zuwa wata rumfar zabe, ko maye PVC da ya lalace ko ya ɓace ta shafin INEC na Continuous Voter Registration a cvr.inecnigeria.org. Ko ana wannan hidima a yanzu ya dogara da jadawalin rajista na INEC, don haka duba sanarwar INEC."),
  "yo": ("Báwo ni mo ṣe lè gbé ìforúkọsílẹ̀ mi lọ sí ibùdó ìdìbò mìíràn tàbí rọ́pò PVC tí mo pàdánù?",
         "Àwọn olùdìbò tó ti forúkọ sílẹ̀ lè ṣe àtúnṣe ìwífún wọn, gbé ìforúkọsílẹ̀ wọn lọ sí ibùdó ìdìbò mìíràn, tàbí rọ́pò PVC tó bàjẹ́ tàbí tó sọnù nípasẹ̀ ojú òpó Continuous Voter Registration ti INEC ní cvr.inecnigeria.org. Bóyá àwọn iṣẹ́ yìí wà ní ṣíṣí lọ́wọ́lọ́wọ́ dá lórí ètò ìforúkọsílẹ̀ INEC tó wà nísinsìnyí, nítorí náà ṣàyẹ̀wò àwọn ìkéde INEC."),
  "ig": ("Kedu ka m ga-esi gbanyụọ aha m na ebe ọzọ a na-atụ vootu ma ọ bụ dochie PVC m furu efu?",
         "Ndị edebanyela aha nwere ike imelite ozi ha, ibufe ndebanye aha ha gaa n'ebe ọzọ a na-atụ vootu, ma ọ bụ dochie PVC mebiri emebi ma ọ bụ furu efu site na weebụsaịtị Continuous Voter Registration nke INEC na cvr.inecnigeria.org. Ma ọrụ ndị a meghere ugbu a dabere na nhazi ndebanye aha INEC dị ugbu a, ya mere lelee ọkwa INEC."),
 }),
 ("CS-008", "results", PROC, {
  "en": ("Where can I see election results?",
         "INEC provides an online results viewing portal called IReV (www.inecelectionsresults.ng) where polling unit results can be viewed. Results are collated at various levels and then announced by INEC."),
  "pcm": ("Where I fit see election results?",
          "INEC get online results viewing portal wey dem call IReV (www.inecelectionsresults.ng) where you fit see polling unit results. Dem de collate results for different levels before INEC announce am."),
  "ha": ("A ina zan ga sakamakon zabe?",
         "INEC tana da shafin kallon sakamako na yanar gizo mai suna IReV (www.inecelectionsresults.ng) inda ake iya ganin sakamakon rumfunan zabe. Ana tattara sakamako a matakai daban-daban kafin INEC ta sanar."),
  "yo": ("Níbo ni mo ti lè wo èsì ìdìbò?",
         "INEC ní ojú òpó orí íńtánẹ́ẹ̀tì fún wíwo èsì tí a ń pè ní IReV (www.inecelectionsresults.ng) níbi tí a ti lè wo èsì ibùdó ìdìbò. A máa ń kó èsì jọ ní oríṣiríṣi ìpele kí INEC tó kéde rẹ̀."),
  "ig": ("Ebee ka m ga-ahụ nsonaazụ ntụ vootu?",
         "INEC nwere weebụsaịtị ọ na-egosi nsonaazụ a na-akpọ IReV (www.inecelectionsresults.ng) ebe a pụrụ ịhụ nsonaazụ ebe a na-atụ vootu. A na-achịkọta nsonaazụ n'ọkwa dị iche iche tupu INEC ekwupụta ya."),
 }),
]


async def main():
    rows = []
    for faq_id, topic, src, langs in E:
        for lang, (q, a) in langs.items():
            rows.append(dict(faq_id=faq_id, topic=topic, language=lang, question=q, answer=a, source=src,
                             source_date="2026-11-27", review_status="approved" if lang == "en" else "draft_needs_review"))
    for faq_id, items in VARIANTS.items():
        for n, (lang, q) in enumerate(items, 1):
            rows.append(dict(faq_id=f"{faq_id}#v{n}", topic="variant", language=lang, question=q, answer=None,
                             source=None, source_date=None, review_status="variant"))
    for i, (lang, q) in enumerate(DECOYS, 1):
        rows.append(dict(faq_id=f"OOS-{i:03d}", topic="out_of_scope", language=lang, question=q, answer=None,
                         source=None, source_date=None, review_status="decoy"))
    async with SessionLocal() as s:
        await s.execute(text("TRUNCATE corpus_docs RESTART IDENTITY"))
        await s.execute(CorpusDoc.__table__.insert(), rows)
        await s.commit()
    print(f"Loaded {len(rows)} corpus rows.")
    await engine.dispose()


asyncio.run(main())
