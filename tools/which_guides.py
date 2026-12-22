"""Which-venue content, run by hand (not on deploy). Idempotent.
Updates venue facts re-read from the venues' own websites on 22 December 2026, adds "Is it right for you?" to every
venue page, "Which should you choose?" to every hub, rebuilds the licence, rooms and exclusive-use guides,
and writes guides/which-sussex-wedding-venue.html. Every fact is from a venue's own site."""
import glob, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refine as R
S = R.SITE; E = lambda s: html.escape(str(s), quote=False); DAY = "22 December 2026"
rd = lambda p: open(os.path.join(S, p), encoding="utf-8").read()
def wr(p, h): open(os.path.join(S, p), "w", encoding="utf-8").write(h)

# facts re-read on 22 December 2026
U = {
"herstmonceux-castle": {"Ceremony": "Ceremony rooms for 30 to 180 guests; the castle is on the government's list of approved venues"},
"horsted-place": {"Ceremony": "On the government's list of approved venues; ceremony spaces include the Library, the Garden Room and the Summerhouse", "Rooms": "17 rooms and suites"},
"cowdray": {"Ceremony": "The Walled Garden is on the government's list of approved venues"},
"haylands-barn": {"Guests": "Up to 200 seated, or about 150 with a large dance floor and band", "Ceremony": "Approved for civil marriages and partnerships, in the barn or outside (£300 ceremony fee)", "Outdoor ceremonies": "Yes", "Food and drink": "Any caterer and your own bar, with no corkage", "Exclusive use": "Yes, from Friday morning to Sunday morning", "Finish time": "Music and bar stop at 11.30pm, guests leave by midnight", "Season": "April to October", "Price guide": "£6,400 dry hire in 2027 and 2028, Monday to Saturday"},
"gote-barn": {"Guests": "145 seated, 180 standing", "Ceremony": "Not licensed for legal ceremonies; informal ceremonies are welcome", "Food and drink": "Any caterer and your own bar team", "Rooms": "None on site; Lewes has hotels", "Season": "End of April to September (the barn is unheated)"},
"selden-barns": {"Food and drink": "Four partner caterers to choose from", "Ceremony": "Three licensed spaces: the Old Ceremony Barn for up to 100, and two outdoor areas for up to 200", "Price guide": "Venue hire from £4,650 off-peak; evening-only from £1,500 in 2027"},
"long-furlong-barn": {"Guests": "130 seated, 200 standing in the evening", "Ceremony": "Licensed indoors in the Cartshed (130) and outdoors at the oak arch (130)", "Outdoor ceremonies": "Yes", "Food and drink": "Choose from a list of trusted caterers; the bar is run in-house", "Exclusive use": "Yes, from 10am on the day"},
"southend-barns": {"Ceremony": "Licensed for civil ceremonies and partnerships in the Dairy Barn", "Finish time": "Music stops at 11.30pm, guests leave by midnight"},
"southlands-barn": {"Food and drink": "Depends on the package: recommended caterers, any caterer (a £500 fee if they are not on the list), or catering included", "Price guide": "From £3,495 in 2027, or from £15,430 with catering for 70"},
"south-lodge": {"Guests": "Up to 180 in the Gladstone room; 10 to 50 in the Disraeli room", "Ceremony": "Civil ceremonies indoors for up to 180, 80 or 50, or outdoors at the Pavilion for up to 180", "Outdoor ceremonies": "Yes", "Rooms": "96 rooms and suites"},
"east-sussex-national": {"Rooms": "104 bedrooms"},
"wadhurst-castle": {"Guests": "From 2 to 130; the Carriage Barn holds up to 106", "Ceremony": "Licensed in the Drawing Room, the Winter Garden, the Carriage Barn and the garden", "Food and drink": "Four recommended caterers, and your own drinks with no corkage", "Rooms": "A three-bedroom cottage and a woodland lodge, hired separately", "Exclusive use": "Yes, for every wedding", "Season": "The castle from May to November; the Carriage Barn from January to April"},
"devils-dyke-farm": {"Food and drink": "In-house catering, or other caterers they recommend; the bar is theirs", "Rooms": "A four-bedroom farmhouse and a log cabin, hired separately", "Price guide": "£5,500 midweek in May 2027, up to £11,700 for the August bank holiday"},
"harbour-hotel-brighton": {"Price guide": "£2,000 for 40 guests, January to March 2027"},
"amberley-castle": {"Price guide": "From £2,000 for an intimate ceremony, £15,000 for a day wedding and £25,000 for exclusive use"},
"bolney-wine-estate": {"Rooms": "None on site", "Price guide": "Restaurant hire without catering, £30 a person"},
"bignor-park": {"Food and drink": "Approved caterers and marquee companies; you can bring a licensed bar company"},
}
KF = {"haylands-barn": [("Guests", "Up to 200"), ("Ceremony", "Licensed"), ("Food", "Any caterer"), ("Stay", "No rooms on site")],
 "gote-barn": [("Guests", "Up to 180"), ("Food", "Any caterer"), ("Stay", "No rooms on site")],
 "long-furlong-barn": [("Guests", "Up to 200"), ("Ceremony", "Licensed"), ("Stay", "Rooms on site")],
 "south-lodge": [("Guests", "Up to 180"), ("Ceremony", "Civil ceremonies"), ("Stay", "96 rooms")],
 "wadhurst-castle": [("Guests", "Up to 130"), ("Ceremony", "Licensed"), ("Food", "Four caterers")],
 "southend-barns": None}
FLAG = {"haylands-barn": dict(cap=200, licence=1, exclusive=1, outdoor=1), "gote-barn": dict(cap=180), "long-furlong-barn": dict(cap=200, licence=1, outdoor=1),
 "southend-barns": dict(licence=1), "south-lodge": dict(cap=180, licence=1, outdoor=1), "wadhurst-castle": dict(cap=130, licence=1, rooms=1, exclusive=1)}
BODY = {"gote-barn": [("The barn seats up to 150, or takes 200 for a standing reception or party.", "The barn seats up to 145, or takes 180 for a standing reception or party."), ("from the end of April to early October because", "from the end of April to September because"), ("from late April to early October", "from late April to September"), ("150 seated, 200 standing", "145 seated, 180 standing")],
 "selden-barns": [("Food comes from Ren&#x27;s Kitchen, the venue&#x27;s catering partner.", "You choose from four partner caterers.")],
 "wadhurst-castle": [("In summer, ceremonies move outside to a pavilion in the walled garden for up to 150.", "The Carriage Barn is licensed too, and in summer you can marry in the garden."), ("The castle seats 100 for the wedding breakfast and takes 120 for a drinks reception. With a marquee, both go up to 150.", "The venue takes parties of 2 up to 130. The Carriage Barn holds up to 106 for a wedding breakfast and reception."), ("<li>A marquee lifts the guest list to 150.</li>", "<li>Weddings of up to 30, Monday to Wednesday, have a package of their own.</li>"), ("wedding breakfast for 100 in the castle or 150 with a marquee", "weddings for 2 to 130 guests, four caterers and no corkage")]}
