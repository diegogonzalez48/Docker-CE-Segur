"""Genera els dibuixos del web.

    python3 eines/dibuixos/genera.py    ->  docs/assets/images/*.svg

Els SVG es desen al repositori: el web no carrega cap script ni cap CDN.
Per canviar un dibuix, edita aquest fitxer i torna'l a executar; no retoquis
els SVG a mà. L'estil (estil.py) és el mateix a tots els mòduls.
"""
from estil import *


def vm_contenidor():
    d = Dibuix("vm-o-contenidor", 440, "La diferència és el nucli",
        "Cada màquina virtual porta el seu sistema operatiu sencer, amb nucli propi, damunt d'un hipervisor. Els contenidors porten només l'aplicació i les llibreries i comparteixen el nucli de l'amfitrió.")
    def b(x, y, w, h, t, c, ple=False): d.caixa(x, y, w, h, C[c][0] if ple else C[c][1], C[c][0], 6, 1.6); d.text(x + w / 2, y + h / 2 + 5, t, 14, "#ffffff" if ple else C[c][0], pes=700)
    d.text(203, 76, "Màquines virtuals", 16, BLAU, pes=700); d.text(597, 76, "Contenidors", 16, TEAL, pes=700)
    for i in range(2): x = 28 + i * 180; b(x, 90, 170, 32, "Aplicació", "o"); b(x, 126, 170, 32, "Llibreries", "g"); b(x, 162, 170, 32, "Sistema operatiu", "b"); b(x, 198, 170, 36, "NUCLI propi", "v", True)
    b(28, 244, 350, 34, "Hipervisor (Proxmox)", "l"); b(28, 284, 350, 34, "Maquinari", "g")
    for i in range(3): x = 422 + i * 118; b(x, 126, 112, 32, "Aplicació", "o"); b(x, 162, 112, 32, "Llibreries", "g")
    b(422, 204, 350, 34, "Docker Engine", "l"); b(422, 244, 350, 34, "UN SOL NUCLI, compartit", "v", True); b(422, 284, 350, 34, "Maquinari", "g")
    d.nota(334, "Per això un contenidor arrenca en un moment i ocupa poc.", "I per això aïlla menys: una fallada del nucli afecta tots els contenidors i l'amfitrió.", "Programes de qui no et refies del tot: en una màquina virtual.")
    return d


def cicle():
    d = Dibuix("cicle-contenidor", 400, "La vida d'un contenidor",
        "D'una imatge se'n crea un contenidor, s'engega, s'atura, es pot tornar a engegar i s'esborra. Docker run crea i engega alhora. En esborrar-lo es perden els canvis que no eren en un volum.")
    d.bloc(100, 130, 140, 66, "Imatge", "només lectura", c="l"); d.bloc(330, 130, 130, 66, "Creat", c="g"); d.bloc(570, 130, 150, 66, "En marxa", c="t", ple=True); d.bloc(570, 260, 150, 60, "Aturat", "els canvis hi són", c="o"); d.bloc(300, 260, 190, 60, "Esborrat", "els canvis, també", c="v", ple=True)
    d.linia([(172, 130), (262, 130)], TINTA, 2.8, fletxa=True); d.text(217, 120, "create", 13, pes=700, mono=True); d.linia([(397, 130), (492, 130)], TINTA, 2.8, fletxa=True); d.text(445, 120, "start", 13, pes=700, mono=True)
    d.linia([(550, 165), (550, 228)], TARONJA, 2.8, fletxa=True); d.text(540, 202, "stop", 13, TARONJA, "end", 700, True); d.linia([(600, 228), (600, 165)], TEAL, 2.8, fletxa=True); d.text(612, 202, "start", 13, TEAL, "start", 700, True); d.linia([(493, 260), (398, 260)], VERMELL, 2.8, fletxa=True); d.text(446, 250, "rm", 13, VERMELL, pes=700, mono=True)
    d.linia([(100, 95), (100, 74), (570, 74), (570, 95)], LILA, 2.8, fletxa=True); d.etiqueta(335, 74, "docker run = create + start", LILA, FONS, 13, True)
    d.nota(310, "El que ha de sobreviure va en un volum. La resta ha de poder desaparèixer sense pena.", "De la mateixa imatge en surten tants contenidors com vulguis, i cadascun té els seus canvis.")
    return d


