"""Local content for each district page (English and Malayalam): a short "buying gold here" section and two
district-specific questions that also go into the page's FAQ structured data. Keep claims general and checkable.
The gold rate itself is the same in every district (one AKGSMA rate for Kerala), and the text says so."""

# slug -> {"en": (paragraph 1, paragraph 2, [(q, a), (q, a)]), "ml": (...)}
LOCAL = {
    "kochi": {
        "en": ("Kochi (Ernakulam district) is Kerala's main commercial centre, so it has the widest choice of jewellers in the state, from large multi-brand showrooms to small family shops. Cochin International Airport is in the district, so returning Gulf families often shop in the area. With so many shops competing for the same buyers, offers on making charges are common; ask two or three shops for a written quote.",
               "Some people search for the Ernakulam gold rate and others for the Kochi gold rate. It is the same AKGSMA rate. Shoppers from Alappuzha, Kottayam and Idukki also compare Kochi shops, so the difference between shops is the making charge, the design range and the exchange value of old gold.",
               [("Is the Ernakulam gold rate different from the Kochi gold rate?", "No. Kochi is the city and Ernakulam is the district. Both use the same daily Kerala rate, shown at the top of this page."),
                ("Which nearby districts do Kochi buyers compare?", "Buyers often compare Alappuzha, Kottayam and Thrissur with Kochi. The Kerala rate is the same in all of them, so compare the making charge, the designs and the exchange terms in writing.")]),
        "ml": ("കേരളത്തിന്റെ പ്രധാന വാണിജ്യ കേന്ദ്രമായ കൊച്ചിയിൽ (എറണാകുളം ജില്ല) വലിയ ഷോറൂമുകൾ മുതൽ ചെറിയ കുടുംബ ജ്വല്ലറികൾ വരെ ഏറ്റവും കൂടുതൽ തിരഞ്ഞെടുപ്പുണ്ട്. കൊച്ചി അന്താരാഷ്ട്ര വിമാനത്താവളം ഈ ജില്ലയിലാണ്, അതിനാൽ നാട്ടിലെത്തുന്ന ഗൾഫ് കുടുംബങ്ങളും ഇവിടെ പലപ്പോഴും വാങ്ങാറുണ്ട്. കടകൾ തമ്മിൽ മത്സരം കൂടുതലായതിനാൽ പണിക്കൂലിയിൽ ഇളവ് ലഭിക്കാറുണ്ട്; രണ്ടോ മൂന്നോ കടകളിൽ നിന്ന് എഴുതിയ വില വാങ്ങുക.",
               "ചിലർ എറണാകുളം സ്വർണവില എന്നും ചിലർ കൊച്ചി സ്വർണവില എന്നും തിരയും; രണ്ടും ഒരേ AKGSMA നിരക്കാണ്. ആലപ്പുഴ, കോട്ടയം, ഇടുക്കി എന്നിവിടങ്ങളിലുള്ളവരും കൊച്ചിയിലെ കടകൾ താരതമ്യം ചെയ്യാറുണ്ട്. കടകൾ തമ്മിലുള്ള വ്യത്യാസം പണിക്കൂലി, ഡിസൈനുകളുടെ ശേഖരം, പഴയ സ്വർണത്തിന് ലഭിക്കുന്ന വില എന്നിവയിലാണ്.",
               [("എറണാകുളം സ്വർണവിലയും കൊച്ചി സ്വർണവിലയും വ്യത്യസ്തമാണോ?", "അല്ല. കൊച്ചി നഗരവും എറണാകുളം ജില്ലയുമാണ്. രണ്ടിടത്തും ഒരേ ദിവസ നിരക്കാണ്; ഈ പേജിന്റെ മുകളിൽ കാണാം."),
                ("കൊച്ചിയിൽ വാങ്ങുന്നവർ ഏതെല്ലാം സമീപ ജില്ലകൾ താരതമ്യം ചെയ്യും?", "ആലപ്പുഴ, കോട്ടയം, തൃശൂർ എന്നിവ പലരും താരതമ്യം ചെയ്യും. കേരളത്തിലെ നിരക്ക് എല്ലായിടത്തും ഒന്നുതന്നെയായതിനാൽ പണിക്കൂലി, ഡിസൈൻ, പഴയ സ്വർണത്തിന്റെ വില എന്നിവ എഴുതി വാങ്ങി താരതമ്യം ചെയ്യുക.")]),
    },
    "thiruvananthapuram": {
        "en": ("Thiruvananthapuram is the state capital, with the Secretariat, Technopark and the Padmanabhaswamy Temple. Gold buying here is often linked to weddings, temple festivals and savings by salaried families. Buyers from Kollam and Pathanamthitta also travel to the capital for larger purchases.",
               "Festival months such as the Attukal Pongala in February or March, and the wedding season, bring extra crowds to jewellers. Shop after the morning rate is announced so that your bill uses the current rate, and ask the shop to write the rate on the invoice.",
               [("Is the Trivandrum gold rate the same as the Thiruvananthapuram rate?", "Yes. Trivandrum is the older and more common name of Thiruvananthapuram. Both searches show the same daily Kerala rate."),
                ("Do jewellers in the capital charge more because of the location?", "The gold rate is the same as in every other district. Making charges and offers are set by each shop, so compare the percentage in writing instead of assuming that a city is dearer.")]),
        "ml": ("സെക്രട്ടേറിയറ്റ്, ടെക്നോപാർക്ക്, പത്മനാഭസ്വാമി ക്ഷേത്രം എന്നിവയുള്ള സംസ്ഥാന തലസ്ഥാനമാണ് തിരുവനന്തപുരം. വിവാഹം, ക്ഷേത്രോത്സവങ്ങൾ, ശമ്പളക്കാരായ കുടുംബങ്ങളുടെ സമ്പാദ്യം എന്നിവയാണ് ഇവിടെ സ്വർണം വാങ്ങലിന്റെ പ്രധാന കാരണങ്ങൾ. കൊല്ലം, പത്തനംതിട്ട എന്നിവിടങ്ങളിലുള്ളവരും വലിയ വാങ്ങലിന് തലസ്ഥാനത്ത് എത്താറുണ്ട്.",
               "ഫെബ്രുവരി–മാർച്ചിലെ ആറ്റുകാൽ പൊങ്കാല പോലുള്ള ഉത്സവ മാസങ്ങളും വിവാഹ സീസണും ജ്വല്ലറികളിൽ തിരക്ക് കൂട്ടും. രാവിലത്തെ നിരക്ക് പ്രഖ്യാപിച്ച ശേഷം വാങ്ങുക, ബില്ലിൽ അന്നത്തെ നിരക്ക് എഴുതിയിട്ടുണ്ടെന്ന് ഉറപ്പാക്കുക.",
               [("ട്രിവാൻഡ്രം സ്വർണവിലയും തിരുവനന്തപുരം സ്വർണവിലയും ഒന്നുതന്നെയാണോ?", "അതെ. ട്രിവാൻഡ്രം എന്നത് തിരുവനന്തപുരത്തിന്റെ പഴയ പേരാണ്. രണ്ടും ഒരേ ദിവസ നിരക്കാണ് കാണിക്കുന്നത്."),
                ("തലസ്ഥാനത്തെ ജ്വല്ലറികൾ സ്ഥലം കാരണം കൂടുതൽ ഈടാക്കുമോ?", "സ്വർണ നിരക്ക് മറ്റ് ജില്ലകളിലേതുതന്നെയാണ്. പണിക്കൂലിയും ഇളവുകളും ഓരോ കടയും തീരുമാനിക്കും; നഗരം വിലകൂടിയതാണെന്ന് കരുതാതെ ശതമാനം എഴുതി വാങ്ങി താരതമ്യം ചെയ്യുക.")]),
    },
    "kozhikode": {
        "en": ("Kozhikode (Calicut) is the commercial centre of Malabar and a long-standing trading city. It has large showrooms as well as many older family jewellers, and buyers from Malappuram, Wayanad and Kannur often come here for weddings.",
               "Calicut International Airport is at Karipur in the neighbouring Malappuram district, and many Gulf-returning families shop in both districts. When you buy for a wedding, ask each shop for the making charge, the hallmark details and the exchange value of old gold in writing.",
               [("What is the Calicut gold rate?", "Calicut is the older name of Kozhikode. The rate on this page is the Calicut rate."),
                ("Is there a separate Malabar gold rate?", "No. One daily rate is announced for the whole state, so Malabar districts such as Kozhikode, Malappuram, Kannur and Kasaragod show the same figure.")]),
        "ml": ("മലബാറിന്റെ വാണിജ്യ കേന്ദ്രവും പഴയ വ്യാപാര നഗരവുമാണ് കോഴിക്കോട്. വലിയ ഷോറൂമുകളും പഴയ കുടുംബ ജ്വല്ലറികളും ഇവിടെയുണ്ട്; മലപ്പുറം, വയനാട്, കണ്ണൂർ എന്നിവിടങ്ങളിൽ നിന്നുള്ളവർ വിവാഹ വാങ്ങലിന് ഇവിടെ എത്താറുണ്ട്.",
               "കരിപ്പൂരിലെ കോഴിക്കോട് അന്താരാഷ്ട്ര വിമാനത്താവളം അയൽജില്ലയായ മലപ്പുറത്താണ്; ഗൾഫിൽ നിന്നെത്തുന്ന പല കുടുംബങ്ങളും രണ്ട് ജില്ലകളിലും വാങ്ങും. വിവാഹത്തിന് വാങ്ങുമ്പോൾ പണിക്കൂലി, ഹാൾമാർക്ക് വിവരങ്ങൾ, പഴയ സ്വർണത്തിന്റെ വില എന്നിവ ഓരോ കടയിൽ നിന്നും എഴുതി വാങ്ങുക.",
               [("കാലിക്കറ്റ് സ്വർണവില എത്രയാണ്?", "കാലിക്കറ്റ് എന്നത് കോഴിക്കോടിന്റെ പഴയ പേരാണ്. ഈ പേജിലെ നിരക്കാണ് കാലിക്കറ്റ് നിരക്ക്."),
                ("മലബാറിന് പ്രത്യേക സ്വർണവിലയുണ്ടോ?", "ഇല്ല. സംസ്ഥാനത്തിനാകെ ഒരു ദിവസ നിരക്കാണ് പ്രഖ്യാപിക്കുന്നത്; കോഴിക്കോട്, മലപ്പുറം, കണ്ണൂർ, കാസർഗോഡ് തുടങ്ങിയ മലബാർ ജില്ലകളിൽ ഒരേ വിലയാണ്.")]),
    },
    "thrissur": {
        "en": ("Thrissur is widely known as the gold hub of Kerala. It has a very large number of jewellers, wholesalers and ornament makers, and many buyers from other districts come here for wedding sets. The city also hosts the Thrissur Pooram in April or May, which brings large crowds and busy shops.",
               "With so much competition, it is worth comparing designs and making charges across several shops, and asking whether a shop makes its own ornaments. Buyers from Palakkad, Ernakulam and Malappuram often plan a day trip to shop here.",
               [("Is gold really cheaper in Thrissur?", "The daily gold rate in Thrissur is the same as everywhere in Kerala. Any saving comes from the making charge and discounts, so compare the final bill and not only the rate."),
                ("What should I check when buying a wedding set in Thrissur?", "Check the BIS hallmark and HUID on every piece, the total weight, the making charge in writing and the exchange or buy-back terms. Ask for a detailed bill that shows the rate used.")]),
        "ml": ("കേരളത്തിന്റെ സ്വർണ കേന്ദ്രമായാണ് തൃശൂർ അറിയപ്പെടുന്നത്. ധാരാളം ജ്വല്ലറികളും മൊത്തവ്യാപാരികളും ആഭരണ നിർമാതാക്കളും ഇവിടെയുണ്ട്; മറ്റ് ജില്ലകളിൽ നിന്നുള്ള പലരും വിവാഹ സെറ്റുകൾക്കായി ഇവിടെ എത്തുന്നു. ഏപ്രിലിലോ മേയിലോ നടക്കുന്ന തൃശൂർ പൂരത്തിന് വലിയ ജനക്കൂട്ടവും കടകളിൽ തിരക്കും ഉണ്ടാകും.",
               "മത്സരം കൂടുതലായതിനാൽ പല കടകളിലെ ഡിസൈനും പണിക്കൂലിയും താരതമ്യം ചെയ്യുന്നത് നല്ലതാണ്; കട സ്വന്തമായി ആഭരണം നിർമിക്കുന്നുണ്ടോ എന്നും ചോദിക്കാം. പാലക്കാട്, എറണാകുളം, മലപ്പുറം എന്നിവിടങ്ങളിലുള്ളവർ പലപ്പോഴും ഒരു ദിവസത്തെ യാത്രയായി ഇവിടെ വാങ്ങാൻ വരാറുണ്ട്.",
               [("തൃശൂരിൽ സ്വർണം ശരിക്കും വിലകുറവാണോ?", "തൃശൂരിലെ ദിവസ നിരക്ക് കേരളത്തിലെ മറ്റെല്ലായിടത്തേതുമായി തുല്യമാണ്. ലാഭമുണ്ടെങ്കിൽ അത് പണിക്കൂലിയിലും ഇളവിലുമാണ്; അതിനാൽ നിരക്ക് മാത്രമല്ല, അന്തിമ ബിൽ താരതമ്യം ചെയ്യുക."),
                ("തൃശൂരിൽ വിവാഹ സെറ്റ് വാങ്ങുമ്പോൾ എന്തെല്ലാം പരിശോധിക്കണം?", "ഓരോ ആഭരണത്തിലും BIS ഹാൾമാർക്കും HUID-യും, മൊത്തം തൂക്കം, എഴുതിയ പണിക്കൂലി, മാറ്റി വാങ്ങൽ വ്യവസ്ഥകൾ എന്നിവ പരിശോധിക്കുക. ഉപയോഗിച്ച നിരക്ക് കാണിക്കുന്ന വിശദമായ ബിൽ ചോദിച്ചു വാങ്ങുക.")]),
    },
    "kollam": {
        "en": ("Kollam is a coastal district known for its cashew industry, the backwaters of Ashtamudi Lake and a long trading history. Many families here have members working abroad, and gold is a common form of savings and wedding gifts. Buyers from Pathanamthitta also shop in Kollam.",
               "Kollam Pooram in April is one of the busy dates in the local calendar. If you buy during a festival or wedding season, confirm the rate on the day and ask the shop to write it on the bill.",
               [("Is the Kollam gold rate the same as the Thiruvananthapuram rate?", "Yes. Kerala has one daily AKGSMA rate. Shops in Kollam and in the capital differ in making charge and offers, not in the rate."),
                ("Are gold savings schemes in Kollam worth joining?", "Many Kerala jewellers run monthly gold savings schemes. Ask whether the rate is fixed on the first instalment or on the day you redeem, whether the making charge is waived, and what happens if you stop paying. Get the terms in writing.")]),
        "ml": ("കശുവണ്ടി വ്യവസായം, അഷ്ടമുടിക്കായൽ, പഴയ വ്യാപാര ചരിത്രം എന്നിവയ്ക്ക് പേരുകേട്ട തീരദേശ ജില്ലയാണ് കൊല്ലം. ഇവിടെ പല കുടുംബങ്ങൾക്കും വിദേശത്ത് ജോലിയുള്ളവരുണ്ട്; സമ്പാദ്യമായും വിവാഹ സമ്മാനമായും സ്വർണം വാങ്ങുന്നത് സാധാരണമാണ്. പത്തനംതിട്ടയിൽ നിന്നുള്ളവരും കൊല്ലത്ത് വാങ്ങാറുണ്ട്.",
               "ഏപ്രിലിലെ കൊല്ലം പൂരം പ്രാദേശിക കലണ്ടറിലെ തിരക്കേറിയ ദിവസങ്ങളിലൊന്നാണ്. ഉത്സവ, വിവാഹ സീസണിൽ വാങ്ങുമ്പോൾ അന്നത്തെ നിരക്ക് ഉറപ്പാക്കി ബില്ലിൽ എഴുതിക്കുക.",
               [("കൊല്ലം സ്വർണവിലയും തിരുവനന്തപുരം സ്വർണവിലയും ഒന്നുതന്നെയാണോ?", "അതെ. കേരളത്തിൽ ഒരു ദിവസ AKGSMA നിരക്കേയുള്ളൂ. കൊല്ലത്തെയും തലസ്ഥാനത്തെയും കടകൾ തമ്മിൽ പണിക്കൂലിയിലും ഇളവിലുമാണ് വ്യത്യാസം, നിരക്കിലല്ല."),
                ("കൊല്ലത്തെ സ്വർണ സമ്പാദ്യ പദ്ധതികളിൽ ചേരുന്നത് നല്ലതാണോ?", "പല ജ്വല്ലറികളും പ്രതിമാസ സ്വർണ സമ്പാദ്യ പദ്ധതി നടത്തുന്നു. ആദ്യ ഗഡു അടയ്ക്കുന്ന ദിവസത്തെ നിരക്കാണോ എടുക്കുന്ന ദിവസത്തെ നിരക്കാണോ ബാധകം, പണിക്കൂലി ഒഴിവുണ്ടോ, അടവ് നിർത്തിയാൽ എന്ത് സംഭവിക്കും എന്നിവ ചോദിച്ച് വ്യവസ്ഥകൾ എഴുതി വാങ്ങുക.")]),
    },
    "kannur": {
        "en": ("Kannur is in north Malabar and is known for handlooms, beedi and its Theyyam performances, which run mainly from about October to May. Many families have members in the Gulf, and Kannur International Airport at Mattannur, which opened in December 2018, serves the district.",
               "Weddings and the Theyyam months are busy for jewellers in the district. Buyers from Kasaragod and Wayanad often compare Kannur shops, and all of them use the same Kerala rate.",
               [("Does Kannur follow the Kozhikode gold rate?", "Yes. Kerala has one daily rate, so Kannur and Kozhikode show the same figure. Shops can differ in making charge and offers."),
                ("Can I bring gold from the Gulf to Kannur?", "Indian Customs allows duty-free gold for eligible travellers within limits on weight and value, and the rules can change. Check the current baggage rules before you travel, and compare the cost with buying locally at the day's rate.")]),
        "ml": ("കൈത്തറി, ബീഡി, ഒക്ടോബർ മുതൽ മേയ് വരെ നടക്കുന്ന തെയ്യം എന്നിവയ്ക്ക് പേരുകേട്ട വടക്കൻ മലബാർ ജില്ലയാണ് കണ്ണൂർ. പല കുടുംബങ്ങൾക്കും ഗൾഫിൽ ബന്ധുക്കളുണ്ട്; 2018 ഡിസംബറിൽ തുറന്ന മട്ടന്നൂരിലെ കണ്ണൂർ അന്താരാഷ്ട്ര വിമാനത്താവളം ജില്ലയ്ക്ക് സേവനം നൽകുന്നു.",
               "വിവാഹങ്ങളും തെയ്യക്കാലവും ജില്ലയിലെ ജ്വല്ലറികൾക്ക് തിരക്കുള്ള സമയമാണ്. കാസർഗോഡ്, വയനാട് എന്നിവിടങ്ങളിലുള്ളവർ കണ്ണൂരിലെ കടകൾ താരതമ്യം ചെയ്യാറുണ്ട്; എല്ലായിടത്തും ഒരേ കേരള നിരക്കാണ്.",
               [("കണ്ണൂരിൽ കോഴിക്കോട് നിരക്ക് തന്നെയാണോ?", "അതെ. കേരളത്തിൽ ഒരു ദിവസ നിരക്കേയുള്ളൂ; കണ്ണൂരിലും കോഴിക്കോടും ഒരേ വിലയാണ്. കടകൾ തമ്മിൽ പണിക്കൂലിയിലും ഇളവിലും വ്യത്യാസം വരാം."),
                ("ഗൾഫിൽ നിന്ന് കണ്ണൂരിലേക്ക് സ്വർണം കൊണ്ടുവരാമോ?", "യോഗ്യരായ യാത്രക്കാർക്ക് തൂക്കത്തിനും മൂല്യത്തിനും പരിധികളോടെ തീരുവയില്ലാതെ സ്വർണം കൊണ്ടുവരാൻ ഇന്ത്യൻ കസ്റ്റംസ് അനുവദിക്കുന്നു; ചട്ടങ്ങൾ മാറാം. യാത്രയ്ക്ക് മുമ്പ് നിലവിലെ ബാഗേജ് ചട്ടങ്ങൾ പരിശോധിക്കുക, നാട്ടിൽ അന്നത്തെ നിരക്കിൽ വാങ്ങുന്നതിന്റെ ചെലവുമായി താരതമ്യം ചെയ്യുക.")]),
    },
    "palakkad": {
        "en": ("Palakkad is Kerala's rice-bowl district and its gateway to Tamil Nadu through the Palakkad Gap. Coimbatore is about 55 km from Palakkad town, and some buyers compare jewellers on both sides of the border.",
               "Tamil Nadu and Kerala can show different rates on the same day, so compare the rate, the making charge and the GST on the final bill, not only the price per gram. Use the Kerala rate on this page as your reference for shops in Palakkad.",
               [("Is gold cheaper in Coimbatore than in Palakkad?", "The two states can have different daily rates. Compare the rate for the same purity, the making charge and the final bill including GST. Check the hallmark and keep the invoice."),
                ("Which rate applies in Ottapalam, Chittur and Mannarkkad?", "The same AKGSMA Kerala rate as every other district. Shops in these towns use it as the base and add their own making charge.")]),
        "ml": ("കേരളത്തിന്റെ നെല്ലറ എന്നറിയപ്പെടുന്ന പാലക്കാട് ജില്ല, പാലക്കാട് ചുരം വഴി തമിഴ്നാട്ടുമായി ബന്ധപ്പെടുന്നു. പാലക്കാട് ടൗണിൽ നിന്ന് ഏകദേശം 55 കിലോമീറ്റർ അകലെയാണ് കോയമ്പത്തൂർ; അതിർത്തിയുടെ ഇരുവശത്തെയും ജ്വല്ലറികൾ ചിലർ താരതമ്യം ചെയ്യാറുണ്ട്.",
               "ഒരേ ദിവസം തമിഴ്നാട്ടിലും കേരളത്തിലും നിരക്ക് വ്യത്യസ്തമാകാം; അതിനാൽ ഗ്രാം വില മാത്രമല്ല, നിരക്ക്, പണിക്കൂലി, ബില്ലിലെ ജിഎസ്ടി എന്നിവ താരതമ്യം ചെയ്യുക. പാലക്കാട്ടെ കടകൾക്ക് ഈ പേജിലെ കേരള നിരക്ക് അടിസ്ഥാനമാക്കുക.",
               [("കോയമ്പത്തൂരിൽ പാലക്കാടിനേക്കാൾ സ്വർണം വിലകുറവാണോ?", "രണ്ട് സംസ്ഥാനങ്ങളിലും ദിവസ നിരക്ക് വ്യത്യസ്തമാകാം. ഒരേ പരിശുദ്ധിക്കുള്ള നിരക്ക്, പണിക്കൂലി, ജിഎസ്ടി ഉൾപ്പെടെയുള്ള അന്തിമ ബിൽ എന്നിവ താരതമ്യം ചെയ്യുക. ഹാൾമാർക്ക് പരിശോധിച്ച് ബിൽ സൂക്ഷിക്കുക."),
                ("ഒറ്റപ്പാലം, ചിറ്റൂർ, മണ്ണാർക്കാട് എന്നിവിടങ്ങളിൽ ഏത് നിരക്കാണ്?", "മറ്റ് ജില്ലകളിലേതുപോലെ ഒരേ AKGSMA കേരള നിരക്ക്. ഈ പട്ടണങ്ങളിലെ കടകൾ അതിനോട് സ്വന്തം പണിക്കൂലി ചേർക്കും.")]),
    },
    "malappuram": {
        "en": ("Malappuram is one of the districts with the largest number of families who have members working in the Gulf, and bridal gold is an important part of local weddings. Calicut International Airport at Karipur is in this district. Jewellers see strong demand around weddings, Eid and the holiday months when Gulf families come home.",
               "Because purchases are often for weddings and in larger weights, a small difference in making charge adds up. Ask each shop for the percentage in writing, compare two or three quotes, and check the hallmark and HUID on every piece.",
               [("Is the rate the same in Manjeri, Tirur and Perinthalmanna?", "Yes. All towns in Malappuram district use the daily Kerala rate. The final price changes with each shop's making charge, offers and any stones or other weight in the piece."),
                ("How should I plan the budget for a wedding purchase?", "Besides the gold value, plan for the making charge and GST. Ask the shop for a worked example on the exact piece, with weight, rate, making charge and tax, before you pay a deposit.")]),
        "ml": ("ഗൾഫിൽ ജോലി ചെയ്യുന്നവരുടെ കുടുംബങ്ങൾ ഏറ്റവും കൂടുതലുള്ള ജില്ലകളിലൊന്നാണ് മലപ്പുറം; വധുവിനുള്ള സ്വർണം ഇവിടത്തെ വിവാഹങ്ങളുടെ പ്രധാന ഭാഗമാണ്. കരിപ്പൂരിലെ കോഴിക്കോട് അന്താരാഷ്ട്ര വിമാനത്താവളം ഈ ജില്ലയിലാണ്. വിവാഹം, പെരുന്നാൾ, ഗൾഫ് കുടുംബങ്ങൾ നാട്ടിലെത്തുന്ന അവധിക്കാലം എന്നിവയിൽ ജ്വല്ലറികളിൽ ആവശ്യം കൂടും.",
               "വിവാഹത്തിനും കൂടുതൽ തൂക്കത്തിലുമാണ് വാങ്ങൽ എന്നതിനാൽ പണിക്കൂലിയിലെ ചെറിയ വ്യത്യാസം പോലും വലിയ തുകയാകും. ശതമാനം എഴുതി വാങ്ങുക, രണ്ടോ മൂന്നോ കടകളിലെ വില താരതമ്യം ചെയ്യുക, ഓരോ ആഭരണത്തിലെയും ഹാൾമാർക്കും HUID-യും പരിശോധിക്കുക.",
               [("മഞ്ചേരി, തിരൂർ, പെരിന്തൽമണ്ണ എന്നിവിടങ്ങളിൽ ഒരേ നിരക്കാണോ?", "അതെ. മലപ്പുറം ജില്ലയിലെ എല്ലാ പട്ടണങ്ങളിലും ദിവസ കേരള നിരക്കാണ്. അന്തിമ വില ഓരോ കടയിലെ പണിക്കൂലി, ഇളവ്, ആഭരണത്തിലെ കല്ലിന്റെയും മറ്റും തൂക്കം എന്നിവ അനുസരിച്ച് മാറും."),
                ("വിവാഹ വാങ്ങലിന് ബജറ്റ് എങ്ങനെ പ്ലാൻ ചെയ്യണം?", "സ്വർണത്തിന്റെ വിലയ്ക്ക് പുറമേ പണിക്കൂലിയും ജിഎസ്ടിയും കരുതുക. അഡ്വാൻസ് നൽകുന്നതിന് മുമ്പ് തൂക്കം, നിരക്ക്, പണിക്കൂലി, നികുതി എന്നിവ കാണിക്കുന്ന ഒരു കണക്ക് ആ ആഭരണത്തിന്റെ പേരിൽ കടയിൽ നിന്ന് വാങ്ങുക.")]),
    },
    "alappuzha": {
        "en": ("Alappuzha is known for its backwaters, houseboats, coir and the Nehru Trophy Boat Race held each year in August. Many families in Kuttanad and the coastal belt have members working abroad. The district sits between Kochi and Kollam, and buyers often compare shops on both sides.",
               "Tourism and the boat-race season bring extra visitors, but the gold rate does not change by place or season within Kerala. Compare the making charge and the exchange value of old gold, and check that the bill states the rate used.",
               [("Should I buy gold in Alappuzha or go to Kochi?", "The rate is the same. Decide on the design range, the making charge quoted in writing and the exchange terms. If a design is stocked only in Kochi, the trip may be worth it."),
                ("Is the Alleppey gold rate the same as the Alappuzha rate?", "Yes. Alleppey is the older name of Alappuzha, and the rate on this page applies to it.")]),
        "ml": ("കായലുകൾ, ഹൗസ്ബോട്ടുകൾ, കയർ, എല്ലാ വർഷവും ഓഗസ്റ്റിൽ നടക്കുന്ന നെഹ്റു ട്രോഫി വള്ളംകളി എന്നിവയ്ക്ക് പേരുകേട്ടതാണ് ആലപ്പുഴ. കുട്ടനാട്ടിലെയും തീരമേഖലയിലെയും പല കുടുംബങ്ങൾക്കും വിദേശത്ത് ജോലിയുള്ളവരുണ്ട്. കൊച്ചിക്കും കൊല്ലത്തിനും ഇടയിലുള്ള ജില്ലയായതിനാൽ ഇരുവശത്തെയും കടകൾ ആളുകൾ താരതമ്യം ചെയ്യാറുണ്ട്.",
               "വിനോദസഞ്ചാരവും വള്ളംകളിക്കാലവും സന്ദർശകരെ കൂട്ടും; എന്നാൽ കേരളത്തിനുള്ളിൽ സ്ഥലം അനുസരിച്ചോ കാലം അനുസരിച്ചോ സ്വർണ നിരക്ക് മാറില്ല. പണിക്കൂലിയും പഴയ സ്വർണത്തിന്റെ വിലയും താരതമ്യം ചെയ്യുക; ബില്ലിൽ ഉപയോഗിച്ച നിരക്ക് രേഖപ്പെടുത്തിയിട്ടുണ്ടെന്ന് ഉറപ്പാക്കുക.",
               [("ആലപ്പുഴയിൽ വാങ്ങണോ, കൊച്ചിയിൽ പോകണോ?", "നിരക്ക് ഒന്നുതന്നെ. ഡിസൈനുകളുടെ ശേഖരം, എഴുതി നൽകുന്ന പണിക്കൂലി, മാറ്റി വാങ്ങൽ വ്യവസ്ഥകൾ എന്നിവ നോക്കി തീരുമാനിക്കുക. ഒരു ഡിസൈൻ കൊച്ചിയിൽ മാത്രമാണെങ്കിൽ യാത്ര മൂല്യമുള്ളതാകാം."),
                ("ആലപ്പുഴ സ്വർണവിലയും ആലപ്പി സ്വർണവിലയും ഒന്നാണോ?", "അതെ. ആലപ്പി എന്നത് ആലപ്പുഴയുടെ പഴയ പേരാണ്; ഈ പേജിലെ നിരക്ക് ബാധകമാണ്.")]),
    },
    "kottayam": {
        "en": ("Kottayam is in central Kerala and is known for its rubber estates, publishing and the backwaters at Kumarakom. Rubber is a major income source in the district, and gold is a common choice for savings and wedding gifts. Buyers from Idukki and Pathanamthitta often come to Kottayam town to shop.",
               "Church and temple weddings are common reasons to buy. Plan the purchase a few weeks ahead and watch the daily rate. If your date is fixed, ask whether the shop offers an advance booking scheme and read the terms carefully.",
               [("Does the rubber price affect the gold rate in Kottayam?", "No. The gold rate follows world gold prices, the dollar-rupee rate and taxes. Rubber prices can affect how much cash families have to spend, but they do not change the gold rate."),
                ("How do I compare Kottayam and Ernakulam jewellers?", "Use the same rate for both, then ask each shop for the making charge percentage, the hallmark details and the exchange terms in writing. Compare the total bill for the same weight and design.")]),
        "ml": ("റബർ തോട്ടങ്ങൾ, പ്രസിദ്ധീകരണ രംഗം, കുമരകത്തെ കായലുകൾ എന്നിവയ്ക്ക് പേരുകേട്ട മധ്യകേരള ജില്ലയാണ് കോട്ടയം. റബർ ജില്ലയിലെ പ്രധാന വരുമാന മാർഗമാണ്; സമ്പാദ്യമായും വിവാഹ സമ്മാനമായും സ്വർണം വാങ്ങുന്നത് സാധാരണമാണ്. ഇടുക്കി, പത്തനംതിട്ട എന്നിവിടങ്ങളിലുള്ളവർ പലപ്പോഴും കോട്ടയം ടൗണിൽ വാങ്ങാൻ വരാറുണ്ട്.",
               "പള്ളിയിലും ക്ഷേത്രത്തിലുമുള്ള വിവാഹങ്ങൾ വാങ്ങലിന്റെ സാധാരണ കാരണമാണ്. കുറച്ച് ആഴ്ച മുമ്പേ പ്ലാൻ ചെയ്ത് ദിവസ നിരക്ക് ശ്രദ്ധിക്കുക. തീയതി ഉറപ്പാണെങ്കിൽ കടയിൽ അഡ്വാൻസ് ബുക്കിംഗ് പദ്ധതിയുണ്ടോ എന്ന് ചോദിച്ച് വ്യവസ്ഥകൾ ശ്രദ്ധയോടെ വായിക്കുക.",
               [("റബർ വില കോട്ടയത്തെ സ്വർണവിലയെ ബാധിക്കുമോ?", "ഇല്ല. സ്വർണ നിരക്ക് അന്താരാഷ്ട്ര സ്വർണവില, ഡോളർ–രൂപ നിരക്ക്, നികുതി എന്നിവയെയാണ് പിന്തുടരുന്നത്. റബർ വില കുടുംബങ്ങളുടെ കൈയിലുള്ള പണത്തെ ബാധിച്ചേക്കാം; സ്വർണ നിരക്കിനെ അല്ല."),
                ("കോട്ടയത്തെയും എറണാകുളത്തെയും ജ്വല്ലറികൾ എങ്ങനെ താരതമ്യം ചെയ്യാം?", "രണ്ടിടത്തും ഒരേ നിരക്കാണ്; ഓരോ കടയിൽ നിന്നും പണിക്കൂലിയുടെ ശതമാനം, ഹാൾമാർക്ക് വിവരങ്ങൾ, മാറ്റി വാങ്ങൽ വ്യവസ്ഥകൾ എന്നിവ എഴുതി വാങ്ങുക. ഒരേ തൂക്കത്തിനും ഡിസൈനിനുമുള്ള മൊത്തം ബിൽ താരതമ്യം ചെയ്യുക.")]),
    },
    "idukki": {
        "en": ("Idukki is a hill district known for tea, cardamom and pepper plantations, Munnar and the Idukki dam. Towns such as Thodupuzha, Kattappana and Munnar have jewellers, and families in the hills also shop in Kottayam or Ernakulam for a wider choice.",
               "Income in plantation areas depends on spice and tea prices, so many buyers choose their time to purchase. Travel to a bigger town takes time, so check the day's rate here and phone the shop to confirm the rate and the making charge before you go.",
               [("Is the gold rate in Munnar higher than in Thodupuzha?", "No. Every town in Idukki follows the same daily Kerala rate. Only the making charge and offers can differ between shops."),
                ("Should I phone a jeweller before travelling from the hills?", "Yes. Ask for today's 22K rate, the making charge for the design you want, and whether the piece is in stock or will be ordered. That avoids a wasted trip.")]),
        "ml": ("തേയില, ഏലം, കുരുമുളക് തോട്ടങ്ങൾ, മൂന്നാർ, ഇടുക്കി അണക്കെട്ട് എന്നിവയ്ക്ക് പേരുകേട്ട മലയോര ജില്ലയാണ് ഇടുക്കി. തൊടുപുഴ, കട്ടപ്പന, മൂന്നാർ തുടങ്ങിയ പട്ടണങ്ങളിൽ ജ്വല്ലറികളുണ്ട്; കൂടുതൽ തിരഞ്ഞെടുപ്പിനായി മലയോരത്തെ കുടുംബങ്ങൾ കോട്ടയത്തോ എറണാകുളത്തോ പോകാറുമുണ്ട്.",
               "തോട്ടം മേഖലകളിലെ വരുമാനം സുഗന്ധവ്യഞ്ജനത്തിന്റെയും തേയിലയുടെയും വിലയെ ആശ്രയിക്കുന്നതിനാൽ പലരും വാങ്ങാനുള്ള സമയം തിരഞ്ഞെടുക്കും. വലിയ പട്ടണത്തിലേക്കുള്ള യാത്രയ്ക്ക് സമയമെടുക്കും; അതിനാൽ ഇവിടെ അന്നത്തെ നിരക്ക് നോക്കി, പോകുന്നതിന് മുമ്പ് കടയിൽ വിളിച്ച് നിരക്കും പണിക്കൂലിയും ഉറപ്പാക്കുക.",
               [("മൂന്നാറിൽ തൊടുപുഴയേക്കാൾ സ്വർണവില കൂടുതലാണോ?", "അല്ല. ഇടുക്കിയിലെ എല്ലാ പട്ടണങ്ങളിലും ഒരേ ദിവസ കേരള നിരക്കാണ്. കടകൾ തമ്മിൽ പണിക്കൂലിയിലും ഇളവിലും മാത്രമേ വ്യത്യാസം വരൂ."),
                ("മലയോരത്ത് നിന്ന് യാത്ര ചെയ്യും മുമ്പ് ജ്വല്ലറിയിൽ വിളിക്കണോ?", "വേണം. ഇന്നത്തെ 22K നിരക്ക്, ആവശ്യമുള്ള ഡിസൈനിന്റെ പണിക്കൂലി, ആഭരണം സ്റ്റോക്കുണ്ടോ ഓർഡർ ചെയ്യണോ എന്നിവ ചോദിക്കുക. വെറുതെയുള്ള യാത്ര ഒഴിവാക്കാം.")]),
    },
    "pathanamthitta": {
        "en": ("Pathanamthitta is in south-central Kerala and is known for Sabarimala, the Aranmula Parthasarathy Temple and a large community of families living and working abroad. Each year before Makaravilakku, the Thiruvabharanam, the sacred ornaments for Lord Ayyappa, is carried from Pandalam in this district to Sabarimala.",
               "Weddings and church and temple festivals drive local buying. Buyers often compare Pathanamthitta shops with Kottayam, Kollam and Thiruvananthapuram; the gold rate is the same everywhere in Kerala.",
               [("Which towns in Pathanamthitta have the same gold rate?", "Thiruvalla, Adoor, Ranni, Pandalam, Konni and Kozhencherry all use the same daily Kerala rate. Shops differ only in making charge and offers."),
                ("Does the Sabarimala season change the gold rate?", "No. The pilgrim season does not change the gold rate. The rate follows world prices, the dollar-rupee rate and taxes.")]),
        "ml": ("ശബരിമല, ആറന്മുള പാർത്ഥസാരഥി ക്ഷേത്രം, വിദേശത്ത് താമസിക്കുന്നവരുടെ വലിയ സമൂഹം എന്നിവയ്ക്ക് പേരുകേട്ട തെക്ക്–മധ്യ കേരള ജില്ലയാണ് പത്തനംതിട്ട. എല്ലാ വർഷവും മകരവിളക്കിന് മുമ്പ് അയ്യപ്പന്റെ തിരുവാഭരണം ഈ ജില്ലയിലെ പന്തളത്ത് നിന്ന് ശബരിമലയിലേക്ക് കൊണ്ടുപോകും.",
               "വിവാഹങ്ങളും പള്ളി–ക്ഷേത്രോത്സവങ്ങളുമാണ് പ്രാദേശിക വാങ്ങലിന് കാരണം. പത്തനംതിട്ടയിലെ കടകൾ കോട്ടയം, കൊല്ലം, തിരുവനന്തപുരം എന്നിവിടങ്ങളിലേതുമായി ആളുകൾ താരതമ്യം ചെയ്യാറുണ്ട്; കേരളത്തിൽ എല്ലായിടത്തും സ്വർണ നിരക്ക് ഒന്നുതന്നെയാണ്.",
               [("പത്തനംതിട്ടയിലെ ഏതെല്ലാം പട്ടണങ്ങളിൽ ഒരേ സ്വർണവിലയാണ്?", "തിരുവല്ല, അടൂർ, റാന്നി, പന്തളം, കോന്നി, കോഴഞ്ചേരി എന്നിവിടങ്ങളിലെല്ലാം ഒരേ ദിവസ കേരള നിരക്കാണ്. കടകൾ തമ്മിൽ പണിക്കൂലിയിലും ഇളവിലും മാത്രമാണ് വ്യത്യാസം."),
                ("ശബരിമല സീസൺ സ്വർണവിലയെ ബാധിക്കുമോ?", "ഇല്ല. തീർത്ഥാടനകാലം സ്വർണ നിരക്ക് മാറ്റില്ല. നിരക്ക് ലോകവില, ഡോളർ–രൂപ നിരക്ക്, നികുതി എന്നിവയെ പിന്തുടരുന്നു.")]),
    },
    "wayanad": {
        "en": ("Wayanad is a hill district known for coffee, pepper, tea, forests and tourism. The main towns for jewellery are Kalpetta, Sulthan Bathery and Mananthavady, and many buyers also visit Kozhikode or Kannur for a wider choice of designs.",
               "The roads between Wayanad and the coast take time, so confirm the day's rate and the making charge by phone before you travel, and carry the bills of your old gold if you plan an exchange.",
               [("Is the gold rate in Kalpetta different from Sulthan Bathery?", "No. Both use the daily Kerala rate. Check the making charge and offers with each shop."),
                ("Should I buy in Wayanad or in Kozhikode?", "The gold rate is the same. Kozhikode has more showrooms and designs, while local shops can be quicker for a simple piece. Compare written quotes before you decide.")]),
        "ml": ("കാപ്പി, കുരുമുളക്, തേയില, വനങ്ങൾ, ടൂറിസം എന്നിവയ്ക്ക് പേരുകേട്ട മലയോര ജില്ലയാണ് വയനാട്. കൽപ്പറ്റ, സുൽത്താൻ ബത്തേരി, മാനന്തവാടി എന്നിവയാണ് ജ്വല്ലറികളുള്ള പ്രധാന പട്ടണങ്ങൾ; കൂടുതൽ ഡിസൈനുകൾക്കായി പലരും കോഴിക്കോടോ കണ്ണൂരോ സന്ദർശിക്കാറുണ്ട്.",
               "വയനാടിനും തീരത്തിനും ഇടയിലുള്ള യാത്രയ്ക്ക് സമയമെടുക്കും; അതിനാൽ പോകുന്നതിന് മുമ്പ് ഫോണിൽ അന്നത്തെ നിരക്കും പണിക്കൂലിയും ഉറപ്പാക്കുക. പഴയ സ്വർണം മാറ്റി വാങ്ങാൻ ഉദ്ദേശിക്കുന്നുണ്ടെങ്കിൽ അതിന്റെ ബില്ലുകൾ കൈയിൽ കരുതുക.",
               [("കൽപ്പറ്റയിലെ സ്വർണവില സുൽത്താൻ ബത്തേരിയിലേതിൽ നിന്ന് വ്യത്യസ്തമാണോ?", "അല്ല. രണ്ടിടത്തും ദിവസ കേരള നിരക്കാണ്. പണിക്കൂലിയും ഇളവുകളും ഓരോ കടയിലും ചോദിച്ച് ഉറപ്പാക്കുക."),
                ("വയനാട്ടിൽ വാങ്ങണോ, കോഴിക്കോട്ട് പോകണോ?", "സ്വർണ നിരക്ക് ഒന്നുതന്നെ. കോഴിക്കോട്ട് കൂടുതൽ ഷോറൂമുകളും ഡിസൈനുകളും ഉണ്ട്; ലളിതമായ ആഭരണത്തിന് പ്രാദേശിക കടകൾ വേഗത്തിലാകാം. തീരുമാനിക്കും മുമ്പ് എഴുതിയ വില താരതമ്യം ചെയ്യുക.")]),
    },
    "kasaragod": {
        "en": ("Kasaragod is the northernmost district of Kerala, with Kannada and Tulu-speaking communities near the Karnataka border and Bekal Fort on the coast. Many families have members working in the Gulf. Mangaluru in Karnataka is about 50 km from Kasaragod town, so some buyers compare shops there.",
               "Karnataka and Kerala can show different daily rates, so compare the rate for the same purity, the making charge and the final bill including GST. Use the Kerala rate on this page as your reference in Kasaragod, Kanhangad and Uppala.",
               [("Is Mangaluru's gold rate the same as Kasaragod's?", "Not always. Karnataka has its own daily rates, which can differ from Kerala's. Compare the same purity and the final bill, including making charge and GST."),
                ("Which rate applies in Kanhangad and Nileshwar?", "The same daily Kerala rate as the rest of the state. Only the making charge and offers differ by shop.")]),
        "ml": ("കർണാടക അതിർത്തിയോട് ചേർന്ന് കന്നഡ, തുളു സംസാരിക്കുന്ന സമൂഹങ്ങളും തീരത്ത് ബേക്കൽ കോട്ടയുമുള്ള കേരളത്തിന്റെ ഏറ്റവും വടക്കേ ജില്ലയാണ് കാസർഗോഡ്. പല കുടുംബങ്ങൾക്കും ഗൾഫിൽ ജോലിയുള്ളവരുണ്ട്. കർണാടകയിലെ മംഗളൂരു കാസർഗോഡ് ടൗണിൽ നിന്ന് ഏകദേശം 50 കിലോമീറ്റർ അകലെയാണ്; ചിലർ അവിടത്തെ കടകളും താരതമ്യം ചെയ്യാറുണ്ട്.",
               "കർണാടകയിലും കേരളത്തിലും ദിവസ നിരക്ക് വ്യത്യസ്തമാകാം; അതിനാൽ ഒരേ പരിശുദ്ധിക്കുള്ള നിരക്ക്, പണിക്കൂലി, ജിഎസ്ടി ഉൾപ്പെടെയുള്ള അന്തിമ ബിൽ എന്നിവ താരതമ്യം ചെയ്യുക. കാസർഗോഡ്, കാഞ്ഞങ്ങാട്, ഉപ്പള എന്നിവിടങ്ങളിൽ ഈ പേജിലെ കേരള നിരക്ക് അടിസ്ഥാനമാക്കുക.",
               [("മംഗളൂരുവിലെ സ്വർണവില കാസർഗോഡിലേതുതന്നെയാണോ?", "എപ്പോഴും അല്ല. കർണാടകയ്ക്ക് സ്വന്തം ദിവസ നിരക്കുണ്ട്; അത് കേരളത്തിലേതിൽ നിന്ന് വ്യത്യസ്തമാകാം. ഒരേ പരിശുദ്ധിയും പണിക്കൂലി, ജിഎസ്ടി ഉൾപ്പെടെയുള്ള അന്തിമ ബില്ലും താരതമ്യം ചെയ്യുക."),
                ("കാഞ്ഞങ്ങാട്, നീലേശ്വരം എന്നിവിടങ്ങളിൽ ഏത് നിരക്കാണ്?", "സംസ്ഥാനത്തെ മറ്റിടങ്ങളിലേതുപോലെ ഒരേ ദിവസ കേരള നിരക്ക്. പണിക്കൂലിയും ഇളവുകളും ഓരോ കടയിലും വ്യത്യാസപ്പെടും.")]),
    },
}