# (choose it if, think twice if, one line for the hubs)
J = {
"amberley-castle": (["You want a real castle to yourselves, with the food and wine arranged for you.", "You're planning something tiny: intimate ceremonies start from £2,000."], ["Your budget is tight. Day weddings start from £15,000 and exclusive use from £25,000.", "You need a firm guest limit now. The website doesn't give one."], "a castle to yourselves, with prices published from the start"),
"bignor-park": (["You want an outdoor ceremony with 150 seats, at the Greek Loggia.", "You want time to set up: there is one wedding per weekend, with two days before and after."], ["You have a caterer in mind who isn't on the approved list.", "You're marrying in winter. The season is April to October."], "an outdoor ceremony for 150 and days to set up"),
"bolney-wine-estate": (["You want the vines through the window. The restaurant seats 120 and has a large balcony over the vineyard.", "You'd like the choice between the restaurant's food and your own caterer."], ["You want guests to stay on site. There are no rooms.", "You want a legal ceremony there. The website doesn't mention a licence, so ask."], "a seated meal for 120 looking over the vines"),
"buxted-park": (["You want guests under one roof, with 43 bedrooms at group rates.", "Your list grows in the evening: 120 for the day and 200 at night."], ["You want your own caterer. Food is in-house.", "You need the licence confirmed. It isn't stated on the weddings page."], "120 for the day, 200 in the evening and 43 bedrooms"),
"cowdray": (["You want a private house in 110 acres of Capability Brown gardens, or a walled garden beside the ruins.", "You want family close by, in the house, the B&B or the estate cottages."], ["You need guest numbers before you enquire. They aren't on the website."], "a choice of a grand house or a walled garden"),
"devils-dyke-farm": (["You want the view: the South Downs, Brighton and the sea.", "You want clear prices. 2027 and 2028 are published by month and by day."], ["You want to be indoors in winter. Prices run from May to September.", "You'd rather bring your own bar. The farm runs it."], "the widest view, close to Brighton"),
"east-sussex-national": (["You have a very long guest list: it seats up to 330.", "You need your own caterer for a multicultural wedding. There is a package for that."], ["You want a small, old building. This is a golf and spa resort with 104 bedrooms."], "the biggest guest lists, up to 330"),
"firle-place": (["You want a historic house to yourselves, with a legal ceremony indoors or out.", "You want a church too: St Peter's is next door."], ["You want guests to sleep on site. The website doesn't mention rooms.", "You need a guest limit now. Ask, because none is published."], "a stately home with a legal ceremony inside or out"),
"fitzleroi-barn": (["You want time to set up. The barn is yours from the day before.", "You want to bring your own drinks, with no corkage."], ["You need many beds on site. There is one, the Hayloft."], "the barn from the day before, and no corkage"),
"gote-barn": (["You want a blank canvas: any caterer, and your own bar team.", "You're bringing 145 or fewer to the meal."], ["You want the legal ceremony there. It isn't licensed, so you'd marry at a register office first.", "You're marrying between October and mid April. The barn isn't heated."], "a dry-hire barn near Lewes, if you do the legal part elsewhere"),
"harbour-hotel-brighton": (["You're keeping it to about 40 and want a price. The winter 2027 offer is £2,000, meal included.", "You want the sea in the photographs."], ["You want the whole place. You get the Marine Room, not the hotel."], "a small wedding by the sea on a clear budget"),
"haylands-barn": (["You want to choose everything yourselves. Any caterer, your own bar, no corkage.", "You have up to 200 guests and want one price for any day from Monday to Saturday."], ["You want it done for you. This is dry hire, so furniture and loos are booked separately.", "You want rooms on site, or a winter date."], "up to 200 guests, any caterer and one published price"),
"herstmonceux-castle": (["You want a moated castle with room for 180 in the ballroom.", "You want a choice of ceremony rooms, from 30 seats to 180."], ["You want your own caterer. The website doesn't state a policy, so ask."], "a castle ballroom for 180"),
"horsted-place": (["You want a small Victorian country house hotel in its own gardens.", "You might take the whole place. An exclusive-use package is offered."], ["You have a long guest list. The website lists 17 rooms and suites, and doesn't give a wedding limit."], "a smaller country house hotel you can take over"),
"kingscote-estate": (["You want a vineyard with a legal ceremony on site, in the Tithe Barn.", "You have about 100 for the meal."], ["You have more than 100 to seat.", "You want your own caterer. The policy isn't stated, so ask."], "a licensed barn on a wine estate, for 100"),
"leonardslee-gardens-house": (["You want a whole weekend, with ten bedrooms sleeping 20.", "Food matters most: dinner at Restaurant Interlude is part of it."], ["You have more than 70 for the meal, or 100 in the evening.", "You want the legal ceremony arranged. Couples do that themselves."], "a whole weekend for a small party"),
"long-furlong-barn": (["You have up to 130 for the meal and want room for 200 in the evening.", "You want the choice of a barn or an outdoor arch for the legal ceremony."], ["You want any caterer you like. You choose from their list.", "You want to set up the night before. Full-day hire starts at 10am."], "130 for the day, 200 at night, licensed indoors and out"),
"michelham-priory": (["You want history: a Tudor house, an Elizabethan barn and gardens, all licensed.", "You want to save. You can share with day visitors until 5pm instead of paying for exclusive use."], ["You want a late night. Music stops at 11pm.", "You want rooms on site. There are none."], "a priory and an Elizabethan barn for 130"),
"pelham-house": (["You want a town wedding, in the middle of Lewes.", "You want 36 bedrooms upstairs."], ["You want an outdoor ceremony. The licensed rooms are the Panelled and Terrace rooms.", "You want your own caterer."], "a town house in Lewes with 36 bedrooms"),
"plumpton-racecourse": (["You want something nobody else has done, with the ceremony in the Paddock.", "You want packages that include the meal."], ["You want guests to sleep on site. The website doesn't mention rooms."], "a racecourse to yourselves for the day"),
"rathfinny-wine-estate": (["You're marrying in 2028 or later and want one of the best known English vineyards."], ["You're marrying in 2027. It isn't taking bookings while building work goes on, but you can register interest from 2028."], "2028 weddings onwards; it isn't booking 2027"),
"selden-barns": (["You want most of the family on site: it sleeps 24, with space for 22 more on request.", "You want the ceremony outside, with room for up to 200."], ["You have your own caterer. You choose from four partners.", "You want more than 100 at an indoor ceremony."], "24 beds and two outdoor ceremony areas"),
"south-lodge": (["You have up to 180 guests and don't want to rely on the weather. The indoor room holds as many as the outdoor pavilion.", "You want everyone to stay. There are 96 rooms and suites."], ["You want the place to yourselves. It's a working hotel and spa."], "up to 180, indoors or out, with 96 rooms"),
"southend-barns": (["You want one team to handle it, with in-house chefs and a kitchen garden.", "You want family on site: it sleeps up to 22 adults and 2 children in summer."], ["You want your own caterer.", "You're marrying in winter and need the beds. The bell tents are April to September."], "in-house food and bell tents in the meadow"),
"southlands-barn": (["You want to pick how much is done for you, from £3,495 to a package with the catering included.", "You're marrying in winter. It's open all year."], ["You have more than 150 at the ceremony or 170 in total.", "You want rooms on site. There's a shuttle to hotels instead."], "all-year weddings with a choice of three packages"),
"wadhurst-castle": (["You want a castle that's always yours alone, for anything from 2 to 130 guests.", "You want to bring your own wine. There's no corkage."], ["You want everyone to stay. There's one three-bedroom cottage and a lodge.", "You want the castle rooms in winter. From December to April ask about the Carriage Barn."], "a castle for 2 to 130, with no corkage"),
}
ANSWERED = [("Ceremony", r"licensed for civil"), ("Guests", r"How many guests"), ("Finish time", r"What time does the music"), ("Food and drink", r"own caterer"), ("Rooms", r"any rooms on site"), ("Exclusive use", r"exclusive to us")]
ORDER = ["Guests", "Price guide", "Ceremony", "Outdoor ceremonies", "Food and drink", "Rooms", "Exclusive use", "Finish time", "Season"]
QMAP = [("Ceremony", "Can you get married at"), ("Guests", "How many guests can"), ("Rooms", "Is there accommodation at"), ("Food and drink", "Can you bring your own caterer to"), ("Exclusive use", "exclusive use?")]

