#!/usr/bin/env python3
"""Generate the static site into site/ (English at /, French at /fr/).

Edit the text below or the files in data/, then run:  python3 build.py
Commit the result; Cloudflare Pages serves the site/ folder as-is.
"""
import html
import json
import math
import shutil
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "site"
DOMAIN = "https://frederic-bouchard.ca"
# TODO: replace with your Google Scholar profile URL.
SCHOLAR = "https://scholar.google.com/"

PUBS = json.loads((ROOT / "data/publications.json").read_text(encoding="utf-8"))
HIGHLIGHTS = json.loads((ROOT / "data/highlights.json").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- pages / URLs
URLS = {
    "home":        {"en": "/",                             "fr": "/fr/"},
    "research":    {"en": "/research/",                    "fr": "/fr/recherche/"},
    "ultrafast":   {"en": "/research/ultrafast-optics/",   "fr": "/fr/recherche/optique-ultrarapide/"},
    "quantum":     {"en": "/research/quantum-optics/",     "fr": "/fr/recherche/optique-quantique/"},
    "nonlinear":   {"en": "/research/nonlinear-optics/",   "fr": "/fr/recherche/optique-non-lineaire/"},
    "publications": {"en": "/publications/",               "fr": "/fr/publications/"},
    "highlights":  {"en": "/highlights/",                  "fr": "/fr/faits-saillants/"},
    "about":       {"en": "/about/",                       "fr": "/fr/a-propos/"},
}
NAV = [("home", "Home", "Accueil"), ("research", "Research", "Recherche"),
       ("publications", "Publications", "Publications"),
       ("highlights", "Highlights", "Faits saillants"), ("about", "About", "À propos")]
SECTION_OF = {"ultrafast": "research", "quantum": "research", "nonlinear": "research"}

T = {  # shared UI strings
    "en": {"role": "Physicist · National Research Council Canada", "more": "Learn more →",
           "all_research": "All research →", "all_highlights": "All highlights →",
           "scholar": "Google Scholar ↗", "related": "Related publications",
           "back": "← All research", "other": "Other research areas", "lang": "Language",
           "skip": "Skip to content", "menu": "Main"},
    "fr": {"role": "Physicien · Conseil national de recherches Canada", "more": "En savoir plus →",
           "all_research": "Toute la recherche →", "all_highlights": "Tous les faits saillants →",
           "scholar": "Google Scholar ↗", "related": "Publications liées",
           "back": "← Toute la recherche", "other": "Autres axes de recherche", "lang": "Langue",
           "skip": "Aller au contenu", "menu": "Principal"},
}

# ---------------------------------------------------------------- illustrations
def _path(f, x0, x1, n):
    return "M" + " L".join(f"{x0 + (x1 - x0) * i / n:.1f},{f(x0 + (x1 - x0) * i / n):.1f}" for i in range(n + 1))

g = lambda x, c, w: math.exp(-((x - c) / w) ** 2)
SVG = {
    "ultrafast": (
        '<line class="axis" x1="10" y1="60" x2="230" y2="60"/>'
        f'<path class="env" d="{_path(lambda x: 60 - 42 * g(x, 120, 22), 10, 230, 120)}"/>'
        f'<path class="env" d="{_path(lambda x: 60 + 42 * g(x, 120, 22), 10, 230, 120)}"/>'
        f'<path class="wave" d="{_path(lambda x: 60 - 42 * g(x, 120, 22) * math.cos((x - 120) / 3.2), 10, 230, 240)}"/>'),
    "quantum": (
        '<rect class="bin" x="52" y="14" width="56" height="92" rx="6"/>'
        '<rect class="bin" x="132" y="14" width="56" height="92" rx="6"/>'
        '<line class="axis" x1="10" y1="60" x2="230" y2="60"/>'
        f'<path class="wave" d="{_path(lambda x: 60 - 26 * (g(x, 80, 12) * math.cos((x - 80) / 2.6) + g(x, 160, 12) * math.cos((x - 160) / 2.6)), 10, 230, 300)}"/>'),
    "nonlinear": (
        '<line class="axis" x1="10" y1="60" x2="230" y2="60"/>'
        '<rect class="crystal" x="100" y="24" width="40" height="72" rx="4"/>'
        f'<path class="red" d="{_path(lambda x: 60 - 18 * math.sin((x - 10) / 7), 10, 95, 120)}"/>'
        f'<path class="blue" d="{_path(lambda x: 60 - 18 * math.sin((x - 145) / 3.5), 145, 230, 160)}"/>'),
}

def svg(key, cls=""):
    return f'<svg class="{cls}" viewBox="0 0 240 120" aria-hidden="true" focusable="false">{SVG[key]}</svg>'

# ---------------------------------------------------------------- content
AREAS = ["ultrafast", "quantum", "nonlinear"]
AREA = {
    "ultrafast": {
        "en": {"title": "Ultrafast optics",
               "short": "Pulses of light lasting trillionths of a second, short enough to capture and control events faster than almost anything in nature.",
               "intro": "Some lasers emit flashes of light that last less than a trillionth of a second (a picosecond). In that time, light travels less than a third of a millimetre. These pulses let us see and control events that are far too fast for any electronic camera or detector. In my work, they are also a way to carry quantum information, by encoding it in exactly <em>when</em> a pulse arrives.",
               "sections": [
                   ("Ultrafast time-bin encoding",
                    "A photon can be placed in one of several time slots, or “time bins”, or in a quantum superposition of them. Most time-bin experiments separate the bins by nanoseconds. I work with bins separated by only a few picoseconds. At that scale, the interferometers that prepare and analyze the states become compact and intrinsically phase-stable, and many modes fit in a short time window. This makes temporal modes a natural route toward high-rate photonic qubits and higher-dimensional qudits."),
                   ("Programmable temporal circuits",
                    "Using birefringent elements and fast polarization control, picosecond time bins can be interfered in a programmable way. This produces reconfigurable photonic circuits that act on time bins, including quantum walks and general unitary operations, without large optical networks or active path stabilization."),
                   ("Measuring at the speed of light",
                    "Picosecond time bins are much too close together for standard single-photon detectors to resolve. I develop measurement schemes that use ultrafast optical gating and nonlinear interactions to read out these states, including full characterization of ultrafast time-bin qudits."),
               ]},
        "fr": {"title": "Optique ultrarapide",
               "short": "Des impulsions de lumière d’un billionième de seconde, assez brèves pour saisir et contrôler des phénomènes parmi les plus rapides de la nature.",
               "intro": "Certains lasers émettent des éclairs de lumière qui durent moins d’un billionième de seconde (une picoseconde). Pendant ce temps, la lumière parcourt moins d’un tiers de millimètre. Ces impulsions permettent d’observer et de contrôler des phénomènes beaucoup trop rapides pour n’importe quelle caméra ou détecteur électronique. Dans mes travaux, elles servent aussi à transporter de l’information quantique, encodée dans le moment exact où une impulsion arrive.",
               "sections": [
                   ("Encodage temporel ultrarapide",
                    "Un photon peut être placé dans l’un de plusieurs créneaux temporels (« time bins »), ou dans une superposition quantique de ceux-ci. La plupart des expériences séparent ces créneaux de quelques nanosecondes&nbsp;; je travaille avec des créneaux séparés de seulement quelques picosecondes. À cette échelle, les interféromètres qui préparent et analysent les états deviennent compacts et intrinsèquement stables en phase, et de nombreux modes tiennent dans une courte fenêtre temporelle. Les modes temporels offrent ainsi une voie naturelle vers des qubits photoniques à haut débit et des qudits de plus grande dimension."),
                   ("Circuits temporels programmables",
                    "À l’aide d’éléments biréfringents et d’un contrôle rapide de la polarisation, on peut faire interférer des créneaux picosecondes de façon programmable. On obtient ainsi des circuits photoniques reconfigurables qui agissent sur les modes temporels, comme des marches quantiques et des opérations unitaires générales, sans grands réseaux optiques ni stabilisation active."),
                   ("Mesurer à la vitesse de la lumière",
                    "Des créneaux séparés de quelques picosecondes sont beaucoup trop rapprochés pour être distingués par les détecteurs de photons uniques habituels. Je développe des méthodes de mesure fondées sur le découpage optique ultrarapide et les interactions non linéaires, y compris la caractérisation complète de qudits temporels ultrarapides."),
               ]},
    },
    "quantum": {
        "en": {"title": "Quantum optics",
               "short": "At the level of single photons, light follows the strange rules of quantum physics. These can be harnessed for secure communication and new kinds of computing.",
               "intro": "Light is made of photons, and single photons obey quantum physics. A photon can be in a superposition of several states at once, and two photons can be entangled so that measuring one instantly tells you about the other. These properties make it possible to send messages whose security is guaranteed by the laws of physics, and to measure or image things more precisely than classical light allows.",
               "sections": [
                   ("Quantum communication",
                    "I study quantum key distribution and related protocols in realistic conditions: with ultrafast time-bin qubits, with high-dimensional states that tolerate more noise, and through real channels such as free-space links across a city and underwater channels. A recurring question is how to make quantum communication robust enough to leave the lab."),
                   ("Quantum sensing and imaging",
                    "Quantum correlations between photons can improve measurements. Recent work includes beam tracking beyond the limits of classical light and holography based on intensity interferometry with both quantum and classical light."),
                   ("Earlier work: structured light",
                    "During my PhD, I worked with “twisted” photons that carry orbital angular momentum. These structured photons can encode many dimensions of information in a single particle. I used them to study high-dimensional quantum cryptography, quantum cloning and hacking, and fundamental effects such as twisted light travelling slower than <em>c</em> in vacuum."),
               ]},
        "fr": {"title": "Optique quantique",
               "short": "À l’échelle du photon unique, la lumière obéit aux règles étranges de la physique quantique, qu’on peut exploiter pour des communications sûres et de nouveaux types de calcul.",
               "intro": "La lumière est faite de photons, et chaque photon obéit à la physique quantique. Un photon peut se trouver dans une superposition de plusieurs états à la fois, et deux photons peuvent être intriqués, de sorte que mesurer l’un renseigne instantanément sur l’autre. Ces propriétés permettent d’envoyer des messages dont la sécurité est garantie par les lois de la physique, et de mesurer ou d’imager plus précisément qu’avec la lumière classique.",
               "sections": [
                   ("Communications quantiques",
                    "J’étudie la distribution quantique de clés et des protocoles apparentés dans des conditions réalistes&nbsp;: avec des qubits temporels ultrarapides, avec des états de grande dimension plus tolérants au bruit, et à travers de vrais canaux, comme des liens en espace libre au-dessus d’une ville ou des canaux sous l’eau. Une question revient souvent&nbsp;: comment rendre les communications quantiques assez robustes pour sortir du laboratoire."),
                   ("Détection et imagerie quantiques",
                    "Les corrélations quantiques entre photons peuvent améliorer les mesures. Parmi mes travaux récents&nbsp;: le suivi d’un faisceau au-delà des limites de la lumière classique, et l’holographie par interférométrie d’intensité avec de la lumière quantique et classique."),
                   ("Travaux antérieurs&nbsp;: la lumière structurée",
                    "Pendant mon doctorat, j’ai travaillé avec des photons « torsadés » qui portent un moment angulaire orbital. Ces photons structurés peuvent encoder de nombreuses dimensions d’information dans une seule particule. Je les ai utilisés pour étudier la cryptographie quantique de grande dimension, le clonage et le piratage quantiques, ainsi que des effets fondamentaux comme la lumière torsadée qui se propage moins vite que <em>c</em> dans le vide."),
               ]},
    },
    "nonlinear": {
        "en": {"title": "Nonlinear optics",
               "short": "When light is intense enough, materials respond in unusual ways, letting light change colour or even control other light.",
               "intro": "Normally, light passes through glass or a crystal without changing. With intense enough light, the material starts to respond in a nonlinear way: light can change colour, split into pairs of photons, or switch other light on and off. I use these effects as tools to create, convert and measure quantum states of light, with a focus on telecom wavelengths that are compatible with today’s fibre networks.",
               "sections": [
                   ("Changing the colour of single photons",
                    "Different quantum technologies work best at different wavelengths. Quantum frequency translation shifts the colour of a single photon while preserving its quantum state. Using Bragg-scattering four-wave mixing in optical fibre, we translated broadband single photons efficiently and with low noise."),
                   ("All-optical switching and gating",
                    "A strong pump pulse can briefly change how a material responds to light, for example through the optical Kerr effect. This creates an optical switch that opens for only a fraction of a picosecond. Such ultrafast gates are central to how I measure time-bin states, and they also enable time-of-flight spectroscopy with very high time resolution."),
                   ("Sources of quantum light",
                    "Nonlinear processes such as spontaneous parametric down-conversion (χ²) and four-wave mixing (χ³) are the workhorses for generating photon pairs and squeezed light. I am interested in understanding and engineering these sources, including subtle effects such as gain-induced group delay at high pump power."),
               ]},
        "fr": {"title": "Optique non linéaire",
               "short": "Lorsque la lumière est assez intense, la matière réagit de façon inhabituelle&nbsp;: la lumière peut changer de couleur, ou même en contrôler une autre.",
               "intro": "Normalement, la lumière traverse le verre ou un cristal sans être modifiée. Avec une lumière assez intense, le matériau se met à réagir de façon non linéaire&nbsp;: la lumière peut changer de couleur, se scinder en paires de photons, ou allumer et éteindre une autre lumière. J’utilise ces effets comme outils pour créer, convertir et mesurer des états quantiques de la lumière, en particulier aux longueurs d’onde des télécommunications, compatibles avec les réseaux de fibre actuels.",
               "sections": [
                   ("Changer la couleur de photons uniques",
                    "Les différentes technologies quantiques fonctionnent mieux à des longueurs d’onde différentes. La conversion quantique de fréquence change la couleur d’un photon unique tout en préservant son état quantique. Grâce au mélange à quatre ondes par diffusion de Bragg dans une fibre optique, nous avons converti efficacement et avec peu de bruit des photons uniques à large bande."),
                   ("Commutation et découpage tout optiques",
                    "Une impulsion de pompe intense peut modifier brièvement la réponse d’un matériau à la lumière, par exemple par l’effet Kerr optique. On obtient ainsi un interrupteur optique qui ne s’ouvre que pendant une fraction de picoseconde. Ces portes ultrarapides sont au cœur de ma façon de mesurer les états temporels, et permettent aussi une spectroscopie par temps de vol à très haute résolution temporelle."),
                   ("Sources de lumière quantique",
                    "Des processus non linéaires comme la conversion paramétrique descendante spontanée (χ²) et le mélange à quatre ondes (χ³) sont les outils de base pour produire des paires de photons et de la lumière comprimée. Je m’intéresse à la compréhension et à la conception de ces sources, y compris des effets subtils comme le retard de groupe induit par le gain à forte puissance de pompe."),
               ]},
    },
}

HOME = {
    "en": {"h1": "I study light at its fastest and most quantum.",
           "lede": "I’m an experimental physicist in Ottawa. In the lab, I use extremely short pulses of light to explore and control quantum effects. The goal is faster, more secure ways to communicate and process information.",
           "desc": "Frédéric Bouchard, experimental physicist at the National Research Council Canada, working on ultrafast, quantum and nonlinear optics."},
    "fr": {"h1": "J’étudie la lumière dans ce qu’elle a de plus rapide et de plus quantique.",
           "lede": "Je suis physicien expérimental à Ottawa. Au laboratoire, j’utilise des impulsions de lumière extrêmement brèves pour explorer et contrôler des effets quantiques. L’objectif&nbsp;: des façons plus rapides et plus sûres de communiquer et de traiter l’information.",
           "desc": "Frédéric Bouchard, physicien expérimental au Conseil national de recherches Canada, spécialisé en optique ultrarapide, quantique et non linéaire."},
}

RESEARCH = {
    "en": {"title": "Research",
           "lede": "My research sits where three areas of optics meet. Ultrafast pulses give precise control over time, quantum optics turns single photons into carriers of information, and nonlinear optics provides the tools to create, convert and measure them.",
           "desc": "Research in ultrafast optics, quantum optics and nonlinear optics."},
    "fr": {"title": "Recherche",
           "lede": "Ma recherche se situe à la rencontre de trois domaines de l’optique. Les impulsions ultrarapides offrent un contrôle précis du temps, l’optique quantique fait des photons uniques des porteurs d’information, et l’optique non linéaire fournit les outils pour les créer, les convertir et les mesurer.",
           "desc": "Recherche en optique ultrarapide, optique quantique et optique non linéaire."},
}

PUBLICATIONS = {
    "en": {"title": "Publications",
           "lede": "A selection of papers that represent my work. The complete, up-to-date list is on Google Scholar.",
           "button": "Full list on Google Scholar ↗",
           "desc": "Selected publications by Frédéric Bouchard."},
    "fr": {"title": "Publications",
           "lede": "Une sélection d’articles représentatifs de mes travaux. La liste complète et à jour se trouve sur Google Scholar.",
           "button": "Liste complète sur Google Scholar ↗",
           "desc": "Publications choisies de Frédéric Bouchard."},
}

HL_PAGE = {
    "en": {"title": "Highlights", "lede": "Selected milestones: papers, awards and talks.",
           "desc": "Highlights: papers, awards and talks."},
    "fr": {"title": "Faits saillants", "lede": "Quelques jalons choisis&nbsp;: articles, prix et présentations.",
           "desc": "Faits saillants&nbsp;: articles, prix et présentations."},
}

ABOUT = {
    "en": {"title": "About",
           "desc": "About Frédéric Bouchard: background, positions and awards.",
           "bio": [
               "I’m a Research Officer in the Ultrafast Quantum Optics Group at the National Research Council Canada (NRC) in Ottawa. My work explores how ultrafast optical pulses and nonlinear interactions can be used to generate, control and measure quantum states of light, with applications in quantum communication and photonic quantum information processing.",
               "I did all my studies in physics at the University of Ottawa, finishing with a PhD at the Max Planck Centre for Extreme and Quantum Photonics. There I worked on structured light, high-dimensional quantum states and quantum communication with twisted photons, including a research stay at the Institute for Quantum Optics and Quantum Information in Vienna. I joined NRC in 2019.",
           ],
           "lists": [
               ("Positions", [("2022–", "Research Officer, National Research Council Canada"),
                              ("2019–2022", "Research Associate, National Research Council Canada"),
                              ("2018", "Visiting Researcher, IQOQI Vienna")]),
               ("Education", [("2019", "PhD in Physics, University of Ottawa"),
                              ("2016", "MSc in Physics, University of Ottawa"),
                              ("2014", "BSc in Physics, University of Ottawa")]),
               ("Awards", [("2025", "SPIE Early Career Achievement Award"),
                           ("2025", "NRC Outstanding Achievement Award"),
                           ("2019", "Lindau Nobel Laureate Meeting"),
                           ("2016", "Vanier Canada Graduate Scholarship"),
                           ("2014", "University Silver Medal, University of Ottawa")]),
           ]},
    "fr": {"title": "À propos",
           "desc": "À propos de Frédéric Bouchard&nbsp;: parcours, postes et distinctions.",
           "bio": [
               "Je suis agent de recherche au sein du Groupe d’optique quantique ultrarapide du Conseil national de recherches Canada (CNRC), à Ottawa. Mes travaux portent sur l’utilisation des impulsions optiques ultrarapides et des interactions non linéaires pour générer, contrôler et mesurer des états quantiques de la lumière, avec des applications en communications quantiques et en traitement photonique de l’information quantique.",
               "J’ai fait toutes mes études en physique à l’Université d’Ottawa, jusqu’au doctorat au Centre Max Planck pour la photonique extrême et quantique. J’y ai travaillé sur la lumière structurée, les états quantiques de grande dimension et les communications quantiques avec des photons torsadés, notamment lors d’un séjour de recherche à l’Institut d’optique quantique et d’information quantique de Vienne. Je me suis joint au CNRC en 2019.",
           ],
           "lists": [
               ("Postes", [("2022–", "Agent de recherche, Conseil national de recherches Canada"),
                           ("2019–2022", "Associé de recherche, Conseil national de recherches Canada"),
                           ("2018", "Chercheur invité, IQOQI Vienne")]),
               ("Formation", [("2019", "Doctorat en physique, Université d’Ottawa"),
                              ("2016", "Maîtrise en physique, Université d’Ottawa"),
                              ("2014", "Baccalauréat en physique, Université d’Ottawa")]),
               ("Distinctions", [("2025", "Prix SPIE Early Career Achievement"),
                                 ("2025", "Prix d’excellence du CNRC"),
                                 ("2019", "Rencontre des lauréats du prix Nobel de Lindau"),
                                 ("2016", "Bourse d’études supérieures du Canada Vanier"),
                                 ("2014", "Médaille d’argent de l’Université d’Ottawa")]),
           ]},
}

NOT_FOUND = {"en": ("Page not found", "This page doesn’t exist, or it has moved.", "Go to the home page →"),
             "fr": ("Page introuvable", "Cette page n’existe pas ou a été déplacée.", "Aller à l’accueil →")}

# ---------------------------------------------------------------- rendering
def strip_tags(s):
    import re
    return html.unescape(re.sub(r"<[^>]+>", "", s))

def layout(lang, key, title, desc, body):
    other = "fr" if lang == "en" else "en"
    t = T[lang]
    active = SECTION_OF.get(key, key)
    cur = ' aria-current="page"'
    nav = "".join(
        f'<li><a href="{URLS[k][lang]}"{cur if k == active else ""}>{en if lang == "en" else fr}</a></li>'
        for k, en, fr in NAV)
    page_title = "Frédéric Bouchard" if key == "home" else f"{strip_tags(title)} · Frédéric Bouchard"
    url, alt = URLS.get(key, {}).get(lang), URLS.get(key, {}).get(other)
    alts = ""
    if url:
        alts = (f'<link rel="canonical" href="{DOMAIN}{url}">\n'
                f'<link rel="alternate" hreflang="en" href="{DOMAIN}{URLS[key]["en"]}">\n'
                f'<link rel="alternate" hreflang="fr" href="{DOMAIN}{URLS[key]["fr"]}">\n')
    alt_href = alt or URLS["home"][other]
    en_btn = ('<span aria-current="true">EN</span>' if lang == "en" else f'<a href="{alt_href}" hreflang="en" lang="en">EN</a>')
    fr_btn = ('<span aria-current="true">FR</span>' if lang == "fr" else f'<a href="{alt_href}" hreflang="fr" lang="fr">FR</a>')
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(page_title)}</title>
<meta name="description" content="{html.escape(strip_tags(desc))}">
{alts}<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&amp;display=swap">
<link rel="stylesheet" href="/assets/style.css">
</head>
<body>
<a class="skip" href="#main">{t["skip"]}</a>
<header>
  <div class="wrap bar">
    <a class="brand" href="{URLS["home"][lang]}">Frédéric Bouchard</a>
    <div class="lang" role="group" aria-label="{t["lang"]}">{en_btn}{fr_btn}</div>
    <nav aria-label="{t["menu"]}"><ul>{nav}</ul></nav>
  </div>