# Verified local facts with their sources, only for districts where reliable published facts exist.
# slug -> lang -> (text, [(source name, url)])
_SRC_NM = "https://www.thenewsminute.com/kerala/three-india-s-wealthiest-jewelers-hail-kerala-s-hardly-surprising-30433"
_SRC_WIKI = "https://en.wikipedia.org/wiki/Gold_business_in_Thrissur"
LOCAL_FACTS = {
    "thrissur": {
        "en": ("According to a published estimate quoted on Wikipedia, Thrissur city has about 3,000 gold ornament manufacturing units employing around 40,000 people, and most of Kerala’s gold jewellery is made within about 25 km of the city, in places such as Cherpu, Ollur, Velur and Ammadam. The News Minute reports that Kalyan Jewellers opened its first gold store in Thrissur in 1993.",
               [("Wikipedia: Gold business in Thrissur", _SRC_WIKI), ("The News Minute", _SRC_NM)]),
        "ml": ("വിക്കിപീഡിയയിൽ ഉദ്ധരിച്ച ഒരു കണക്ക് പ്രകാരം തൃശൂർ നഗരത്തിൽ ഏകദേശം 3,000 സ്വർണാഭരണ നിർമാണ യൂണിറ്റുകളുണ്ട്; അവയിൽ ഏകദേശം 40,000 പേർ ജോലി ചെയ്യുന്നു. കേരളത്തിലെ സ്വർണാഭരണങ്ങളിൽ ഭൂരിഭാഗവും തൃശൂരിൽ നിന്ന് ഏകദേശം 25 കിലോമീറ്റർ ചുറ്റളവിലാണ് (ചേർപ്പ്, ഒല്ലൂർ, വേലൂർ, അമ്മാടം തുടങ്ങിയ സ്ഥലങ്ങളിൽ) നിർമിക്കുന്നത്. കല്യാൺ ജൂവലേഴ്സ് ആദ്യത്തെ സ്വർണക്കട തുറന്നത് 1993-ൽ തൃശൂരിലാണെന്ന് ദി ന്യൂസ് മിനിറ്റ് റിപ്പോർട്ട് ചെയ്യുന്നു.",
               [("വിക്കിപീഡിയ", _SRC_WIKI), ("ദി ന്യൂസ് മിനിറ്റ്", _SRC_NM)]),
    },
    "kozhikode": {
        "en": ("Kozhikode is where Malabar Gold & Diamonds began. The News Minute reports that its founder, M P Ahammed, entered the jewellery business in Kozhikode in 1993, after running a spice and copra trade from 1981.",
               [("The News Minute", _SRC_NM)]),
        "ml": ("മലബാർ ഗോൾഡ് ആൻഡ് ഡയമണ്ട്സ് തുടങ്ങിയത് കോഴിക്കോട്ടാണ്. സ്ഥാപകൻ എം.പി. അഹമ്മദ് 1981 മുതൽ സുഗന്ധവ്യഞ്ജന, കൊപ്ര വ്യാപാരം നടത്തിയ ശേഷം 1993-ൽ കോഴിക്കോട്ട് ആഭരണ രംഗത്തേക്ക് വന്നതായി ദി ന്യൂസ് മിനിറ്റ് റിപ്പോർട്ട് ചെയ്യുന്നു.",
               [("ദി ന്യൂസ് മിനിറ്റ്", _SRC_NM)]),
    },
    "alappuzha": {
        "en": ("Alappuzha has one of Kerala’s oldest jewellery names. The News Minute reports that K. Bhima Bhattar opened what it describes as Kerala’s first ready-made gold jewellery shop in Alappuzha in 1925; the business grew into Bhima Jewellers.",
               [("The News Minute", _SRC_NM)]),
        "ml": ("കേരളത്തിലെ ഏറ്റവും പഴക്കമുള്ള ആഭരണ ബ്രാൻഡുകളിലൊന്ന് ആലപ്പുഴയിൽ നിന്നാണ്. കേരളത്തിലെ ആദ്യത്തെ റെഡിമെയ്ഡ് സ്വർണാഭരണക്കട കെ. ഭീമ ഭട്ടർ 1925-ൽ ആലപ്പുഴയിൽ തുറന്നതായും അത് പിന്നീട് ഭീമ ജൂവലേഴ്സ് ആയി വളർന്നതായും ദി ന്യൂസ് മിനിറ്റ് റിപ്പോർട്ട് ചെയ്യുന്നു.",
               [("ദി ന്യൂസ് മിനിറ്റ്", _SRC_NM)]),
    },
}

