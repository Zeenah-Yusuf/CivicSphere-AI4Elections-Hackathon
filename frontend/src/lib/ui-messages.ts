// Additional labels stay separate so the native-speaker-reviewed dictionary remains byte-for-byte unchanged.
import { translate, type Lang, type MessageKey } from "./i18n";

const additionalEn = {
  demoTitle: "Demo",
  demoNotice: "Simulated data. Every action below uses the live CivicSphere NG service and creates or updates real demo records.",
  demoUnit: "1. Choose the place to vote",
  demoPickUnit: "Choose SIM-00001",
  demoRumour: "2. Send a rumour",
  demoRumourText: "I heard voting is cancelled here. This is a hackathon demonstration, not a verified message.",
  demoReport: "3. Send a report",
  demoReportText: "Hackathon demonstration: a long queue and no shade at this simulated place to vote.",
  demoReview: "4. Review the shared queue",
  demoResolveClaim: "Resolve this rumour",
  demoOutcome: "5. Check the updated notices and receipt",
  demoReviewHint: "Reviewing the rumour clears its verification notice. Marking the report handled is a separate decision.",
  demoQueueLocked: "Enter your Reviewer key to see items from all modules in one queue.",
  demoWaiting: "Your report is saved on this device. Its receipt will appear after it is sent.",
  demoRetrySync: "Try sending your saved report again",
  demoRefresh: "Refresh notices and receipt",
  demoClaimResolved: "The service confirms this rumour is resolved.",
  demoAdvisoryCleared: "The service no longer shows a verification notice for this place to vote.",
  demoAdvisoryRemains: "A verification notice is still present. Other open rumours may still need review.",
  demoNotRefreshed: "The decision was saved, but the updated details could not be loaded. Try Refresh.",
  demoReportRejected: "The service did not accept this report. It remains saved on this device.",
  demoLiveOnly: "Connect to the internet to use the live demonstration.",
  demoNoReportItem: "The report is not in this queue yet. Refresh the queue before reviewing it.",
  demoClaimNote: "Hackathon demonstration reviewed. This decision is not an official INEC announcement.",
  noSearchResults: "No matching places. Try a different search.",
  reviewerMessage: "Message from the reviewer",
  readAloud: "Read aloud",
  speechUnavailable: "Spoken reading is not available on this device.",
  updatedOn: "Last updated",
  offlineShell: "You are offline. You can still write and save a report; live answers and updates need internet.",
  deviceStorageError: "We could not read reports saved on this device. Try again before sending a new report.",
  reportStorageFallback: "We could not use this device's report storage. You can still send online. Keep the receipt and delete code before leaving this page; they may not be saved on this device.",
  notFoundTitle: "Page not found",
  notFoundText: "The page you are looking for does not exist or has been moved.",
  goHome: "Go home",
  pageLoadFailedTitle: "This page did not load",
  pageLoadFailedText: "Try again, or go back to Help me.",
  viewPhotos: "View photos",
  photosReviewerWarning: "Photos may show people. Do not download or share them.",
} as const;