def venue(slug):
    p = f"venues/{slug}.html"; h = rd(p); name = html.unescape(re.search(r"<h1>([^<]*)</h1>", h).group(1))
    dl = re.search(r"<dl>(.*?)</dl>", h, re.S); d = dict(re.findall(r"<dt>([^<]*)</dt><dd>(.*?)</dd>", dl.group(1), re.S)) if dl else {}
    d = {k: html.unescape(re.sub("<[^>]+>", "", v)) for k, v in d.items()}
    if slug in U:
        d.update(U[slug])
        for a, b in BODY.get(slug, []): h = h.replace(a, b)
        new = "<dl>" + "".join(f"<dt>{k}</dt><dd>{E(d[k])}</dd>" for k in ORDER if k in d) + "</dl>"
        h = re.sub(r"<dl>.*?</dl>", lambda m: new, h, count=1, flags=re.S)
        h = h.replace("checked 11 October 2026", f"checked {DAY}").replace("own website, checked October 2026", "own website, checked December 2026")
        if KF.get(slug): h = re.sub(r'<ul class="keyfacts">.*?</ul>', lambda m: '<ul class="keyfacts">' + "".join(f"<li><span>{a}</span><b>{b}</b></li>" for a, b in KF[slug]) + "</ul>", h, count=1, flags=re.S)
        for k, pat in ANSWERED:
            if k in d: h = re.sub(r"<li>[^<]*(?:%s)[^<]*</li>" % pat, "", h)
        for k, q in QMAP:
            if k in U[slug]: h = re.sub(r'(<div class="qa"><h3>[^<]*%s[^<]*</h3><p>)[^<]*(</p>)' % re.escape(q), lambda m: m.group(1) + E(d[k]) + "." + m.group(2), h)
        if slug == "haylands-barn" and "Can you get married at Haylands" not in h:
            h = h.replace('questions couples ask</h2><div class="faq">', 'questions couples ask</h2><div class="faq"><div class="qa"><h3>How much does Haylands Barn cost?</h3><p>Dry hire is £6,400 from Monday to Saturday. The barn puts a wedding for 80 guests at about £7,830 and one for 200 at about £8,586 once tables, chairs and loos are added, before food and drink.</p></div><div class="qa"><h3>Can you get married at Haylands Barn?</h3><p>Yes, it is approved for civil ceremonies in the barn or outside, for a £300 fee.</p></div>', 1)
    yes, no, _ = J[slug]
    sec = (f'<section id="right-for-you"><h2>Is {E(name)} right for you?</h2><h3>Choose it if</h3><ul class="dots">' + "".join(f"<li>{E(x)}</li>" for x in yes)
           + '</ul><h3>Think twice if</h3><ul class="dots">' + "".join(f"<li>{E(x)}</li>" for x in no)
           + '</ul><p><a class="textlink" href="../guides/which-sussex-wedding-venue.html">Compare it with every venue in Sussex</a></p></section>\n')
    h = re.sub(r'<section id="right-for-you">.*?</section>\n', "", h, flags=re.S)
    h = h.replace("<section><h2>What the venue includes", sec + "<section><h2>What the venue includes", 1) if "<h2>What the venue includes" in h else h.replace('<section class="ask">', sec + '<section class="ask">', 1)
    assert "right-for-you" in h, slug
    wr(p, h); r = R.facts(h, slug); return r