def compose():
    d = Dibuix("compose-xarxes", 420, "La base de dades no ha de poder sortir ni ser vista",
        "El navegador arriba al proxy només per 127.0.0.1:8080. El proxy i l'aplicació comparteixen la xarxa frontal. L'aplicació i la base de dades comparteixen la xarxa interna, que no té sortida.")
    d.zona(180, 66, 360, 210, "xarxa «frontal»", "t"); d.zona(420, 96, 352, 210, "", "o"); d.text(758, 119, "xarxa «interna» · sense sortida", 15, TARONJA, "end", 700)
    d.pc(74, 180, BLAU); d.text(74, 224, "Navegador", 15, pes=700); d.linia([(108, 180), (218, 180)], BLAU, 3, fletxa=True); d.text(92, 142, "127.0.0.1:8080", 13, BLAU, mono=True, pes=600)
    d.bloc(290, 180, 136, 76, "proxy", "Nginx", c="t", ple=True); d.bloc(480, 190, 104, 76, "app", "Python", c="l", ple=True); d.disc(676, 190, 96, 64, "o"); d.text(676, 246, "db", 15, pes=700); d.text(676, 265, "PostgreSQL 18", 13, SUAU)
    d.linia([(360, 180), (426, 184)], TINTA, 2.8, fletxa=True); d.linia([(534, 190), (624, 190)], TINTA, 2.8, fletxa=True)
    d.linia([(290, 220), (290, 290), (600, 290)], VERMELL, 2.6, "6 4"); d.creu(600, 290)
    d.nota(322, "El proxy no pot parlar amb la base: no comparteixen cap xarxa.", "Publicar com a «8080:80», sense adreça, obre el port a tota l'aula. Amb 127.0.0.1, només a tu.", "La base no publica cap port: l'aplicació la troba pel nom, «db».")
    return d


def dades():
    d = Dibuix("on-viuen-les-dades", 380, "On van a parar els fitxers",
        "Un volum el gestiona Docker i sobreviu al contenidor. Un bind és una carpeta teva muntada a dins, millor de només lectura. Un tmpfs viu a la memòria i desapareix.")
    d.text(150, 76, "Amfitrió", 15, SUAU, pes=700); d.text(486, 76, "Contenidor", 15, SUAU, pes=700); d.text(700, 76, "En esborrar-lo", 15, SUAU, pes=700)
    for i, (t, a, b, r, c) in enumerate((("volum", "gestionat per Docker", "/var/lib/postgresql", "es queda", "t"), ("bind · ro", "una carpeta teva", "/usr/share/nginx/html", "es queda", "b"), ("tmpfs", "memòria RAM", "/tmp", "desapareix", "v"))):
        y = 116 + i * 66; d.caixa(28, y - 25, 244, 50, C[c][1], C[c][0], 8, 1.7); d.text(150, y + 5, a, 14, C[c][0], pes=700); d.linia([(276, y), (376, y)], C[c][0], 3, fletxa=True); d.text(326, y - 9, t, 13, C[c][0], pes=700); d.caixa(380, y - 25, 212, 50, FONS, C[c][0], 8, 1.7); d.text(486, y + 5, b, 13, mono=True); d.text(700, y + 5, r, 15, C[c][0], pes=700)
    d.nota(296, "Un bind amb permís d'escriptura deixa que el contenidor canviï fitxers de l'amfitrió: posa-hi :ro.", "No muntis mai /var/run/docker.sock: qui el té, mana a tot l'equip.")
    return d


desa(vm_contenidor, cicle, dades, compose)