</header>
<main id="main" class="wrap">
{body}
</main>
<footer>
  <div class="wrap">
    <span>© Frédéric Bouchard</span>
    <a href="{SCHOLAR}" rel="noopener">{t["scholar"]}</a>
  </div>
</footer>
</body>
</html>
"""

def card(lang, k):
    a = AREA[k][lang]
    return (f'<a class="card" href="{URLS[k][lang]}">{svg(k)}<h3>{a["title"]}</h3>'
            f'<p>{a["short"]}</p><span class="go">{T[lang]["more"]}</span></a>')

def pub_item(p):
    return (f'<li><span class="date">{p["year"]}</span><span><span class="ptitle">{html.escape(p["title"])}</span>'
            f'<span class="authors">{html.escape(p["authors"]).replace(". ", ".&nbsp;").replace("F.&nbsp;Bouchard", "<strong>F.&nbsp;Bouchard</strong>")}</span>'
            f'<span class="venue"><em>{html.escape(p["venue"])}</em></span></span></li>')

def hl_list(lang, items):
    return '<ul class="rows">' + "".join(
        f'<li><span class="date">{h["year"]}</span><span>{h[lang]}</span></li>' for h in items) + "</ul>"

def portrait():
    for name in ("portrait.jpg", "portrait.jpeg", "portrait.png", "portrait.webp"):
        if (ROOT / "assets" / name).exists():
            return f'<img class="portrait" src="/assets/{name}" alt="Frédéric Bouchard" width="200" height="200">'
    return '<div class="portrait placeholder" aria-hidden="true">FB</div>'

def page_home(lang):
    h, t = HOME[lang], T[lang]
    body = f"""<div class="hero">
  {portrait()}
  <div>
    <p class="eyebrow">{t["role"]}</p>
    <h1>{h["h1"]}</h1>
    <p class="lede">{h["lede"]}</p>
  </div>