def cards():
    chips = lambda f: [f"Up to {f['cap']} guests" if int(f["cap"]) else "Capacity on request"] + [t for k, t in (("licence", "Ceremony licence"), ("rooms", "Rooms on site"), ("exclusive", "Exclusive use"), ("own", "Own caterer allowed")) if int(f[k])]
    def fix(slug, tag):
        f = dict(re.findall(r'data-(cap|licence|rooms|exclusive|own|outdoor)="(\d+)"', tag)); f.update({k: str(v) for k, v in FLAG[slug].items()})
        for k, v in f.items(): tag = re.sub(rf'data-{k}="\d+"', f'data-{k}="{v}"', tag, count=1)
        return tag, chips(f)
    for p in glob.glob(S + "/**/*.html", recursive=True):
        h0 = h = open(p, encoding="utf-8").read()
        def art(m):
            a = m.group(0); s = re.search(r'venues/([a-z-]+)\.html', a)
            if not s or s.group(1) not in FLAG: return a
            t = re.match(r"<article[^>]*>", a).group(0); t2, c = fix(s.group(1), t)
            a = a.replace(t, t2, 1); return re.sub(r'<ul class="chips">.*?</ul>', '<ul class="chips">' + "".join(f"<li>{x}</li>" for x in c) + "</ul>", a, count=1, flags=re.S)
        h = re.sub(r'<article class="vcard".*?</article>', art, h, flags=re.S)
        def pin(m):
            t = m.group(0); s = re.search(r'venues/([a-z-]+)\.html', t)
            if not s or s.group(1) not in FLAG: return t
            t, c = fix(s.group(1), t); return re.sub(r'data-chips="[^"]*"', 'data-chips="' + "|".join(c) + '"', t)
        h = re.sub(r'<a class="pin"[^>]*>', pin, h)
        if h != h0: open(p, "w", encoding="utf-8").write(h)

def li(rows, key, up=""): return '<ul class="compare-list">' + "".join(f'<li><a href="{up}venues/{r["slug"]}.html">{E(r["name"])}</a><span>{E(r[key])}</span></li>' for r in rows) + "</ul>"
def names(rows, up="", link=False):
    n = [f'<a href="{up}venues/{r["slug"]}.html">{E(r["name"])}</a>' if link else E(r["name"]) for r in rows]
    return n[0] if len(n) == 1 else ", ".join(n[:-1]) + " and " + n[-1]
OCT = ["buxted-park", "fitzleroi-barn", "herstmonceux-castle", "kingscote-estate", "pelham-house", "plumpton-racecourse"]
is_lic = lambda r: bool(re.search(r"licensed|approved for civil|list of approved|civil ceremonies (inside|indoors)", r.get("Ceremony", ""), re.I)) and not re.search("not licensed|not stated", r.get("Ceremony", ""), re.I)
has_rooms = lambda r: r.get("Rooms") and not re.match(r"none|no rooms", r["Rooms"], re.I)
own = lambda r: r["slug"] in ("haylands-barn", "gote-barn", "southlands-barn", "bolney-wine-estate", "east-sussex-national")
excl = lambda r: r.get("Exclusive use") and r["slug"] != "harbour-hotel-brighton"

HUB = {
"barn-wedding-venues-sussex.html": ("Which Sussex barn should you choose?", "The first question is how much you want to do yourselves. Haylands Barn and Gote Barn are dry hire: you bring the caterer, the bar and the furniture. Southend Barns does the opposite, with its own chefs. The other four sit in between, with a list of caterers to pick from.", "Barn Wedding Venues in Sussex: Which of 7 to Choose", "Seven Sussex wedding barns compared: guest numbers, 2027 prices, ceremony licences, own caterers, rooms and finish times, from each barn's own website.",
  "Gote Barn isn't heated and closes after September, and Haylands stops in October. For a winter barn, start with Southlands and Selden, which run all year."),
"castle-wedding-venues-sussex.html": ("Which Sussex castle should you choose?", "Guest numbers and budget settle this one quickly. Herstmonceux holds the most, Wadhurst takes any number from 2 to 130, Amberley publishes prices from £2,000 to £35,000, and Michelham Priory lets you pay less by sharing the grounds until 5pm.", "Castle Wedding Venues in Sussex: Which to Choose", "Four Sussex castles and priories compared: guest numbers, licences, prices, corkage and finish times, with who each one suits.",
  "Two of the four, Wadhurst Castle and Michelham Priory, let you bring your own drinks with no corkage. At Michelham that covers the daytime, before the in-house bar opens."),
"country-house-wedding-venues-sussex.html": ("Which Sussex country house should you choose?", "Decide first whether people need to sleep there. Buxted Park has 43 bedrooms and Cowdray has the house, a B&B and cottages. Bignor Park and Firle Place don't mention rooms, but both can hold a legal ceremony outdoors.", "Country House Wedding Venues in Sussex Compared", "Four Sussex country houses compared: guest numbers, outdoor ceremonies, bedrooms and caterers, with who each one suits.",
  "Bignor Park is the only one that tells you how many weddings it takes: one a weekend, from April to October."),
"hotel-wedding-venues-sussex.html": ("Which Sussex wedding hotel should you choose?", "Match the hotel to your guest list. East Sussex National seats up to 330, South Lodge up to 180, and Harbour Hotel Brighton builds its packages around 40. Pelham House puts you in the middle of Lewes, and Horsted Place is the one to take over completely.", "Hotel Wedding Venues in Sussex: Which to Choose", "Five Sussex wedding hotels compared: from 40 guests by the sea to 330 near Uckfield, with bedrooms, ceremonies and prices.",
  "East Sussex National has 104 bedrooms, South Lodge 96, Pelham House 36 and Horsted Place 17. Harbour Hotel's wedding page doesn't give a number."),
"vineyard-wedding-venues-sussex.html": ("Which Sussex vineyard should you choose for a wedding?", "Kingscote is the one that states a ceremony licence. Bolney seats 120 and lets you bring a caterer. Leonardslee suits a small party for a whole weekend. Rathfinny isn't booking weddings before 2028.", "Vineyard Wedding Venues in Sussex: Which to Choose", "Four Sussex vineyards compared for weddings: who is licensed, who seats 120, who has rooms, and why Rathfinny is 2028 only.",
  "If you love a vineyard without a licence, marry at a register office first and hold the celebration among the vines."),
"unusual-wedding-venues-sussex.html": ("The farm or the racecourse?", "Both are licensed and both are yours alone for the day. Choose Devil's Dyke Farm for the view and for published prices. Choose Plumpton Racecourse for a package with the meal included.", "Unusual Wedding Venues in Sussex: Farm or Racecourse", "A farm above Brighton and a racecourse near Lewes: two unusual Sussex wedding venues compared on licences, prices, food and rooms.",
  "The farm has a four-bedroom farmhouse and a cabin to hire. The racecourse doesn't mention rooms."),
"wedding-venues-west-sussex.html": ("Which West Sussex wedding venue should you choose?", "West Sussex has more of the barns, the wine estates and the big country houses. Start with your guest number, then ask whether you want to bring your own caterer, because that rules out most of the list.", "Wedding Venues in West Sussex: Which of 13 to Choose", "Thirteen West Sussex wedding venues compared: guest numbers, 2027 prices, licences, caterers and rooms, with who each one suits.",
  "Haylands Barn, Selden Barns, Southlands Barn, Amberley Castle and Bolney all publish at least one price, which makes them the easiest to budget for."),
"wedding-venues-east-sussex-brighton.html": ("Which East Sussex or Brighton venue should you choose?", "The range is wide: £2,000 for 40 guests on Brighton seafront, a farm above the city, castles inland, and a resort near Uckfield that seats 330. Start with your guest number and how close to Brighton you need to be.", "Wedding Venues in East Sussex & Brighton Compared", "Thirteen East Sussex and Brighton wedding venues compared: guest numbers, prices, licences and rooms, with who each one suits.",
  "Closest to Brighton are Harbour Hotel on the seafront and Devil's Dyke Farm on the Downs above it. Lewes has Pelham House in town, with Gote Barn, Firle Place and Plumpton nearby."),
}
KIND = {"barn": "barns", "castle": "castles and historic venues", "country": "country houses", "hotel": "hotels", "vineyard": "vineyards", "unusual": "of these venues", "wedding": "venues"}

