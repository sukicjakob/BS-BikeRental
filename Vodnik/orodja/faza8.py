# -*- coding: utf-8 -*-
"""Vsebina vodnika: FAZA 8 – Za razmislek (samo vprašanja iz izvirne naloge, brez odgovorov)."""


def faza(g):
    g.h1('FAZA 8 – Nadaljnji razvoj in optimizacija sistema')
    g.h2('Za razmislek')
    g.p('Do sedaj ste zgradili osnovni sistem za izposojo koles, ki vključuje:', keep_next=True)
    g.bullets(['vodenje koles', 'proces izposoje', 'cenik', 'analitiko', 'integracije'])
    g.p('Sedaj razmislite, kako bi tak sistem uporabili v realnem podjetju. Razmislite in opišite, kako bi sistem:', keep_next=True)
    g.bullets([
        'izboljšali z vidika zmogljivosti',
        'izboljšali z vidika uporabniške izkušnje',
        'naredili bolj razširljiv',
    ])
    g.p('Pri razmisleku si lahko pomagate z vprašanji:', keep_next=True)
    g.bullets([
        'Ali bi bilo smiselno optimizirati določene izračune (npr. Total Amount)?',
        'Kako bi izboljšali hitrost delovanja pri večjem številu podatkov?',
        'Ali bi določeno logiko lahko prestavili iz strani (Page) v Codeunit?',
        'Kako bi sistem prilagodili za več vrst izposoje (ne samo kolesa)?',
        'Kaj bi se zgodilo, če bi imeli 10.000+ izposoj?',
        'Kaj bi se zgodilo, če bi dva uporabnika hkrati začela izposojo z istim kolesom? Ali zaklepanje zapisov (LockTable) iz Naloge 2.3 to zanesljivo prepreči in kakšen vpliv ima na zmogljivost?',
        'Kako bi izboljšali preglednost za uporabnika (stran, filtri, akcije)?',
        'Katere dodatne funkcionalnosti bi lahko dodali (npr. rezervacije, servis, obvestila)?',
    ])
    g.p('Svoj razmislek zapišite in ga predstavite mentorju. Ta faza nima korakov in kode.')