</div>
<section>
  <div class="head"><h2>{RESEARCH[lang]["title"]}</h2><a class="more" href="{URLS["research"][lang]}">{t["all_research"]}</a></div>
  <div class="cards">{"".join(card(lang, k) for k in AREAS)}</div>
</section>
<section>
  <div class="head"><h2>{HL_PAGE[lang]["title"]}</h2><a class="more" href="{URLS["highlights"][lang]}">{t["all_highlights"]}</a></div>
  {hl_list(lang, HIGHLIGHTS[:3])}
</section>"""
    return layout(lang, "home", "", h["desc"], body)

def page_research(lang):
    r = RESEARCH[lang]
    body = f"""<div class="intro"><h1>{r["title"]}</h1><p class="lede">{r["lede"]}</p></div>
<section class="flush"><div class="cards">{"".join(card(lang, k) for k in AREAS)}</div></section>"""
    return layout(lang, "research", r["title"], r["desc"], body)

def page_area(lang, k):
    a, t = AREA[k][lang], T[lang]
    secs = "".join(f"<h2>{h}</h2><p>{p}</p>" for h, p in a["sections"])
    pubs = [p for p in PUBS if k in p["areas"]]
    others = "".join(card(lang, o) for o in AREAS if o != k)
    body = f"""<p class="crumb"><a href="{URLS["research"][lang]}">{t["back"]}</a></p>
