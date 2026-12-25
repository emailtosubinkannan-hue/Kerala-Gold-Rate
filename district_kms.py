"""Overseas-families section for every district page (English and Malayalam).

Numbers: Kerala Migration Survey 2023 (IIMAD with the Gulati Institute of Finance and Taxation), Table 3.2 (emigrants by
district) and Table 4.2 (return emigrants by district). Each district also gets one or two extra facts, each with a source.
Nothing here is an opinion; every figure and claim can be checked at the linked source."""

KMS_URL = "https://iimad.org/wp-content/uploads/2024/06/KMS-2023-Report.pdf"
SRC = {
    "kms": ("Kerala Migration Survey 2023 (IIMAD)", KMS_URL),
    "southfirst": ("South First: student emigration", "https://thesouthfirst.com/kerala/youth-exodus-kerala-sees-unprecedented-rise-in-student-emigration-sparks-concerns-of-growing-brain-drain/"),
    "kaumudi": ("Kerala Kaumudi: remittances by district", "https://keralakaumudi.com/web-news/en/2024/06/NMAN0505372/1.html"),
    "muthootfin": ("Wikipedia: Muthoot Finance", "https://en.wikipedia.org/wiki/Muthoot_Finance"),
    "muthootpg": ("Wikipedia: Muthoot Pappachan Group", "https://en.wikipedia.org/wiki/Muthoot_Pappachan_Group"),
    "manappuram": ("Wikipedia: Manappuram Finance", "https://en.wikipedia.org/wiki/Manappuram_Finance"),
    "anki": ("Onmanorama: Thanka Anki procession", "https://www.onmanorama.com/news/kerala/2025/12/23/thanka-anki-procession-pathanamthitta-sabarimala.html"),
    "muthootorigin": ("Muthoot Group: origins", "https://www.muthootgroup.com/group-of-companies/overseas-operations"),
    "federal": ("The Federal: Kerala Migration Survey", "https://thefederal.com/category/states/south/kerala/kerala-no-lessons-learned-from-50-years-of-emigration-says-report-127809"),
}

# slug -> (emigrants 2018, emigrants 2023, return emigrants 2018, return emigrants 2023)
KMS = {
    "thiruvananthapuram": (137007, 107917, 93662, 185695),
    "kollam": (240527, 195815, 165504, 158481),
    "pathanamthitta": (109836, 101624, 54506, 40921),
    "alappuzha": (136857, 134116, 99929, 99494),
    "kottayam": (166625, 143824, 41775, 74277),
    "idukki": (32893, 25304, 6137, 13472),
    "kochi": (53418, 186956, 23929, 151849),        # Ernakulam district
    "thrissur": (241150, 233177, 94279, 239439),
    "palakkad": (89065, 124277, 57664, 92689),
    "malappuram": (406054, 377647, 309881, 351176),
    "kozhikode": (160691, 193697, 151417, 210288),
    "wayanad": (30650, 32341, 12046, 16509),
    "kannur": (249834, 212208, 94457, 106408),
    "kasaragod": (67281, 85372, 89610, 50062),
}