// Photo evidence keys, reviewed in all five languages; copied exactly from photo_ui_translations.json.
const photoMessages = {
  "en": {
    "photoAdd": "Add a photo (optional)",
    "photoHint": "Do not photograph faces, ballot papers or anyone's voter card. We remove the location and camera details. Only reviewers can see the photo.",
    "photoLimit": "Up to 3 photos.",
    "photoRemove": "Remove photo",
    "photoAdded": "Photo added",
    "photoFailed": "We could not add that photo. Try another one.",
    "photoTooLarge": "That photo is too large. Try a smaller one.",
    "photoWaiting": "The photo will be sent when you are back online.",
    "photoAlt": "Photo you added",
    "photoDemoNote": "Prototype: please use test photos only."
  },
  "pcm": {
    "photoAdd": "Add picture (if you want)",
    "photoHint": "No snap people face, ballot paper or anybody voter card. We go comot the location and camera details. Na only reviewers fit see the picture.",
    "photoLimit": "You fit add up to 3 pictures.",
    "photoRemove": "Remove picture",
    "photoAdded": "Picture don enter",
    "photoFailed": "We no fit add that picture. Try another one.",
    "photoTooLarge": "That picture too big. Try smaller one.",
    "photoWaiting": "We go send the picture when network come back.",
    "photoAlt": "Picture wey you add",
    "photoDemoNote": "Na prototype: abeg use only test pictures."
  },
  "ha": {
    "photoAdd": "Ƙara hoto (ba dole ba)",
    "photoHint": "Kada ka ɗauki hoton fuskokin mutane, takardun zaɓe ko katin zaɓen kowa. Muna cire bayanan wuri da na kyamara. Masu bita kaɗai ne za su iya ganin hoton.",
    "photoLimit": "Har zuwa hotuna uku.",
    "photoRemove": "Cire hoto",
    "photoAdded": "An ƙara hoto",
    "photoFailed": "Ba mu iya ƙara wannan hoton ba. Gwada wani.",
    "photoTooLarge": "Hoton ya yi girma da yawa. Gwada ƙarami.",
    "photoWaiting": "Za a aika hoton idan intanet ya dawo.",
    "photoAlt": "Hoton da ka ƙara",
    "photoDemoNote": "Samfuri ne: don Allah yi amfani da hotunan gwaji kawai."
  },
  "yo": {
    "photoAdd": "Fi fọ́tò kún un (kò pọn dandan)",
    "photoHint": "Má ṣe ya fọ́tò ojú ènìyàn, bébà ìdìbò tàbí káàdì ìdìbò ẹnikẹ́ni. A máa ń yọ ìwífún ibi tí o wà àti ti kámẹ́rà kúrò. Àwọn olùyẹ̀wò nìkan ló lè rí fọ́tò náà.",
    "photoLimit": "Tó fọ́tò mẹ́ta.",
    "photoRemove": "Yọ fọ́tò kúrò",
    "photoAdded": "A ti fi fọ́tò kún un",
    "photoFailed": "A kò lè fi fọ́tò yẹn kún un. Gbìyànjú òmíràn.",
    "photoTooLarge": "Fọ́tò yẹn ti tóbi jù. Gbìyànjú èyí tó kéré.",
    "photoWaiting": "A ó fi fọ́tò náà ránṣẹ́ nígbà tí ẹ̀rọ ayélujára bá padà.",
    "photoAlt": "Fọ́tò tí o fi kún un",
    "photoDemoNote": "Àpẹẹrẹ ni: jọ̀wọ́ lo fọ́tò àyẹ̀wò nìkan."
  },
  "ig": {
    "photoAdd": "Tinye foto (ọ bụghị iwu)",
    "photoHint": "Esela foto ihu mmadụ, akwụkwọ ntụ vootu ma ọ bụ kaadị ntuli aka onye ọ bụla. Anyị na-ewepụ ozi ebe ị nọ na nke igwefoto. Naanị ndị nyocha nwere ike ịhụ foto ahụ.",
    "photoLimit": "Ruo foto atọ.",
    "photoRemove": "Wepụ foto",
    "photoAdded": "Etinyela foto",
    "photoFailed": "Anyị enweghị ike itinye foto ahụ. Nwaa nke ọzọ.",
    "photoTooLarge": "Foto ahụ buru oke ibu. Nwaa nke dị obere.",
    "photoWaiting": "A ga-eziga foto ahụ mgbe ịntanetị laghachiri.",
    "photoAlt": "Foto i tinyere",
    "photoDemoNote": "Ọ bụ ihe nlereanya: biko jiri naanị foto nnwale."
  }
} as const;