def hub(page, rows):
    h = rd(page); m0 = [s for s in re.findall(r'venues/([a-z-]+)\.html"', h.split("At a glance")[0].split('id="which"')[0].split('id="compare"')[0])]
    by = {r["slug"]: r for r in rows}; mine = [by[s] for s in dict.fromkeys(m0) if s in by]
    q, intro, title, desc, tail = HUB[page]
    h = re.sub(r"<title>.*?</title>", f"<title>{E(title)}</title>", h, count=1); esc = html.escape(desc, quote=True)
    for a in ('name="description"', 'property="og:description"'): h = re.sub(rf'(<meta {a} content=")[^"]*', lambda m: m.group(1) + esc, h, count=1)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(title), h, count=1)
    priced = [r for r in mine if r.get("Price guide")]
    sec = (f'<section class="wrap block narrow prose" id="which"><h2>{E(q)}</h2><p>{E(intro)}</p><ul class="compare-list">'
           + "".join(f'<li><a href="venues/{r["slug"]}.html">{E(r["name"])}</a><span>Best for {E(J[r["slug"]][2]) if r["slug"] != "rathfinny-wine-estate" else "2028 weddings onwards; it isn’t booking 2027"}</span></li>' for r in mine)
           + f'</ul><p>{E(tail)}</p>' + (f'<h3>What they charge</h3><p>Most Sussex venues send prices only when you ask. {"This one publishes a price" if len(priced) == 1 else "These publish them"}, as read on {DAY}.</p>{li(priced, "Price guide")}' if priced else "")
           + '<p><a class="textlink" href="guides/which-sussex-wedding-venue.html">Choose by guest numbers, caterer, rooms or season across all 26 venues</a></p></section>\n')
    h = re.sub(r'<section class="wrap block narrow prose" id="which">.*?</section>\n', "", h, flags=re.S)
    cmp_ = re.search(r'<section class="wrap block" id="compare">.*?</section>\n?', h, re.S)
    old = re.search(r'<section class="wrap block"><h2>At a glance</h2>.*?</section>\n?', h, re.S)
    if old: h = h.replace(cmp_.group(0), "", 1).replace(old.group(0), sec + cmp_.group(0).rstrip() + "\n", 1)
    else: h = h.replace(cmp_.group(0), sec + cmp_.group(0), 1)
    for head, key in (("Ceremonies", "Ceremony"), ("Food and drink", "Food and drink"), ("Staying over", "Rooms")):
        have = [r for r in mine if r.get(key)]
        h = re.sub(rf'(<h2>{head}</h2>)<ul class="compare-list">.*?</ul>', lambda m: m.group(1) + li(have, key), h, count=1, flags=re.S)
    k = KIND[page.split("-")[0]]
    L, Rm, O = [r for r in mine if is_lic(r)], [r for r in mine if has_rooms(r)], [r for r in mine if own(r)]
    rest = len(mine) - len(L)
    note = " Gote Barn isn't licensed." if any(r["slug"] == "gote-barn" for r in mine) else ""
    unk = [r for r in mine if not is_lic(r) and r["slug"] not in ("gote-barn", "leonardslee-gardens-house", "rathfinny-wine-estate")]
    qa = [(f"Which {k} are licensed for ceremonies?", (names(L) + (" is" if len(L) == 1 else " are") + " licensed for civil ceremonies, by their own websites or the government's list." if L else "None state it on their website.") + note + (f" {names(unk)} {'doesn’t' if len(unk) == 1 else 'don’t'} spell out a licence, so ask before you book." if unk else "")),
          (f"Which {k} have somewhere to stay on site?", names(Rm) + "." if Rm else "None of them mention rooms."),
          ("Can you bring your own caterer?", (names(O) + (" allows it" if len(O) == 1 else " allow it") + (", with conditions at some, so read the venue's page. " if len(O) > 1 else ", on its own terms. ")) + "The rest cook in-house, have a list to choose from, or don't say." if O else "None of them say yes outright. They cook in-house, have a list to choose from, or don't say."),
          ("How up to date is this?", f"We read the venues' own websites in October 2026 and went back to most of them on {DAY}. The date is on each venue's page, with a link to the source.")]
    faq = '<div class="faq">' + "".join(f'<div class="qa"><h3>{E(a)}</h3><p>{E(b)}</p></div>' for a, b in qa) + "</div>"
    h = re.sub(r'(<h2>Questions couples ask</h2>)<div class="faq">.*?</div></div>', lambda m: m.group(1) + faq, h, count=1, flags=re.S)
    h = h.replace("checked 11 October 2026", f"updated {DAY}")
    wr(page, h)

def prose(p, new, h1=None, lede=None):
    h = rd(p); h = re.sub(r'(<div class="prose">).*?(</div>\s*</article>)', lambda m: m.group(1) + new + m.group(2), h, count=1, flags=re.S)
    h = h.replace("Guide · updated 11 October 2026", f"Guide, updated {DAY}")
    if lede: h = re.sub(r'<p class="lede">.*?</p>', lambda m: f'<p class="lede">{lede}</p>', h, count=1, flags=re.S)
    wr(p, h)
def faq(qa): return '<h2>Questions couples ask</h2><div class="faq">' + "".join(f'<div class="qa"><h3>{a}</h3><p>{b}</p></div>' for a, b in qa) + "</div>"