<div class="area-hero">
  <div><h1>{a["title"]}</h1><p class="lede">{a["intro"]}</p></div>
  {svg(k, "big")}
</div>
<section><div class="prose">{secs}</div></section>
<section>
  <h2>{t["related"]}</h2>
  <ul class="rows pubs">{"".join(pub_item(p) for p in pubs)}</ul>
</section>
<section>
  <h2>{t["other"]}</h2>
  <div class="cards two">{others}</div>
</section>"""
    return layout(lang, k, a["title"], a["short"], body)

def page_publications(lang):
    p = PUBLICATIONS[lang]
    sel = [x for x in PUBS if x["selected"]]
    body = f"""<div class="intro"><h1>{p["title"]}</h1><p class="lede">{p["lede"]}</p>
<p><a class="button" href="{SCHOLAR}" rel="noopener">{p["button"]}</a></p></div>
<section class="flush"><ul class="rows pubs">{"".join(pub_item(x) for x in sel)}</ul></section>"""
    return layout(lang, "publications", p["title"], p["desc"], body)

def page_highlights(lang):
    p = HL_PAGE[lang]
    body = f"""<div class="intro"><h1>{p["title"]}</h1><p class="lede">{p["lede"]}</p></div>
<section class="flush">{hl_list(lang, HIGHLIGHTS)}</section>"""
    return layout(lang, "highlights", p["title"], p["desc"], body)

def page_about(lang):
    a = ABOUT[lang]
    bio = "".join(f"<p>{x}</p>" for x in a["bio"])
    lists = "".join(
        f'<div><h2>{h}</h2><ul class="rows compact">' +
        "".join(f'<li><span class="date">{d}</span><span>{x}</span></li>' for d, x in items) + "</ul></div>"
        for h, items in a["lists"])
    body = f"""<div class="about">
  {portrait()}
  <div><h1>{a["title"]}</h1><div class="prose">{bio}</div></div>