// About, voice consent and report hint keys, reviewed in all five languages; copied exactly from new_ui_translations_reviewed.json.
const reviewedMessages = {
  "en": {
    "aboutTitle": "About this app",
    "aboutWhatTitle": "What this is",
    "aboutWhatText": "A prototype for the #AI4Elections Hackathon. It uses simulated data. It is not an INEC service and is not approved for use in a real election.",
    "aboutAnswersTitle": "How answers work",
    "aboutAnswersText": "Answers come only from approved texts written from INEC sources and checked by our reviewers. We do not use AI to write answers. If we have no approved answer, we say so and point you to INEC.",
    "aboutPeopleTitle": "People decide",
    "aboutPeopleText": "Fact-checkers review rumours. Reviewers review reports and result checks. The app never gives a verdict and never sends reports to the police or security agencies.",
    "aboutPrivacyTitle": "Your privacy",
    "aboutPrivacyText": "We do not ask for your name, phone number or voter ID. Reports are anonymous; your receipt and delete code are saved only on this device. You can delete your report at any time.",
    "aboutVoiceTitle": "Voice",
    "aboutVoiceText": "Your recording is turned into text by YarnGPT, an outside service, or by our own server if YarnGPT is unavailable. We do not keep your recording. If you prefer, type instead.",
    "aboutLanguagesTitle": "Languages",
    "aboutLanguagesText": "Every screen and answer is available in English, Pidgin, Hausa, Yoruba and Igbo, checked by native speakers.",
    "aboutNonpartisanTitle": "Nonpartisan",
    "aboutNonpartisanText": "We do not support any party or candidate, and we never tell you who to vote for.",
    "aboutLimitsTitle": "Limits",
    "aboutLimitsText": "It covers common voting questions only. Answers are based on the 2023 INEC procedures; always confirm with INEC for the next election.",
    "aboutBuiltTitle": "How we built it",
    "aboutBuiltText": "Built by team Nexus SafeSphere. We used AI tools as assistants (Claude for code and documents, Lovable for the first version of this app); our team reviewed, tested and approved every change.",
    "aboutContactTitle": "Contact",
    "aboutContactLink": "Report a problem with this app",
    "moreAboutDesc": "How the app works, your privacy and its limits.",
    "voiceConsentTitle": "Before you use voice",
    "voiceConsentText": "Your voice will be turned into text by YarnGPT, an outside service, or by our own server. We do not keep your recording.",
    "voiceConsentAccept": "OK, use voice",
    "voiceConsentType": "Type instead",
    "voiceSetting": "Voice",
    "voiceSettingHint": "Ask questions by speaking. Turn off to type only.",
    "accessibilityBarrierHint": "Describe the barrier at the venue, for example no ramp or steps only."
  },
  "pcm": {
    "aboutTitle": "About dis app",
    "aboutWhatTitle": "Wetin be this",
    "aboutWhatText": "Na prototype for the #AI4Elections Hackathon. E dey use data wey no be real. E no be INEC service and dem never approve am for real election.",
    "aboutAnswersTitle": "How answer dey work",
    "aboutAnswersText": "Answer dey come only from approved text wey we write from INEC source and our reviewers don check am. We no dey use AI write answer. If we no get approved answer, we go tell you say make you go INEC site.",
    "aboutPeopleTitle": "Na people dey decide",
    "aboutPeopleText": "Fact-checkers dey check rumour. Reviewers dey check report and result. The app no dey give judgement and e no dey send report go police or security people.",
    "aboutPrivacyTitle": "Your privacy",
    "aboutPrivacyText": "We no dey ask your name, phone number or voter ID. Report no get name; your receipt and delete code dey only for dis phone. You fit delete your report anytime.",
    "aboutVoiceTitle": "Voice",
    "aboutVoiceText": "YarnGPT, another company, dey turn your recording to writing, or our own server if YarnGPT no dey work. We no dey keep your recording. If you like, type am instead.",
    "aboutLanguagesTitle": "Languages",
    "aboutLanguagesText": "Every screen and answer dey for English, Pidgin, Hausa, Yoruba and Igbo, and people wey sabi the language don check am.",
    "aboutNonpartisanTitle": "We no dey support any party",
    "aboutNonpartisanText": "We no dey support any party or candidate, and we no go ever tell you who to vote for.",
    "aboutLimitsTitle": "Wetin e no fit do",
    "aboutLimitsText": "Na only common voting question e dey answer. The answer na base on INEC 2023 procedure; always confirm with INEC for the next election.",
    "aboutBuiltTitle": "How we build am",
    "aboutBuiltText": "Na Team Nexus SafeSphere build am. We use AI tools as helper (Claude for code and documents, Lovable for the first version of dis app); our team check, test and approve every change.",
    "aboutContactTitle": "Contact",
    "aboutContactLink": "Report wahala for dis app",
    "moreAboutDesc": "How the app dey work, your privacy and wetin e no fit do.",
    "voiceConsentTitle": "Before you use voice",
    "voiceConsentText": "YarnGPT, another company, or our own server go turn your voice to writing. We no dey keep your recording.",
    "voiceConsentAccept": "OK, make you use voice",
    "voiceConsentType": "Type am",
    "voiceSetting": "Voice",
    "voiceSettingHint": "You fit ask your question by speaking. Off am if na only typing you want.",
    "accessibilityBarrierHint": "Talk the problem for the place, like no ramp or na only steps dey."
  },
  "ha": {
    "aboutTitle": "Game da wannan manhaja",
    "aboutWhatTitle": "Menene wannan",
    "aboutWhatText": "Samfuri ne don Hackathon na #AI4Elections. Yana amfani da bayanan kwaikwayo. Ba sabis na INEC ba ne, kuma ba a amince da amfani da shi a zaɓe na gaske ba.",
    "aboutAnswersTitle": "Yadda amsoshi ke aiki",
    "aboutAnswersText": "Amsoshi suna fitowa ne kawai daga rubuce-rubucen da aka amince da su, waɗanda aka rubuta daga majiyoyin INEC kuma masu bitarmu suka duba. Ba ma amfani da AI wajen rubuta amsoshi. Idan ba mu da amsar da aka amince da ita, za mu faɗa maka kuma mu nuna maka INEC.",
    "aboutPeopleTitle": "Mutane ne ke yanke shawara",
    "aboutPeopleText": "Masu tantance gaskiya suna duba jita-jita. Masu bita suna duba rahotanni da binciken sakamako. Manhajar ba ta yanke hukunci kuma ba ta taɓa tura rahotanni ga 'yan sanda ko jami'an tsaro.",
    "aboutPrivacyTitle": "Sirrinka",
    "aboutPrivacyText": "Ba ma tambayar sunanka, lambar wayarka ko katin zaɓenka. Rahotanni ba su da suna; rasit ɗinka da lambar gogewa ana ajiye su a wannan na'ura kaɗai. Za ka iya goge rahotonka a kowane lokaci.",
    "aboutVoiceTitle": "Murya",
    "aboutVoiceText": "YarnGPT, wani amfani daban, ne ke mayar da rikodin ɗinka zuwa rubutu, ko sabar mu idan YarnGPT ba ya aiki. Ba ma ajiye rikodin ɗinka. Idan kana so, ka rubuta a maimakon haka.",
    "aboutLanguagesTitle": "Harsuna",
    "aboutLanguagesText": "Kowane shafi da amsa suna samuwa a Turanci, Pidgin, Hausa, Yarbanci da Igbo, kuma masu jin harsunan sun duba su.",
    "aboutNonpartisanTitle": "Ba mu goyon bayan kowa",
    "aboutNonpartisanText": "Ba ma goyon bayan kowace jam'iyya ko ɗan takara, kuma ba za mu taɓa gaya maka wanda za ka zaɓa ba.",
    "aboutLimitsTitle": "Iyakoki",
    "aboutLimitsText": "Yana amsa tambayoyin zaɓe na yau da kullum kawai. Amsoshi sun dogara ne kan tsarin INEC na 2023; koyaushe ka tabbatar da INEC game da zaɓe na gaba.",
    "aboutBuiltTitle": "Yadda muka gina shi",
    "aboutBuiltText": "Ƙungiyar Nexus SafeSphere ce ta gina shi da taimakon kayan aikin AI (Claude don code da takardu, Lovable don wannan manhaja), kuma ƙungiyarmu da gwaje-gwaje sun duba shi.",
    "aboutContactTitle": "Tuntuɓe mu",
    "aboutContactLink": "Kai rahoton matsala game da wannan manhaja",
    "moreAboutDesc": "Yadda manhajar ke aiki, sirrinka da iyakokinta.",
    "voiceConsentTitle": "Kafin ka yi amfani da murya",
    "voiceConsentText": "YarnGPT, wani kamfani daban, ko sabar mu ne za su mayar da muryarka zuwa rubutu. Ba ma ajiye rikodin ɗinka.",
    "voiceConsentAccept": "To, yi amfani da murya",
    "voiceConsentType": "Zan rubuta",
    "voiceSetting": "Murya",
    "voiceSettingHint": "Yi tambaya da magana. Kashe shi idan rubutu kaɗai kake so.",
    "accessibilityBarrierHint": "Bayyana matsalar a wurin, misali babu hanyar keken guragu ko matakai kawai."
  },
  "yo": {
    "aboutTitle": "Nípa ìṣàfilọ́lẹ̀ yìí",
    "aboutWhatTitle": "Kí ni èyí",
    "aboutWhatText": "Àpẹẹrẹ ni fún Hackathon #AI4Elections. Ó ń lo dátà àfarawé. Kì í ṣe iṣẹ́ INEC, a kò sì fọwọ́ sí i fún ìdìbò gidi.",
    "aboutAnswersTitle": "Bí ìdáhùn ṣe ń ṣiṣẹ́",
    "aboutAnswersText": "Ìdáhùn ń wá láti inú àwọn ọ̀rọ̀ tí a fọwọ́ sí nìkan, tí a kọ láti orísun INEC tí àwọn olùyẹ̀wò wa sì ti yẹ̀ wò. A kì í lo AI láti kọ ìdáhùn. Tí a kò bá ní ìdáhùn tí a fọwọ́ sí, a ó sọ fún ọ, a ó sì tọ́ka sí INEC.",
    "aboutPeopleTitle": "Ènìyàn ló ń pinnu",
    "aboutPeopleText": "Àwọn olùṣàyẹ̀wò òtítọ́ ń yẹ àhesọ wò. Àwọn olùyẹ̀wò ń yẹ ìròyìn àti àyẹ̀wò èsì wò. Ìṣàfilọ́lẹ̀ náà kì í dájọ́, kì í sì í fi ìròyìn ránṣẹ́ sí ọlọ́pàá tàbí àwọn agbófinró.",
    "aboutPrivacyTitle": "Àṣírí rẹ",
    "aboutPrivacyText": "A kì í béèrè orúkọ rẹ, nọ́mbà fóònù rẹ tàbí káàdì ìdìbò rẹ. Ìròyìn kò ní orúkọ; ìwé-ẹ̀rí àti kóòdù ìparẹ́ rẹ wà lórí ẹ̀rọ yìí nìkan. O lè pa ìròyìn rẹ rẹ́ nígbàkúùgbà.",
    "aboutVoiceTitle": "Ohùn",
    "aboutVoiceText": "YarnGPT, ilé-iṣẹ́ míràn, ló ń sọ ohùn rẹ di ọ̀rọ̀ kíkọ, tàbí sáfà wa tí YarnGPT kò bá ṣiṣẹ́. A kì í tọ́jú ohùn rẹ. Tí o bá fẹ́, tẹ̀ ẹ́ dípò.",
    "aboutLanguagesTitle": "Àwọn èdè",
    "aboutLanguagesText": "Gbogbo ojú-ìwé àti ìdáhùn wà ní Gẹ̀ẹ́sì, Pidgin, Hausa, Yorùbá àti Igbo, àwọn tí èdè náà jẹ́ tiwọn sì ti yẹ̀ ẹ́ wò.",
    "aboutNonpartisanTitle": "A kò ṣègbè",
    "aboutNonpartisanText": "A kò ṣe àtìlẹ́yìn fún ẹgbẹ́ òṣèlú tàbí olùdíje kankan, a kò sì ní sọ ẹni tí o máa dìbò fún.",
    "aboutLimitsTitle": "Ààlà",
    "aboutLimitsText": "Ó ń dáhùn àwọn ìbéèrè ìdìbò tó wọ́pọ̀ nìkan. Ìdáhùn dá lórí ìlànà INEC ti 2023; máa jẹ́rìí sí i pẹ̀lú INEC fún ìdìbò tó ń bọ̀.",
    "aboutBuiltTitle": "Bí a ṣe kọ́ ọ",
    "aboutBuiltText": "Ẹgbẹ́ Nexus SafeSphere ló kọ́ ọ pẹ̀lú ìrànlọ́wọ́ irinṣẹ́ AI (Claude fún kóòdù àti ìwé, Lovable fún ìṣàfilọ́lẹ̀ yìí), ẹgbẹ́ wa àti àwọn àyẹ̀wò sì ti yẹ̀ ẹ́ wò.",
    "aboutContactTitle": "Kàn sí wa",
    "aboutContactLink": "Fi ìṣòro ìṣàfilọ́lẹ̀ yìí tó wa létí",
    "moreAboutDesc": "Bí ìṣàfilọ́lẹ̀ ṣe ń ṣiṣẹ́, àṣírí rẹ àti ààlà rẹ̀.",
    "voiceConsentTitle": "Kí o tó lo ohùn",
    "voiceConsentText": "YarnGPT, ilé-iṣẹ́ míràn, tàbí sáfà wa ló máa sọ ohùn rẹ di ọ̀rọ̀ kíkọ. A kì í tọ́jú ohùn rẹ.",
    "voiceConsentAccept": "Ó dáa, lo ohùn",
    "voiceConsentType": "Màá tẹ̀ ẹ́",
    "voiceSetting": "Ohùn",
    "voiceSettingHint": "Béèrè ìbéèrè nípa sísọ̀rọ̀. Pa á tí o bá fẹ́ tẹ̀ nìkan.",
    "accessibilityBarrierHint": "Ṣàlàyé ìdènà ní ibẹ̀, fún àpẹẹrẹ kò sí ọ̀nà tí kẹ̀kẹ́ lè gbà tàbí àtẹ̀gùn nìkan ló wà."
  },
  "ig": {
    "aboutTitle": "Gbasara ngwa a",
    "aboutWhatTitle": "Ihe nke a bụ",
    "aboutWhatText": "Ọ bụ ihe nlereanya maka Hackathon #AI4Elections. Ọ na-eji data ime ihe atụ. Ọ bụghị ọrụ INEC, a kwadoghịkwa ya maka ezigbo ntuli aka.",
    "aboutAnswersTitle": "Otu azịza si arụ ọrụ",
    "aboutAnswersText": "Azịza na-esi naanị n'ederede a kwadoro, nke e dere site n'isi mmalite INEC ma ndị nyocha anyị lelere. Anyị anaghị eji AI ede azịza. Ọ bụrụ na anyị enweghị azịza a kwadoro, anyị ga-agwa gị ma duga gị na INEC.",
    "aboutPeopleTitle": "Ọ bụ mmadụ na-ekpebi",
    "aboutPeopleText": "Ndị na-enyocha eziokwu na-enyocha asịrị. Ndị nyocha na-enyocha akụkọ na nsonaazụ. Ngwa a anaghị ekpe ikpe, anaghịkwa ezigara ndị uwe ojii ma ọ bụ ndị nchekwa akụkọ.",
    "aboutPrivacyTitle": "Nzuzo gị",
    "aboutPrivacyText": "Anyị anaghị ajụ aha gị, nọmba ekwentị gị ma ọ bụ kaadị ntuli aka gị. Akụkọ enweghị aha; risiti gị na koodu ihichapụ dị naanị na ngwaọrụ a. Ị nwere ike ihichapụ akụkọ gị mgbe ọ bụla.",
    "aboutVoiceTitle": "Olu",
    "aboutVoiceText": "YarnGPT, ụlọ ọrụ ọzọ, na-atụgharị ndekọ gị ka ọ bụrụ ederede, ma ọ bụ sava anyị ma YarnGPT anaghị arụ ọrụ. Anyị anaghị edebe ndekọ gị. Ọ bụrụ na ịchọrọ, dee kama.",
    "aboutLanguagesTitle": "Asụsụ",
    "aboutLanguagesText": "Ihuenyo na azịza niile dị n'asụsụ Bekee, Pidgin, Hausa, Yoruba na Igbo, ndị asụsụ ahụ bụ nke ha elelekwala ha.",
    "aboutNonpartisanTitle": "Anyị adịghị akwado otu ọ bụla",
    "aboutNonpartisanText": "Anyị anaghị akwado otu ndọrọ ndọrọ ọchịchị ma ọ bụ onye ndoro-ndoro ọ bụla, anyị agaghịkwa agwa gị onye ị ga-atụrụ vootu.",
    "aboutLimitsTitle": "Oke ya",
    "aboutLimitsText": "Ọ na-aza naanị ajụjụ ntuli aka ndị a na-ajụkarị. Azịza dabere na usoro INEC nke 2023; jiri INEC kwado ya mgbe niile maka ntuli aka na-abịa.",
    "aboutBuiltTitle": "Otu anyị si wuo ya",
    "aboutBuiltText": "Otu Nexus SafeSphere wuru ya site n'enyemaka ngwa AI (Claude maka koodu na akwụkwọ, Lovable maka ngwa a), otu anyị na nnwale lelekwara ya.",
    "aboutContactTitle": "Kpọtụrụ anyị",
    "aboutContactLink": "Kọọ nsogbu gbasara ngwa a",
    "moreAboutDesc": "Otu ngwa a si arụ ọrụ, nzuzo gị na oke ya.",
    "voiceConsentTitle": "Tupu i jiri olu",
    "voiceConsentText": "YarnGPT, ụlọ ọrụ ọzọ, ma ọ bụ sava anyị ga-atụgharị olu gị ka ọ bụrụ ederede. Anyị anaghị edebe ndekọ gị.",
    "voiceConsentAccept": "Ọ dị mma, jiri olu",
    "voiceConsentType": "Aga m ede",
    "voiceSetting": "Olu",
    "voiceSettingHint": "Jụọ ajụjụ site n'ikwu okwu. Gbanyụọ ya ma ọ bụrụ na ịchọrọ naanị ide.",
    "accessibilityBarrierHint": "Kọwaa ihe mgbochi dị n'ebe ahụ, dịka enweghị ụzọ ịgba wiilchea ma ọ bụ naanị steepụ."
  }
} as const;