# slug -> {"en": text, "ml": text, "src": [keys]}  (one or two extra, sourced facts per district)
EXTRA = {
    "kochi": {
        "en": "Muthoot Finance, which Wikipedia describes as India's largest gold-loan NBFC, is headquartered in Kochi. The same survey, as reported by South First, found that Ernakulam sends more students abroad than any other district (43,990).",
        "ml": "ഇന്ത്യയിലെ ഏറ്റവും വലിയ ഗോൾഡ് ലോൺ എൻബിഎഫ്സിയായി വിക്കിപീഡിയ വിശേഷിപ്പിക്കുന്ന മുത്തൂറ്റ് ഫിനാൻസിന്റെ ആസ്ഥാനം കൊച്ചിയാണ്. ഇതേ സർവേ പ്രകാരം വിദേശത്തേക്ക് ഏറ്റവും കൂടുതൽ വിദ്യാർഥികൾ പോകുന്നത് എറണാകുളത്തുനിന്നാണ് (43,990; സൗത്ത് ഫസ്റ്റ് റിപ്പോർട്ട്).",
        "src": ["muthootfin", "southfirst"]},
    "thiruvananthapuram": {
        "en": "The number of return emigrants in the district almost doubled between the two surveys. The Muthoot Pappachan Group, a conglomerate whose businesses include gold loans, is headquartered in Thiruvananthapuram, according to Wikipedia.",
        "ml": "രണ്ട് സർവേകൾക്കിടയിൽ ജില്ലയിൽ തിരിച്ചെത്തിയ പ്രവാസികളുടെ എണ്ണം ഏകദേശം ഇരട്ടിയായി. ഗോൾഡ് ലോൺ ഉൾപ്പെടെ പല ബിസിനസുകളുമുള്ള മുത്തൂറ്റ് പാപ്പച്ചൻ ഗ്രൂപ്പിന്റെ ആസ്ഥാനം തിരുവനന്തപുരമാണെന്ന് വിക്കിപീഡിയ പറയുന്നു.",
        "src": ["muthootpg"]},
    "kollam": {
        "en": "Kollam received 17.8% of the remittances sent to Kerala households in 2023, ahead of Malappuram at 16.2%, as reported by Kerala Kaumudi from the survey.",
        "ml": "2023-ൽ കേരളത്തിലെ വീടുകളിലേക്ക് വന്ന പ്രവാസി പണത്തിന്റെ 17.8% കൊല്ലം ജില്ലയ്ക്കായിരുന്നു; മലപ്പുറത്തിന് 16.2% (സർവേയെ ആസ്പദമാക്കി കേരള കൗമുദി റിപ്പോർട്ട് ചെയ്തത്).",
        "src": ["kaumudi"]},
    "pathanamthitta": {
        "en": "Each December the Thanka Anki, the golden attire for Lord Ayyappa at Sabarimala, leaves the Aranmula Parthasarathy temple in this district in a ceremonial procession for the Mandala Pooja, reports Onmanorama. The Muthoot Group traces its origin to a small trading business started in 1887 at Kozhencherry, also in this district.",
        "ml": "ശബരിമലയിൽ മണ്ഡലപൂജയ്ക്ക് അയ്യപ്പന് ചാർത്തുന്ന തങ്ക അങ്കി എല്ലാ ഡിസംബറിലും ഈ ജില്ലയിലെ ആറന്മുള പാർഥസാരഥി ക്ഷേത്രത്തിൽ നിന്ന് ഘോഷയാത്രയായി പുറപ്പെടുന്നു (ഓൺമനോരമ). 1887-ൽ ഈ ജില്ലയിലെ കോഴഞ്ചേരിയിൽ തുടങ്ങിയ ചെറിയ വ്യാപാര സ്ഥാപനത്തിൽ നിന്നാണ് മുത്തൂറ്റ് ഗ്രൂപ്പിന്റെ തുടക്കമെന്ന് ഗ്രൂപ്പ് തന്നെ പറയുന്നു.",
        "src": ["anki", "muthootorigin"]},
    "alappuzha": {
        "en": "The count changed by only about 2% between the two surveys.",
        "ml": "രണ്ട് സർവേകൾക്കിടയിൽ എണ്ണത്തിൽ ഏകദേശം 2% മാത്രമാണ് മാറ്റം.",
        "src": []},
    "kottayam": {
        "en": "Kottayam ranks third in Kerala for students going abroad (35,382), after Ernakulam and Thrissur, according to South First's report on the survey.",
        "ml": "വിദേശത്തേക്ക് പോകുന്ന വിദ്യാർഥികളുടെ എണ്ണത്തിൽ എറണാകുളത്തിനും തൃശൂരിനും പിന്നിൽ മൂന്നാം സ്ഥാനത്താണ് കോട്ടയം (35,382; സൗത്ത് ഫസ്റ്റ് റിപ്പോർട്ട്).",
        "src": ["southfirst"]},
    "idukki": {
        "en": "Devikulam taluk in Idukki had the lowest count of emigrants of any taluk in the state (860), and three of the ten lowest taluks are in the district.",
        "ml": "സംസ്ഥാനത്ത് ഏറ്റവും കുറച്ച് പ്രവാസികളുള്ള താലൂക്ക് ഇടുക്കിയിലെ ദേവികുളമാണ് (860); ഏറ്റവും കുറവുള്ള പത്ത് താലൂക്കുകളിൽ മൂന്നെണ്ണം ഈ ജില്ലയിലാണ്.",
        "src": []},
    "thrissur": {
        "en": "Manappuram Finance, a gold-loan company, is headquartered at Valapad in Thrissur district, according to Wikipedia. The number of return emigrants here more than doubled between the two surveys.",
        "ml": "ഗോൾഡ് ലോൺ കമ്പനിയായ മണപ്പുറം ഫിനാൻസിന്റെ ആസ്ഥാനം തൃശൂർ ജില്ലയിലെ വലപ്പാടാണെന്ന് വിക്കിപീഡിയ പറയുന്നു. രണ്ട് സർവേകൾക്കിടയിൽ ഇവിടെ തിരിച്ചെത്തിയ പ്രവാസികളുടെ എണ്ണം ഇരട്ടിയിലധികമായി.",
        "src": ["manappuram"]},
    "palakkad": {
        "en": "Palakkad is one of the districts where the survey found a significant rise in emigrants since 2018.",
        "ml": "2018-ന് ശേഷം പ്രവാസികളുടെ എണ്ണം ഗണ്യമായി കൂടിയ ജില്ലകളിൽ ഒന്നാണ് പാലക്കാടെന്ന് സർവേ പറയുന്നു.",
        "src": []},
    "malappuram": {
        "en": "The Federal reports that Tirur taluk in Malappuram alone had slightly more than 1 lakh (100,000) emigrants in 2023. Malappuram also received 16.2% of the remittances sent to Kerala households (Kerala Kaumudi).",
        "ml": "മലപ്പുറത്തെ തിരൂർ താലൂക്കിൽ മാത്രം 2023-ൽ ഒരു ലക്ഷത്തിലധികം പ്രവാസികളുണ്ടെന്ന് ദ ഫെഡറൽ റിപ്പോർട്ട് ചെയ്യുന്നു. കേരളത്തിലെ വീടുകളിലേക്ക് വന്ന പ്രവാസി പണത്തിന്റെ 16.2% മലപ്പുറത്തേക്കായിരുന്നു (കേരള കൗമുദി).",
        "src": ["federal", "kaumudi"]},
    "kozhikode": {
        "en": "Kozhikode is one of the districts where the survey found a significant rise in emigrants since 2018, and its return emigrants also increased.",
        "ml": "2018-ന് ശേഷം പ്രവാസികളുടെ എണ്ണം ഗണ്യമായി കൂടിയ ജില്ലകളിൽ ഒന്നാണ് കോഴിക്കോടെന്ന് സർവേ പറയുന്നു; തിരിച്ചെത്തിയവരുടെ എണ്ണവും കൂടി.",
        "src": []},
    "wayanad": {
        "en": "Wayanad has the fewest students going abroad of any district (3,750, according to South First), and Vythiri and Mananthavady are among the taluks with the fewest emigrants.",
        "ml": "വിദേശത്തേക്ക് പോകുന്ന വിദ്യാർഥികൾ ഏറ്റവും കുറവ് വയനാട്ടിലാണ് (3,750; സൗത്ത് ഫസ്റ്റ്). പ്രവാസികൾ ഏറ്റവും കുറവുള്ള താലൂക്കുകളിൽ വൈത്തിരിയും മാനന്തവാടിയും ഉൾപ്പെടുന്നു.",
        "src": ["southfirst"]},
    "kannur": {
        "en": "The survey text notes that Kannur's emigrant count fell by about 37,000 compared with 2018, although it remains among the three largest in Kerala.",
        "ml": "2018-നെ അപേക്ഷിച്ച് കണ്ണൂരിലെ പ്രവാസികളുടെ എണ്ണം ഏകദേശം 37,000 കുറഞ്ഞെങ്കിലും കേരളത്തിലെ ആദ്യ മൂന്ന് ജില്ലകളിൽ ഒന്നായി തുടരുന്നുവെന്ന് സർവേ റിപ്പോർട്ട് പറയുന്നു.",
        "src": []},
    "kasaragod": {
        "en": "Kasaragod is the only district where emigrants rose while return emigrants fell between the two surveys; the return emigrants dropped by 44% (from 89,610 to 50,062).",
        "ml": "രണ്ട് സർവേകൾക്കിടയിൽ പ്രവാസികൾ കൂടുകയും തിരിച്ചെത്തിയവർ കുറയുകയും ചെയ്ത ഒരേയൊരു ജില്ല കാസർഗോഡാണ്; തിരിച്ചെത്തിയവർ 44% കുറഞ്ഞു (89,610-ൽ നിന്ന് 50,062).",
        "src": []},
}