def guides(rows):
    U_ = "../"; by = {r["slug"]: r for r in rows}; g = lambda *s: [by[x] for x in s]
    v = lambda s, t=None: f'<a href="../venues/{s}.html">{E(t or by[s]["name"])}</a>'
    L = [r for r in rows if is_lic(r)]; NL = [r for r in rows if r.get("Ceremony") and not is_lic(r) and r["slug"] != "gote-barn"]; none = [r for r in rows if not r.get("Ceremony") and r["slug"] != "rathfinny-wine-estate"]
    out = [r for r in L if r.get("Outdoor ceremonies") == "Yes"]
    prose("guides/licensed-wedding-venues-sussex.html",
      f'<h2>Which venue should you choose for the ceremony?</h2><ul class="dots"><li><b>Most seats indoors:</b> {v("east-sussex-national")}, up to 330, then {v("south-lodge")}, up to 180.</li><li><b>Most seats outdoors:</b> {v("selden-barns")}, up to 200, then {v("south-lodge")} with 180 and {v("bignor-park")} with 150.</li><li><b>Safest in bad weather:</b> {v("south-lodge")} and {v("long-furlong-barn")}, where the indoor room holds as many as the outdoor one.</li><li><b>For a very small ceremony:</b> {v("wadhurst-castle")} takes weddings from two people.</li></ul>'
      f'<h2>The {len(L)} venues that hold civil ceremonies</h2>{li(L, "Ceremony", U_)}<h2>Ceremony spaces, licence not stated</h2><p>Ask these venues for the licence before you book.</p>{li(NL, "Ceremony", U_)}'
      f'<h2>No licence mentioned</h2><p>{names(none, U_, True)} don\'t mention one on their websites. {v("gote-barn")} says it isn\'t licensed.</p>'
      '<h2>Every other licensed venue in Sussex</h2><p>These are the venues we cover in detail. The official list has many more: see <a href="../licensed-wedding-venues/east-sussex.html">East Sussex and Brighton</a> and <a href="../licensed-wedding-venues/west-sussex.html">West Sussex</a>.</p><h2>If your favourite venue isn\'t licensed</h2><p>You can hold the legal ceremony at a register office or another licensed venue, then a celebration with a celebrant at the venue of your choice. Many couples do the legal part with two witnesses on a weekday.</p>'
      + faq([("Which Sussex venues can hold a legal ceremony outdoors?", names(out) + "."), ("Who conducts the ceremony at a licensed venue?", "Registrars from the county council. Book them as soon as you have a date."), ("Is a celebrant wedding legal?", "Not on its own in England. You need a registrar or a religious ceremony for the legal part.")]))
    RR = sorted([r for r in rows if has_rooms(r)], key=lambda r: ["east-sussex-national", "south-lodge", "buxted-park", "pelham-house", "horsted-place", "selden-barns", "southend-barns", "leonardslee-gardens-house"].index(r["slug"]) if r["slug"] in ("east-sussex-national", "south-lodge", "buxted-park", "pelham-house", "horsted-place", "selden-barns", "southend-barns", "leonardslee-gardens-house") else 99)
    NR = [r for r in rows if r.get("Rooms") and not has_rooms(r)]; UR = [r for r in rows if not r.get("Rooms")]
    prose("guides/sussex-wedding-venues-with-accommodation.html",
      f'<h2>Which venue should you choose if everyone is staying?</h2><p>It depends on whether you want a hotel, where guests book their own rooms, or a private place that\'s yours for the night.</p><ul class="dots"><li><b>Everyone in one hotel:</b> {v("east-sussex-national")} has 104 bedrooms, {v("south-lodge")} 96, {v("buxted-park")} 43 and {v("pelham-house")} 36.</li><li><b>Close family in a private place:</b> {v("selden-barns")} sleeps 24, with space for 22 more on request. {v("leonardslee-gardens-house")} sleeps 20 for the whole weekend.</li><li><b>Sleeping under canvas:</b> {v("southend-barns")} puts up bell tents from April to September.</li><li><b>Just the wedding party:</b> {v("devils-dyke-farm")} has a four-bedroom farmhouse and a cabin, and {v("wadhurst-castle")} a three-bedroom cottage and a lodge.</li></ul>'
      f'<h2>All {len(RR)} venues with somewhere to stay</h2>{li(RR, "Rooms", U_)}<h2>No rooms on site</h2>{li(NR, "Rooms", U_)}<h2>Ask about rooms</h2><p>{names(UR, U_, True)} don\'t mention accommodation on their websites.</p>'
      '<h2>Before you count on the rooms</h2><ul class="dots"><li>Ask whether the rooms are included in the price or paid for separately.</li><li>Ask how many are held for your guests, and until what date.</li><li>Ask about the night before. At a hotel you can usually book it. At a private venue it may not be yours yet.</li><li>Ask what time everyone has to leave the next morning.</li></ul>'
      + faq([("Which Sussex wedding venue has the most rooms?", "East Sussex National, with 104 bedrooms, then South Lodge with 96. After them come Buxted Park with 43 and Pelham House with 36."), ("Can we stay the night before the wedding?", "Leonardslee Gardens House includes Friday and Saturday nights for 20 guests. Fitzleroi Barn is yours from the day before. Elsewhere, ask."), ("Where do guests stay if there are no rooms?", "Southlands Barn runs a shuttle to local hotels. Haylands Barn points couples to the White Horse in Graffham, about a mile away. Michelham Priory suggests hotels nearby.")]))
    X = [r for r in rows if r.get("Exclusive use")]; NX = [r for r in rows if not r.get("Exclusive use")]
    prose("guides/exclusive-use-wedding-venues-sussex.html",
      f'<h2>Which exclusive-use venue should you choose?</h2><p>"Exclusive use" can mean one room, one day or a whole weekend. Ask which, and from what time.</p><ul class="dots"><li><b>The longest hire:</b> {v("bignor-park")} takes one wedding a weekend and gives you two days before and after. {v("haylands-barn")} is yours from Friday morning to Sunday morning, and {v("leonardslee-gardens-house")} for the weekend.</li><li><b>The day before:</b> {v("fitzleroi-barn")}. {v("southlands-barn")} adds more time with its bigger packages.</li><li><b>The day only:</b> {v("long-furlong-barn")} from 10am, and {v("plumpton-racecourse")}.</li><li><b>Paying less by sharing:</b> {v("michelham-priory")} lets you share the grounds with visitors until 5pm.</li></ul>'
      f'<h2>What each venue means by it</h2>{li(X, "Exclusive use", U_)}<h2>Ask about exclusivity</h2><p>{names(NX, U_, True)} don\'t say on their websites.</p>'
      + faq([("Which Sussex venues are exclusive for the whole weekend?", "Bignor Park, Haylands Barn and Leonardslee Gardens House."), ("Is exclusive use always more expensive?", "Often, but not always. Haylands Barn includes it in one hire price of £6,400. Amberley Castle charges from £25,000 for it, against £15,000 for a day wedding."), ("What should we ask?", "Which parts are ours, from what time, until what time, and whether anyone else is staying or visiting that day.")]))
    # the chooser
    body = f'''<p><b>Short answer:</b> pick by guest number first, then by who cooks. Those two questions cut 26 venues down to three or four, and you can visit that many in a weekend.</p>
<h2>1. How many are coming?</h2>
<div class="tablewrap" tabindex="0" role="region" aria-label="Venues by guest numbers"><table class="fit"><thead><tr><th scope="col">Seated for the meal</th><th scope="col">Look at</th></tr></thead><tbody>
<tr><th scope="row">Up to 40</th><td>{v("harbour-hotel-brighton")}, {v("amberley-castle")} (intimate ceremonies), {v("wadhurst-castle")}, or the Private Dining Room at {v("bolney-wine-estate")}</td></tr>
<tr><th scope="row">40 to 100</th><td>{v("leonardslee-gardens-house")} (70), {v("kingscote-estate")} (100), {v("wadhurst-castle")}</td></tr>
<tr><th scope="row">100 to 150</th><td>{v("bolney-wine-estate")} (120), {v("buxted-park")} (120), {v("long-furlong-barn")} (130), {v("michelham-priory")} (130), {v("gote-barn")} (145)</td></tr>
<tr><th scope="row">150 to 200</th><td>{v("southlands-barn")} (170), {v("south-lodge")} (180), {v("herstmonceux-castle")} (180), {v("haylands-barn")} (200), {v("bignor-park")} (200 with a marquee)</td></tr>
<tr><th scope="row">Over 200</th><td>{v("east-sussex-national")} (330)</td></tr></tbody></table></div>
<p>If a venue isn't in the table, its website doesn't give a seated figure or it isn't booking 2027. Ask for the seated figure, not the standing one. Buxted Park seats 120 and takes 200 in the evening. Long Furlong seats 130 and takes 200.</p>
<h2>2. Who's cooking?</h2>
<ul class="dots"><li><b>Any caterer you like:</b> {v("haylands-barn")} and {v("gote-barn")}. {v("southlands-barn")} allows it on its Signature package, with a £500 fee if they aren't on the list. {v("bolney-wine-estate")} allows it too, at £30 a person for the room.</li><li><b>Your own caterer for a multicultural wedding:</b> {v("east-sussex-national")} has a self-catering package.</li><li><b>Pick from a list:</b> {v("bignor-park")}, {v("fitzleroi-barn")}, {v("long-furlong-barn")}, {v("michelham-priory")}, {v("selden-barns")} and {v("wadhurst-castle")}.</li><li><b>Leave it to them:</b> {v("southend-barns")}, {v("firle-place")}, {v("buxted-park")}, {v("pelham-house")} and {v("south-lodge")}.</li></ul>
<p>Drinks can cost as much as the food. {v("haylands-barn")}, {v("fitzleroi-barn")} and {v("wadhurst-castle")} let you bring your own with no corkage.</p>
<h2>3. What does it cost?</h2>
<p>Only {len([r for r in rows if r.get("Price guide")])} of the 26 put a price on their website. Compare them with care, because some cover the food and some are only the building.</p>
{li([by[s] for s in ("harbour-hotel-brighton", "amberley-castle", "southlands-barn", "selden-barns", "devils-dyke-farm", "haylands-barn", "bolney-wine-estate")], "Price guide", U_)}
<p>Haylands Barn also shows what dry hire adds. With tables, chairs and loos, its £6,400 becomes about £7,830 for 80 guests and £8,586 for 200, before any food or drink.</p>
<h2>4. Do you want the legal ceremony there?</h2>
<p>{len(L)} of them can hold a civil ceremony, going by their own websites and the government's list. {len(out)} can do it outdoors. The biggest outdoor spaces are {v("selden-barns")} (200), {v("south-lodge")} (180) and {v("bignor-park")} (150). {v("gote-barn")} isn't licensed, and couples at {v("leonardslee-gardens-house")} arrange the legal part themselves. See <a href="licensed-wedding-venues-sussex.html">every licensed venue</a>.</p>
<h2>5. Is everyone staying?</h2>
<p>{v("east-sussex-national")} has 104 bedrooms, {v("south-lodge")} 96, {v("buxted-park")} 43 and {v("pelham-house")} 36. For a private place, {v("selden-barns")} sleeps 24 and {v("leonardslee-gardens-house")} 20. See <a href="sussex-wedding-venues-with-accommodation.html">every venue with rooms</a>.</p>
<h2>6. What time of year?</h2>
<ul class="dots"><li><b>Open all year:</b> {v("southlands-barn")}, {v("selden-barns")}, {v("horsted-place")} and {v("michelham-priory")} say so.</li><li><b>Closed in winter:</b> {v("bignor-park")} and {v("haylands-barn")} run from April to October, and {v("gote-barn")} from late April to September.</li><li><b>Changes with the season:</b> {v("wadhurst-castle")} opens the castle from May to November and the Carriage Barn from January to April.</li><li><b>Not booking 2027:</b> {v("rathfinny-wine-estate")}, which is taking interest for 2028 onwards.</li></ul>
<p>Planning for December or January? Use the <a href="winter-wedding-venues-sussex.html">winter wedding guide</a>.</p>
<h2>7. How late can you dance?</h2>
<p>{v("haylands-barn")} and {v("southend-barns")} stop the music at 11.30pm. {v("michelham-priory")} and {v("southlands-barn")} stop at 11pm. {v("leonardslee-gardens-house")} keeps the bar open until midnight. The rest don't publish a time, so ask before you book a band.</p>
<h2>All 26 venues in one line each</h2>
<ul class="compare-list">{"".join(f'<li>{v(r["slug"])}<span>{"Best for " + E(J[r["slug"]][2]) if r["slug"] != "rathfinny-wine-estate" else "2028 weddings onwards; it isn&#x27;t booking 2027"}. {E(r["where"])}</span></li>' for r in sorted(rows, key=lambda r: r["name"]))}</ul>
''' + faq([("Which is the cheapest wedding venue in Sussex?", "Of those that publish prices, Harbour Hotel Brighton has the lowest for a full reception: £2,000 for 40 guests from January to March 2027, with a two-course meal and wine. Amberley Castle's intimate ceremonies also start from £2,000."),
      ("Which Sussex wedding venue holds the most guests?", "East Sussex National, near Uckfield, seats up to 330. Haylands Barn seats 200, and Bignor Park takes 200 with a marquee."),
      ("How many venues should we visit?", "Three or four. Rule the rest out from their websites and a phone call, using guest numbers, catering and the date."),
      ("Where do these facts come from?", f"From each venue's own website. We went back to most of them on {DAY}. The rest were last read in October 2026. The date is on every venue's page.")])
    t = rd("guides/exclusive-use-wedding-venues-sussex.html"); new = "guides/which-sussex-wedding-venue.html"
    t = t.replace("exclusive-use-wedding-venues-sussex.html\">\n<meta name=\"robots", "which-sussex-wedding-venue.html\">\n<meta name=\"robots").replace('og:url" content="https://www.aisleandacre.co.uk/guides/exclusive-use-wedding-venues-sussex.html', 'og:url" content="https://www.aisleandacre.co.uk/' + new)
    T = "Which Sussex Wedding Venue? 26 Compared for 2027"; D = "Choose between 26 Sussex wedding venues by guest numbers, price, caterer, licence, rooms and season. Every fact from the venue's own website."
    t = re.sub(r"<title>.*?</title>", f"<title>{T}</title>", t, count=1)
    t = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + T, t); t = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + html.escape(D), t)
    i, j = t.index('<main id="main">'), t.index("</main>")
    art = re.search(r'<img class="guide-art".*?>', rd("guides/licensed-wedding-venues-sussex.html")).group(0)
    more = '<nav class="wrap block" aria-label="More guides"><h2>More guides</h2><ul class="pills"><li><a href="../venues.html">Browse every venue</a></li><li><a href="../guides/questions-to-ask-a-wedding-venue.html">28 questions to ask a wedding venue</a></li><li><a href="../guides/exclusive-use-wedding-venues-sussex.html">Exclusive-use venues</a></li><li><a href="../open-days/index.html">Wedding open days</a></li></ul></nav>\n'
    t = t[:i] + f'''<main id="main">
<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../">Home</a></li><li><a href="../guides/index.html">Guides</a></li><li aria-current="page">Which Sussex wedding venue</li></ol></nav></div>
<article class="wrap guide">
<header class="guide-head"><p class="eyebrow">Guide, updated {DAY}</p><h1>Which Sussex wedding venue should you choose?</h1><p class="lede">Seven questions that narrow 26 venues down to the few worth visiting, answered from what the venues publish themselves.</p></header>
{art}
<div class="prose">{body}</div>
</article>
{more}''' + t[j:]
    t = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: "", t, flags=re.S)
    wr(new, t)