const deviceReceiptMessages = {
  en: { removeFromDevice: "Remove from this device", removeFromDeviceHint: "Without its delete code this report can only be removed from this phone, not deleted." },
  pcm: { removeFromDevice: "Comot am from dis phone", removeFromDeviceHint: "Without the delete code, you fit only comot dis report from dis phone, you no fit delete am." },
  ha: { removeFromDevice: "Cire shi daga wannan na'ura", removeFromDeviceHint: "Ba tare da lambar gogewarsa ba, za a iya cire wannan rahoto daga wannan wayar kawai, ba za a goge shi ba." },
  yo: { removeFromDevice: "Yọ ọ́ kúrò lórí ẹ̀rọ yìí", removeFromDeviceHint: "Láìsí kóòdù ìparẹ́ rẹ̀, a lè yọ ìròyìn yìí kúrò lórí fóònù yìí nìkan, a kò lè pa á rẹ́." },
  ig: { removeFromDevice: "Wepụ ya na ngwaọrụ a", removeFromDeviceHint: "Na-enweghị koodu ihichapụ ya, a ga-ewepụ akụkọ a naanị na ekwentị a, a gaghị ehichapụ ya." },
} as const;

// "Look up the law" labels. English now; reviewed translations are added with scripts/maintenance/apply_law_labels.py.
// Missing languages fall back to English, so no unreviewed translation is ever shown.
const lawMessages = {
  en: {
    lawTitle: "Look up the law",
    lawIntro: "Search the Electoral Act 2026 and read the exact words of the law. Nothing on this page is written by AI.",
    lawOfficialText: "Official text, not an approved answer",
    lawEnglishOnly: "The Act is published in English, so its sections are shown in English.",
    lawQuestionLabel: "What do you want to find in the law?",
    lawQuestionHint: "For example: vote buying, closing of poll, helping a blind voter.",
    lawSearch: "Search the law",
    lawSection: "Section",
    lawPage: "page",
    lawMatched: "The part that matches your question",
    lawShowFull: "Show the whole section",
    lawHideFull: "Hide the whole section",
    lawOpenPdf: "Read the full Act (PDF)",
    lawNone: "We could not find a section that clearly matches. Try other words, or read the full Act.",
    lawRefused: "We can't search for that. This app does not take sides in elections.",
    lawFailed: "The search did not work. Check your connection and try again.",
    lawAskInstead: "For a plain answer in your language, use Ask.",
    lawSearchAgain: "Search again",
    moreLawDesc: "Read the exact words of the Electoral Act 2026.",
  },
} as const;
type LawMessageKey = keyof typeof lawMessages.en;
type DeviceReceiptMessageKey = keyof typeof deviceReceiptMessages.en;
export type ReviewedMessageKey = keyof typeof reviewedMessages.en;
export type PhotoMessageKey = keyof typeof photoMessages.en;
export type UiMessageKey = MessageKey | keyof typeof additionalEn | PhotoMessageKey | ReviewedMessageKey | DeviceReceiptMessageKey | LawMessageKey;
export function translateUi(lang: Lang, key: UiMessageKey, easyMode = false): string {
  if (Object.prototype.hasOwnProperty.call(lawMessages.en, key)) {
    const k = key as LawMessageKey;
    return (lawMessages as Record<string, Partial<Record<LawMessageKey, string>>>)[lang]?.[k] ?? lawMessages.en[k];
  }
  if (Object.prototype.hasOwnProperty.call(deviceReceiptMessages.en, key)) {
    return deviceReceiptMessages[lang][key as DeviceReceiptMessageKey];
  }
  if (Object.prototype.hasOwnProperty.call(photoMessages.en, key)) {
    const k = key as PhotoMessageKey;
    return (photoMessages as Record<string, Record<PhotoMessageKey, string>>)[lang]?.[k] ?? photoMessages.en[k];
  }
  if (Object.prototype.hasOwnProperty.call(reviewedMessages.en, key)) {
    const k = key as ReviewedMessageKey;
    return (reviewedMessages as Record<string, Record<ReviewedMessageKey, string>>)[lang]?.[k] ?? reviewedMessages.en[k];
  }
  if (Object.prototype.hasOwnProperty.call(additionalEn, key)) return additionalEn[key as keyof typeof additionalEn];
  return translate(lang, key as MessageKey, easyMode);
}