ORD_EN = {1: "the highest", 2: "2nd", 3: "3rd"}
ORD_ML = ["ഒന്നാം", "രണ്ടാം", "മൂന്നാം", "നാലാം", "അഞ്ചാം", "ആറാം", "ഏഴാം", "എട്ടാം", "ഒൻപതാം", "പത്താം", "പതിനൊന്നാം", "പന്ത്രണ്ടാം", "പതിമൂന്നാം", "പതിനാലാം"]


def _rank(slug, idx=1):
    vals = sorted(KMS.items(), key=lambda kv: -kv[1][idx])
    return [k for k, _ in vals].index(slug) + 1


def build(slug, lang, dist_en, dist_ml, inr):
    """Return (heading, paragraphs[list of str], sources[list of (name, url)], faq(q, a))."""
    e18, e23, r18, r23 = KMS[slug]
    rk = _rank(slug)
    x = EXTRA[slug]
    srcs = [SRC["kms"]] + [SRC[k] for k in x["src"]]
    if lang == "en":
        mv = "up from" if e23 > e18 else "down from"
        tail = ("the most of any of Kerala's 14 districts." if rk == 1 else
                f"which ranks {ORD_EN.get(rk, str(rk) + 'th')} of Kerala's 14 districts by number of emigrants.")
        p1 = (f"The Kerala Migration Survey 2023 estimates that about {inr(e23)} people from {dist_en} district were living abroad, "
              f"{mv} {inr(e18)} in 2018, {tail} It also counts {inr(r23)} return emigrants "
              f"({inr(r18)} in 2018). The survey covers every country, not only the Gulf.")
        p2 = x["en"] + " If someone in your family works abroad, the Gulf gold rates page lets you compare their local price with the Kerala rate."
        h = f"Overseas families and gold in {dist_en}"
        q = f"How many people from {dist_en} district live abroad?"
        a = (f"The Kerala Migration Survey 2023 estimates about {inr(e23)} emigrants from {dist_en} district ({mv} {inr(e18)} in 2018) "
             f"and {inr(r23)} return emigrants. The survey counts all countries, not only the Gulf.")
    else:
        mv = "വർധന" if e23 > e18 else "കുറവ്"
        rks = f"ഒന്നാം സ്ഥാനത്താണ്" if rk == 1 else f"{ORD_ML[rk-1]} സ്ഥാനത്താണ്"
        p1 = (f"കേരള മൈഗ്രേഷൻ സർവേ 2023 പ്രകാരം {dist_ml} ജില്ലയിൽ നിന്ന് ഏകദേശം {inr(e23)} പേർ വിദേശത്താണ് (2018-ൽ {inr(e18)}; "
              f"എണ്ണത്തിൽ {mv}). എണ്ണത്തിൽ സംസ്ഥാനത്തെ 14 ജില്ലകളിൽ ജില്ല {rks}. തിരിച്ചെത്തിയ പ്രവാസികൾ {inr(r23)} (2018-ൽ {inr(r18)}). "
              f"സർവേയിൽ ഗൾഫ് മാത്രമല്ല, എല്ലാ രാജ്യങ്ങളും ഉൾപ്പെടുന്നു.")
        p2 = x["ml"] + " കുടുംബത്തിൽ ആരെങ്കിലും വിദേശത്താണെങ്കിൽ അവിടത്തെ വില കേരള നിരക്കുമായി താരതമ്യം ചെയ്യാൻ ഗൾഫ് സ്വർണവില പേജ് ഉപയോഗിക്കാം."
        h = "പാലക്കാടും പ്രവാസി കുടുംബങ്ങളും സ്വർണവും" if slug == "palakkad" else f"{dist_ml} ജില്ലയിലെ പ്രവാസി കുടുംബങ്ങളും സ്വർണവും"
        q = f"{dist_ml} ജില്ലയിൽ നിന്ന് എത്ര പേർ വിദേശത്തുണ്ട്?"
        a = (f"കേരള മൈഗ്രേഷൻ സർവേ 2023 പ്രകാരം {dist_ml} ജില്ലയിൽ നിന്ന് ഏകദേശം {inr(e23)} പേർ വിദേശത്താണ് (2018-ൽ {inr(e18)}). "
             f"തിരിച്ചെത്തിയ പ്രവാസികൾ {inr(r23)}. സർവേയിൽ ഗൾഫ് മാത്രമല്ല, എല്ലാ രാജ്യങ്ങളും ഉൾപ്പെടുന്നു.")
    return h, [p1, p2], srcs, (q, a)