# District gold history (added Dec 2026). Each entry: paragraph and sources. No entry where no solid record was found.
_W = "https://en.wikipedia.org/wiki/"
LOCAL_FACTS.update({
    "kochi": {
        "en": ("Ernakulam district has a very old link with gold. Gold coins of Roman emperors, including Nero and Hadrian, have been excavated at Valluvally in Kottuvally panchayat.",
               [("Wikipedia: Valluvalli", _W + "Valluvalli")]),
        "ml": ("എറണാകുളം ജില്ലയ്ക്ക് സ്വർണവുമായി വളരെ പഴയ ബന്ധമുണ്ട്. കോട്ടുവള്ളി പഞ്ചായത്തിലെ വള്ളുവള്ളിയിൽനിന്ന് നീറോ, ഹാഡ്രിയൻ തുടങ്ങിയ റോമൻ ചക്രവർത്തിമാരുടെ സ്വർണനാണയങ്ങൾ കണ്ടെടുത്തിട്ടുണ്ട്.",
               [("വിക്കിപീഡിയ", _W + "Valluvalli")])},
    "thiruvananthapuram": {
        "en": ("In 2011, vaults of the Sree Padmanabhaswamy Temple were opened on the orders of the Supreme Court and found to hold a great collection of gold coins, ornaments and precious stones. In 2020 the court upheld the Travancore royal family's right to manage the temple.",
               [("Wikipedia: Temple treasure", _W + "Padmanabhaswamy_Temple_treasure"), ("Al Jazeera", "https://www.aljazeera.com/news/2020/7/14/indian-royal-family-to-keep-control-of-temple-with-20bn-riches")]),
        "ml": ("സുപ്രീം കോടതിയുടെ നിർദേശപ്രകാരം 2011-ൽ ശ്രീ പത്മനാഭസ്വാമി ക്ഷേത്രത്തിലെ നിലവറകൾ തുറന്നപ്പോൾ സ്വർണനാണയങ്ങളുടെയും ആഭരണങ്ങളുടെയും രത്നങ്ങളുടെയും വലിയ ശേഖരം കണ്ടെത്തി. ക്ഷേത്രഭരണത്തിൽ തിരുവിതാംകൂർ രാജകുടുംബത്തിനുള്ള അവകാശം 2020-ൽ കോടതി ശരിവച്ചു.",
               [("വിക്കിപീഡിയ", _W + "Padmanabhaswamy_Temple_treasure"), ("അൽ ജസീറ", "https://www.aljazeera.com/news/2020/7/14/indian-royal-family-to-keep-control-of-temple-with-20bn-riches")])},
    "wayanad": {
        "en": ("Wayanad had a gold rush in British times. Planters noticed old gold workings in the 1860s, and after a hopeful expert report in 1879, British and Indian mining companies poured into the Wayanad and Nilgiri region. The mines did not pay, and the rush collapsed.",
               [("The Wire", "https://thewire.in/culture/pandalur-devala-gold-rush-british-mining"), ("Deccan Chronicle", "https://deccanchronicle.com/nation/in-other-news/210117/wayanad-sits-on-gold-mine.html")]),
        "ml": ("ബ്രിട്ടീഷ് കാലത്ത് വയനാട് ഒരു സ്വർണവേട്ടയ്ക്ക് സാക്ഷിയായി. 1860-കളിൽ തോട്ടമുടമകൾ പഴയ സ്വർണഖനനത്തിന്റെ അടയാളങ്ങൾ ശ്രദ്ധിച്ചു. 1879-ലെ അനുകൂലമായ ഒരു വിദഗ്ധ റിപ്പോർട്ടിനു ശേഷം ബ്രിട്ടീഷ്, ഇന്ത്യൻ ഖനന കമ്പനികൾ വയനാട്-നീലഗിരി മേഖലയിലെത്തി. ഖനികൾ ലാഭകരമാകാതെ വന്നതോടെ ആ ആവേശം തകർന്നു.",
               [("ദി വയർ", "https://thewire.in/culture/pandalur-devala-gold-rush-british-mining"), ("ഡെക്കാൻ ക്രോണിക്കിൾ", "https://deccanchronicle.com/nation/in-other-news/210117/wayanad-sits-on-gold-mine.html")])},
    "malappuram": {
        "en": ("The Chaliyar river at Nilambur has long been known for gold in its sand. William Logan's Malabar Manual records that the river was also called Kanakavahini, the channel of gold, and Suvarna Nadi, the golden river, and describes people panning for it. Some still do, although sifting inside reserve forest is illegal and has led to arrests.",
               [("Onmanorama: River of gold", "https://www.onmanorama.com/travel/kerala/2019/02/24/tracing-the-river-of-gold-across-nilambur.html"), ("Onmanorama: 2025 arrests", "https://www.onmanorama.com/news/kerala/2025/12/29/illegal-gold-sifting-arrest-nilambur.amp.html")]),
        "ml": ("നിലമ്പൂരിലെ ചാലിയാർ പുഴയുടെ മണലിൽ സ്വർണമുണ്ടെന്നത് പണ്ടുമുതലേ അറിയപ്പെടുന്നു. പുഴയെ കനകവാഹിനി, സുവർണ നദി എന്നീ പേരുകളിലും വിളിച്ചിരുന്നതായും ആളുകൾ മണൽ അരിച്ച് സ്വർണമെടുത്തിരുന്നതായും വില്യം ലോഗന്റെ മലബാർ മാനുവലിൽ പറയുന്നു. ഇന്നും ചിലർ ഇത് ചെയ്യുന്നുണ്ട്; എന്നാൽ സംരക്ഷിത വനത്തിനുള്ളിലെ മണലരിക്കൽ നിയമവിരുദ്ധമാണ്, അറസ്റ്റും ഉണ്ടായിട്ടുണ്ട്.",
               [("ഓൺമനോരമ: സ്വർണനദി", "https://www.onmanorama.com/travel/kerala/2019/02/24/tracing-the-river-of-gold-across-nilambur.html"), ("ഓൺമനോരമ: 2025-ലെ അറസ്റ്റ്", "https://www.onmanorama.com/news/kerala/2025/12/29/illegal-gold-sifting-arrest-nilambur.amp.html")])},
    "palakkad": {
        "en": ("Attappadi in Palakkad district, like the neighbouring Nilambur valley, is known for natural gold. The area's gold has drawn geological study, though it is not a commercial mining centre.",
               [("Wikipedia: Attappadi", _W + "Attappadi")]),
        "ml": ("അയൽപ്രദേശമായ നിലമ്പൂർ താഴ്‌വര പോലെ, പാലക്കാട് ജില്ലയിലെ അട്ടപ്പാടിയും പ്രകൃതിദത്ത സ്വർണത്തിന് അറിയപ്പെടുന്നു. ഇവിടത്തെ സ്വർണസാന്നിധ്യം ഭൂശാസ്ത്ര പഠനങ്ങൾക്ക് വിഷയമായിട്ടുണ്ട്; എന്നാൽ ഇതൊരു വാണിജ്യ ഖനന കേന്ദ്രമല്ല.",
               [("വിക്കിപീഡിയ", _W + "Attappadi")])},
    "kannur": {
        "en": ("Around 1847, a large hoard of Roman gold coins was found near Kottayam, a place in present-day Kannur district (not Kottayam district). It is counted among the largest finds of Roman coins in southern India.",
               [("Wikipedia: Kottayam coin hoard", _W + "Kottayam_coin_hoard")]),
        "ml": ("ഇന്നത്തെ കണ്ണൂർ ജില്ലയിലെ കോട്ടയം എന്ന സ്ഥലത്തിനടുത്തുനിന്ന് (കോട്ടയം ജില്ലയല്ല) 1847-ഓടെ റോമൻ സ്വർണനാണയങ്ങളുടെ വലിയൊരു നിധി കണ്ടെത്തി. ദക്ഷിണേന്ത്യയിലെ ഏറ്റവും വലിയ റോമൻ നാണയശേഖരങ്ങളിലൊന്നായി ഇതിനെ കണക്കാക്കുന്നു.",
               [("വിക്കിപീഡിയ", _W + "Kottayam_coin_hoard")])},
    "pathanamthitta": {
        "en": ("Pathanamthitta is home to the Thiruvabharanam, the sacred gold ornaments of Lord Ayyappa. They are kept at Pandalam Palace and carried in procession to Sabarimala every January for the Makaravilakku festival.",
               [("Wikipedia: Thiruvabharanam", _W + "Thiruvabharanam"), ("Onmanorama", "https://www.onmanorama.com/news/kerala/2025/01/13/thiruvabharanam-procession-sets-off-sabarimala.html")]),
        "ml": ("അയ്യപ്പന്റെ തിരുവാഭരണം എന്ന പവിത്രമായ സ്വർണാഭരണങ്ങൾ പത്തനംതിട്ട ജില്ലയിലാണ്. പന്തളം കൊട്ടാരത്തിൽ സൂക്ഷിക്കുന്ന ഇവ എല്ലാ ജനുവരിയിലും മകരവിളക്ക് ഉത്സവത്തിന് ഘോഷയാത്രയായി ശബരിമലയിലേക്ക് കൊണ്ടുപോകുന്നു.",
               [("വിക്കിപീഡിയ", _W + "Thiruvabharanam"), ("ഓൺമനോരമ", "https://www.onmanorama.com/news/kerala/2025/01/13/thiruvabharanam-procession-sets-off-sabarimala.html")])},
    "kottayam": {
        "en": ("Roman coins have been found at Poonjar in Kottayam district, one of several places in Kerala where they have turned up. Such finds point to Kerala's old role as a trading hub.",
               [("Wikipedia: Roman coin finds", _W + "Kottayam_coin_hoard")]),
        "ml": ("കോട്ടയം ജില്ലയിലെ പൂഞ്ഞാറിൽനിന്ന് റോമൻ നാണയങ്ങൾ കണ്ടെത്തിയിട്ടുണ്ട്. കേരളത്തിൽ അത്തരം നാണയങ്ങൾ ലഭിച്ച പല സ്ഥലങ്ങളിലൊന്നാണിത്. പഴയകാലത്ത് കേരളം ഒരു പ്രധാന വ്യാപാര കേന്ദ്രമായിരുന്നു എന്നതിന്റെ സൂചനയാണ് ഈ കണ്ടെത്തലുകൾ.",
               [("വിക്കിപീഡിയ", _W + "Kottayam_coin_hoard")])},
})