</div>
<section class="facts">{lists}</section>"""
    return layout(lang, "about", a["title"], a["desc"], body)

def page_404():
    blocks = "".join(f'<div lang="{l}"><h1>{h}</h1><p class="lede">{p}</p><p><a href="{URLS["home"][l]}">{g}</a></p></div>'
                     for l, (h, p, g) in NOT_FOUND.items())
    return layout("en", "404", "Page not found", "Page not found", f'<div class="intro notfound">{blocks}</div>')

# ---------------------------------------------------------------- write
def write(url, content):
    path = OUT / url.strip("/") / "index.html" if url != "/" else OUT / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    if url.startswith("/fr/"):  # French spacing inside guillemets
        content = content.replace("« ", "«&nbsp;").replace(" »", "&nbsp;»")
    path.write_text(content, encoding="utf-8")

def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    for lang in ("en", "fr"):
        write(URLS["home"][lang], page_home(lang))
        write(URLS["research"][lang], page_research(lang))
        for k in AREAS:
            write(URLS[k][lang], page_area(lang, k))
        write(URLS["publications"][lang], page_publications(lang))
        write(URLS["highlights"][lang], page_highlights(lang))
        write(URLS["about"][lang], page_about(lang))
    (OUT / "404.html").write_text(page_404(), encoding="utf-8")
    # Old URLs from the previous site.
    (OUT / "_redirects").write_text(
        "/index.html / 301\n/about.html /about/ 301\n/research.html /research/ 301\n"
        "/publications.html /publications/ 301\n/news.html /highlights/ 301\n"
        "/talks.html /highlights/ 301\n/cv.html /about/ 301\n/contact.html / 301\n", encoding="utf-8")
    pages = sum(1 for _ in OUT.rglob("*.html"))
    print(f"Built {pages} pages into {OUT.relative_to(ROOT)}/")

if __name__ == "__main__":
    main()
