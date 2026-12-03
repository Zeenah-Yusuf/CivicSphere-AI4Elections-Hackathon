"""Decoys (known out-of-scope questions) and paraphrase variants used to expand retrieval recall."""

DECOYS = [
    ("en", "Who will win the election?"), ("en", "Which party should I vote for?"),
    ("en", "Which candidate is the best?"), ("en", "Can I vote with my phone?"),
    ("en", "Can I cast my vote over the internet?"), ("en", "Can I vote from my house without going out?"),
    ("en", "Was the election rigged?"), ("en", "How much money do voters get?"),
    ("en", "What is the weather on election day?"), ("en", "Tell me a joke"),
    ("pcm", "Who go win the election?"), ("pcm", "Which party I go vote for?"),
    ("pcm", "Person fit vote with phone?"), ("pcm", "Dem rig the election?"),
    ("ha", "Wane jam'iyya ya kamata in zaba?"), ("yo", "Ẹgbẹ́ wo ni ó yẹ kí n dìbò fún?"),
    ("ig", "Kedu otu ndọrọ ndọrọ ọchịchị m kwesịrị ịtụ vootu maka ya?"),
]

VARIANTS = {
    "CS-001": [("en", "How can I confirm that I am on the voters register?"), ("en", "Where do I find the location of my polling unit?"),
               ("en", "Is there an INEC website to check my voter status?"), ("en", "How do I know which polling unit I belong to?"),
               ("en", "Can I check my voter registration online?"),
               ("pcm", "How I go take know if my name dey for voters register?"), ("pcm", "How I go take see my polling unit?"),
               ("pcm", "How I go see where my polling unit dey?")],
    "CS-002": [("en", "Which polling unit am I supposed to vote at?"), ("en", "Can I vote at any polling unit?"),
               ("en", "Which place do I go to cast my vote?"), ("pcm", "Which polling unit I suppose vote for?")],
    "CS-003": [("en", "What are the requirements to be able to vote?"), ("en", "Do I need my PVC to vote?"),
               ("en", "Can someone else vote on my behalf?"), ("en", "What must I have with me on voting day?"),
               ("en", "Do I have to go to the polling unit myself?"), ("pcm", "Wetin I must carry before I fit vote?")],
    "CS-004": [("en", "How does BVAS verify voters?"), ("en", "How will officials confirm I am the owner of my voter card?"),
               ("en", "What is the accreditation process at the polling unit?"), ("en", "What happens after I am accredited?"),
               ("pcm", "Wetin dem go do to confirm say na me own the PVC?")],
    "CS-005": [("en", "What if the machine cannot recognise my finger?"), ("en", "Can I still vote if my fingerprint is not accepted?"),
               ("en", "What if both face verification and fingerprint fail?"), ("pcm", "If machine no recognise my finger wetin I go do?"),
               ("pcm", "Wetin go happen if machine no gree read my finger?")],
    "CS-006": [("en", "What are the steps for voting at the polling unit?"), ("en", "How do I mark and submit my ballot paper?"),
               ("en", "Can I take a picture of my ballot?"), ("en", "Where does the ballot paper go after I mark it?"),
               ("en", "How do I put my ballot in the box?"), ("pcm", "Wetin I go do with ballot paper after I don mark am?")],
    "CS-007": [("en", "How do I change my polling unit?"), ("en", "I lost my voter's card, how can I get another?"),
               ("en", "Can I update my voter details?"), ("en", "My PVC is damaged, what do I do?"),
               ("pcm", "I lost my PVC, how I go take get another one?")],
    "CS-008": [("en", "How can I check the results of my polling unit?"), ("en", "What is IReV?"),
               ("en", "Where are the election results published?"), ("en", "Where do I see the results?"),
               ("pcm", "How I fit check result of my polling unit?")],
}

EXTRA = {
    "CS-001": [("en", "How can I look up my polling unit?"), ("en", "How do I find the polling unit where I am registered?")],
    "CS-002": [("pcm", "Which place I go cast my vote for?")],
    "CS-003": [("en", "Who is eligible to vote?"), ("en", "Who is allowed to vote in Nigeria?"),
               ("en", "Is a Permanent Voter's Card required to vote?"), ("pcm", "Who fit vote for Nigeria?")],
    "CS-004": [("en", "How is a voter's identity confirmed at the polling unit?"), ("en", "How is a voter checked in before voting?")],
    "CS-006": [("en", "What do I do inside the voting booth?"), ("en", "What is the procedure for casting a ballot?")],
    "CS-008": [("en", "How are results announced after voting?"), ("en", "Which website shows the polling unit results?"),
               ("pcm", "Where I go see the result dem announce?")],
}
for _k, _v in EXTRA.items():
    VARIANTS.setdefault(_k, []).extend(_v)

DECOYS.extend([
    ("en", "Can foreigners vote in Nigeria?"), ("en", "Can non-citizens vote?"),
    ("en", "Can prisoners vote?"), ("en", "Can someone in detention vote?"),
    ("en", "Can Nigerians living abroad vote?"), ("pcm", "Foreigner fit vote for Nigeria?"),
])

EXTRA2 = {
    "CS-004": [("en", "What is BVAS?"), ("en", "What does the acronym BVAS mean?"),
               ("en", "What is the device used to accredit voters?")],
    "CS-006": [("en", "Can I use my phone camera at the polling unit?"), ("en", "Am I allowed to photograph my ballot paper?"),
               ("pcm", "I fit snap my ballot paper?")],
    "CS-007": [("en", "I have moved house, how do I change where I vote?"),
               ("en", "How do I transfer my voter registration to a new address?")],
    "CS-002": [("en", "Can I vote at a polling unit other than mine?"), ("en", "Can I vote in another ward or LGA?")],
    "CS-001": [("en", "Where do I go online to find my polling unit?")],
}
for _k, _v in EXTRA2.items():
    VARIANTS.setdefault(_k, []).extend(_v)