def links():
    for p in glob.glob(S + "/**/*.html", recursive=True):
        h0 = h = open(p, encoding="utf-8").read(); up = "../" * os.path.relpath(p, S).count("/")
        h = re.sub(r'(<h2>Areas and guides</h2><ul>)(?!<li><a href="[^"]*which-sussex)', lambda m: m.group(1) + f'<li><a href="{up}guides/which-sussex-wedding-venue.html">Which Sussex wedding venue?</a></li>', h, count=1)
        if h != h0: open(p, "w", encoding="utf-8").write(h)
    h = rd("guides/index.html")
    if 'guide-card" href="which-sussex' not in h:
        c = re.search(r'<a class="guide-card" href="licensed-wedding.*?</a>', h, re.S).group(0)
        c = c.replace("licensed-wedding-venues-sussex.html", "which-sussex-wedding-venue.html"); c = re.sub(r"<b>.*?</b>", "<b>Which Sussex wedding venue should you choose?</b>", c, flags=re.S); c = re.sub(r'(<span class="g-desc">).*?(</span>)', lambda m: m.group(1) + "Seven questions that narrow 26 venues down to the few worth visiting, with guest numbers, prices and caterers compared." + m.group(2), c, flags=re.S)
        wr("guides/index.html", h.replace('<div class="guides wide">', '<div class="guides wide">' + c, 1))
    h = rd("venues.html")
    if "which-sussex-wedding-venue.html\">Answer" not in h:
        wr("venues.html", re.sub(r'(<section class="wrap hub-head">.*?)(</section>)', lambda m: m.group(1) + '<p>Not sure where to start? <a class="textlink" href="guides/which-sussex-wedding-venue.html">Answer seven questions to narrow it down</a></p>' + m.group(2), h, count=1, flags=re.S))
    h = rd("sitemap.xml")
    if "which-sussex-wedding-venue" not in h: h = h.replace("</urlset>", "<url><loc>https://www.aisleandacre.co.uk/guides/which-sussex-wedding-venue.html</loc><lastmod>2026-12-22</lastmod></url>\n</urlset>")
    for p in list(HUB) + ["venues.html"] + [f"venues/{s}.html" for s in J] + [f"guides/{x}.html" for x in ("licensed-wedding-venues-sussex", "sussex-wedding-venues-with-accommodation", "exclusive-use-wedding-venues-sussex")]:
        h = re.sub(rf'(aisleandacre\.co\.uk/{re.escape(p)}</loc><lastmod>)[\d-]+', r"\g<1>2026-12-22", h)
    wr("sitemap.xml", h)

def shortlist(rows):
    h = rd("shortlist.html"); m = re.search(r"window\.LL_VENUES=(\{.*?\});</script>", h, re.S); d = json.loads(m.group(1))
    for r in rows:
        if r["slug"] in U and r["slug"] in d:
            for a, b in (("capacity", "Guests"), ("licence", "Ceremony"), ("catering", "Food and drink"), ("rooms", "Rooms"), ("exclusive", "Exclusive use"), ("finish", "Finish time")):
                if r.get(b): d[r["slug"]][a] = r[b]
    wr("shortlist.html", h[:m.start(1)] + json.dumps(d, ensure_ascii=False).replace("<", "\\u003c") + h[m.end(1):])

if __name__ == "__main__":
    rows = [venue(s) for s in sorted(J)]; cards(); R.run()
    for p in HUB: hub(p, rows)
    guides(rows); shortlist(rows); links(); R.run()
    print("licensed", [r["slug"] for r in rows if is_lic(r)]); print("rooms", [r["slug"] for r in rows if has_rooms(r)]); print("priced", sum(1 for r in rows if r.get("Price guide")))
