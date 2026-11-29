"""Case citation errata: slips in the textbook indexes and the syllabus transcriptions (a letter misread in a party's
name, a digit dropped from a G.R. number, a reporter volume and year that cannot go together). Runs after the data
builders, over every list of cases; safe to run twice. Each correction is logged for the About page."""
import json, glob, os, re
D = '/home/claude/site/data/'
# [name contains, old citation or None (any), new name or None, new citation or None, basis]
E = [
 # --- names misread in the Political Law index
 ['Jational Power Corporation v. Spouses Chiong', None, 'National Power Corporation v. Spouses Chiong', None, 'name misread in the index'],
 ['Brancisco Chavez v. Raul Gonzales', None, 'Francisco Chavez v. Raul Gonzales', None, 'name misread in the index'],
 ['Epralinag v. The Division Superintendent of Schools of Cebu', None, 'Ebralinag v. The Division Superintendent of Schools of Cebu', 'G.R. No. 95770, March 1, 1993', 'name misread in the index; date supplied from the same case listed elsewhere'],
 ['Gilverio v. CA', None, 'Silverio v. CA', None, 'name misread in the index'],
 ['People v. Mojelio', None, 'People v. Mojello', None, 'name misread in the index'],
 ['S8People v. Olivares, Jr., et al', None, 'People v. Olivares, Jr., et al', None, 'stray characters in the index'],
 ['Government of Hong Kong Special Administrative Region’ v. Mufioz', None, 'Government of Hong Kong Special Administrative Region v. Muñoz', None, 'name misread in the index'],
 ['Bjercito Estrada v. Sandiganbayan', None, 'Ejercito Estrada v. Sandiganbayan', None, 'name misread in the index'],
 ['Pge-Llamanzares v. COMELEC', None, 'Poe-Llamanzares v. COMELEC', None, 'name misread in the index'],
 ['Ill v. House of Representatives Electoral Tribunal', None, 'Bengson III v. House of Representatives Electoral Tribunal', None, 'name cut off in the index'],
 ['Bengzon III v. House of Representatives Electoral Tribunal', None, 'Bengson III v. House of Representatives Electoral Tribunal', None, 'the petitioner is Antonio Bengson III'],
 ['Go v. Republic', 'G.R. No. 170603, January 27, 2007', 'So v. Republic', 'G.R. No. 170603, January 29, 2007', 'G.R. No. 170603 is So v. Republic, decided January 29, 2007'],
 ['So v. Republic', 'G.R. No. 170603, January 27, 2007', None, 'G.R. No. 170603, January 29, 2007', 'decided January 29, 2007'],
 ['Alarilla v. Sandiganbayan', 'G.R. Nos. 236177', None, 'G.R. Nos. 236177-210, February 3, 2021', 'citation cut off; completed from the same case listed elsewhere'],
 ['Soliven v. Makasiar', 'G.R. No. L-82585, November 14, 1988', None, 'G.R. No. 82585, November 14, 1988', 'the docket number carries no “L-” prefix'],
 ['Silverio v. Republic', 'G.R. No. 174689, October 19, 2007', None, 'G.R. No. 174689, October 22, 2007', 'promulgated October 22, 2007'],
 ['Republic v. Cagandahan', 'G.R. No. 166676', None, 'G.R. No. 166676, September 12, 2008', 'date supplied'],
 # --- syllabus transcriptions
 ['People v. Santoclides', None, 'People v. Santocildes', None, 'name as it appears in the decision'],
 ['People v. Olivarez', 'GR 77865 December 4 People v. Base, GR 109773, March 30, 2000', None, 'GR 77865, December 4, 1998', 'two cases had run together; People v. Base is listed on its own'],
 ['People v. Quidato', 'GR 117160 or 6 October 1, 1998', None, 'GR 117401, October 1, 1998', 'People v. Quidato, Jr. is G.R. No. 117401'],
 ['Dimatulac v. Villalon', 'GR 127107', 'Dimatulac v. Villon', 'GR 127107, October 12, 1998', 'respondent is Judge Villon; decided October 12, 1998'],
 ['Dimatulac v. Villon', 'GR 127107 October 12, 1999', None, 'GR 127107, October 12, 1998', 'decided October 12, 1998'],
 ['People v. Magbanua', 'G.R. No. 12888, December 3, 1999', None, 'G.R. No. 128888, December 3, 1999', 'a digit was dropped from the G.R. number'],
 ['People v. Bravo', 'GR 13562', None, 'GR 135562, November 22, 1999', 'a digit was dropped from the G.R. number'],
 ['People v. Bongcuaran', None, 'People v. Bongcarawan', 'GR 143944, July 11, 2002', 'name as it appears in the decision'],
 ['Reyas v. NHA', None, 'Reyes v. NHA', 'GR 147511, Jan. 20, 2003', 'name as it appears in the decision'],
 ['Villalon v. Chan', 'G.R. No. 167710, 5 June 2009, 588 SCRA 550', None, 'G.R. No. 196508, September 24, 2014', 'the syllabus repeats the citation of People v. De Grano; Villalon v. Chan is G.R. No. 196508'],
 ['Diocese of Bacolod v. COMELEC', 'GR No. 2015728, 21 January 2015', None, 'GR No. 205728, 21 January 2015', 'an extra digit in the G.R. number'],
 ['Imbong v. Ochoa', 'GR 20481, April 8, 2014', None, 'GR 204819, April 8, 2014', 'a digit was dropped from the G.R. number'],
 ['Imbong v. Ochoa', 'GR 205819, April 8, 2014', None, 'GR 204819, April 8, 2014', 'the lead case is G.R. No. 204819'],
 ['Jalosojos v. COMELEC', None, 'Jalosjos v. COMELEC', None, 'name as it appears in the decision'],
 ['People v. Nitafan', 'GR 707964-66 February 1, 1999', None, 'GR 107964-66, February 1, 1999', 'first digit misread'],
 ['Soliven v. Makasiar', 'GR 8287, Nov. 14 1981', None, 'GR 82585, Nov. 14, 1988', 'G.R. No. 82585, decided November 14, 1988'],
 # --- Civil Law index: a reporter volume and a year that cannot go together
 ['Miciano', '50 Phil. 867 [1924]', None, '50 Phil. 867 [1927]', 'volume 50 of the Philippine Reports covers 1927'],
 ['Wolf', '144 SCRA 584 [2004]', 'Moreño-Lentfer vs. Wolff', '441 SCRA 584 [2004]', 'volume digits transposed; name as it appears in the decision'],
 ['City of Cebu vs. Piccio', '110 Phil. 870 [1969]', None, '110 Phil. 870 [1960]', 'volume 110 covers 1960'],
 ['Layugan', '107 SCRA 363 [1988]', None, '167 SCRA 363 [1988]', 'volume 167, not 107, covers 1988'],
 ['Patente vs. Omega', '93 Phil. 218 [1958]', None, '93 Phil. 218 [1953]', 'volume 93 covers 1953'],
 ['Bañez vs. Court of Appeals', '595 SCRA 15 [1974]', None, '59 SCRA 15 [1974]', 'volume 59, not 595, covers 1974'],
 ['Bunye vs. Sandiganbayan', '306 SCRA 663 [1997]', None, '306 SCRA 663 [1999]', 'volume 306 covers 1999'],
 ['Massive Construction', '23 SCRA 1 [1993]', None, '223 SCRA 1 [1993]', 'volume 223, not 23, covers 1993'],
 ['Ang vs. Court of Appeals', '70 SCRA 286 [1989]', None, '170 SCRA 286 [1989]', 'volume 170, not 70, covers 1989'],
 ['Platinum Plans', '418 SCRA 156 [2006]', None, '488 SCRA 156 [2006]', 'volume 488, not 418, covers 2006'],
 ['Javellana', '43 Phil. 880 [1920]', None, '43 Phil. 880 [1922]', 'volume 43 covers 1922'],
 ['Nakpil', '144 SCRA 796 [1980]', None, '144 SCRA 596 [1986]', 'the case is at 144 SCRA 596 (1986), as cited elsewhere in the same index'],
 ['Wilson vs. Berkenkotter', '92 Phil. 918 [1955]', None, '92 Phil. 918 [1953]', 'decided April 20, 1953'],
 ['Pasay City Government', '132 SCRA 156 [1987]', None, '132 SCRA 156 [1984]', 'volume 132 covers 1984'],
 ['Insular Bank of Asia and America', '159 SCRA 133 [1985]', None, '159 SCRA 133 [1988]', 'volume 159 covers 1988'],
 ['Umali vs. Miclat', '105 Phil. 1109 [1957]', None, '105 Phil. 1109 [1959]', 'volume 105 covers 1959'],
 ['Beduya', '14 Phil. 397 [1906]', None, '14 Phil. 397 [1909]', 'volume 14 covers 1909'],
 ['Far Eastern Surety', '83 Phil. 305 [1969]', None, '83 Phil. 305 [1949]', 'volume 83 covers 1949'],
 ['Gardner vs. Court of Appeals', '27 SCRA 399 [1977]', None, '80 SCRA 399 [1977]', 'the case is at 80 SCRA 399 (1977), as cited elsewhere in the same index'],
 ['Cursino vs. Bautista', '176 SCRA 65 [1969]', None, '176 SCRA 65 [1989]', 'volume 176 covers 1989'],
 ['Velasco vs. Masa', '10 Phil. 279 [1928]', None, '10 Phil. 279 [1908]', 'volume 10 covers 1908'],
 ['Yap Unki', '14 Phil. 602 [1929]', None, '14 Phil. 602 [1909]', 'volume 14 covers 1909'],
 ['E.G.V. Realty', '310 SCRA 657 [1997]', None, '310 SCRA 657 [1999]', 'volume 310 covers 1999'],
 ['California Bus Lines', '418 SCRA 297 [2005]', None, '418 SCRA 297 [2003]', 'volume 418 covers 2003'],
 ['Mandanas', '7 SCRA 391 [1966]', None, '17 SCRA 391 [1966]', 'volume 17, not 7, covers 1966'],
 ['Dy Tieng Piao', '43 Phil. 873 [1932]', None, '43 Phil. 873 [1922]', 'volume 43 covers 1922'],
 ['Tapia Vda. de Jones', '60 Phil. 756 [1954]', None, '60 Phil. 756 [1934]', 'volume 60 covers 1934'],
 ['Tongoy vs. Court of Appeals', '123 SCRA 99 [1993]', None, '123 SCRA 99 [1983]', 'volume 123 covers 1983'],
 ['Tongoy vs. Court of Appeals', '123 SCRA 99 [1933]', None, '123 SCRA 99 [1983]', 'volume 123 covers 1983'],
 ['Azcona vs. Jamandre', '151 SCRA 317 [1984]', None, '151 SCRA 317 [1987]', 'volume 151 covers 1987'],
 ['Alsua', '92 SCRA 332 [1970]', None, '92 SCRA 332 [1979]', 'volume 92 covers 1979'],
 ['Hernaez', '45 Phil. 746 [1926]', None, '45 Phil. 746 [1924]', 'decided January 15, 1924'],
 ['Mutuc', '61 SCRA 22 [1972]', None, '61 SCRA 22 [1974]', 'volume 61 covers 1974'],
 ['Goldloop', '521 SCRA 131 [2004]', None, '521 SCRA 131 [2007]', 'volume 521 covers 2007'],
 ['Olino vs. Medina', '13 Phil. 379 [1929]', None, '13 Phil. 379 [1909]', 'volume 13 covers 1909'],
 ['Asuncion vs. Court of Appeals', '150 SCRA 353 [1587]', None, '150 SCRA 353 [1987]', 'year misprinted'],
 ['Dalay vs. Aquiatin', '47 Phil. 951 [1951]', None, '47 Phil. 951 [1925]', 'volume 47 covers 1925'],
 ['Poncio', '103 Phil. 655 [1988]', None, '103 Phil. 655 [1958]', 'volume 103 covers 1958'],
 ['Khan vs. Asuncion', '19 SCRA 996 [1991]', None, '19 SCRA 996 [1967]', 'volume 19 covers 1967'],
 ['Victoriano vs. Court of Appeals', '194 SCRA 19 [1913]', None, '194 SCRA 19 [1991]', 'year digits transposed'],
 ['Colbert vs. Bachrach', '12 Phil. 83 [1929]', None, '12 Phil. 83 [1908]', 'volume 12 covers 1908'],
 ['Lita Enterprises', '129 SCRA 79 [1987]', None, '129 SCRA 79 [1984]', 'volume 129 covers 1984'],
 ['Arsenal vs. Intermediate Appellate Court', '143 SCRA 40 [1980]', None, '143 SCRA 40 [1986]', 'volume 143 covers 1986'],
 ['Metropolitan Waterworks', '143 SCRA 20 [2006]', None, '143 SCRA 20 [1986]', 'volume 143 covers 1986'],
 ['Go Ong vs. Court of Appeals', '154 SCRA 270 [1970]', None, '154 SCRA 270 [1987]', 'volume 154 covers 1987'],
 ['Mejia de Lucas', '100 Phil. 277 [1950]', None, '100 Phil. 277 [1956]', 'volume 100 covers 1956'],
 ['Cuaycong vs. Ruiz', '80 Phil. 170 [1948]', None, '86 Phil. 170 [1950]', 'the case is at 86 Phil. 170 (1950), as cited elsewhere in the same index'],
 ['Velez vs. Ramas', '40 Phil. 787 [1919]', None, '40 Phil. 787 [1920]', 'decided February 3, 1920'],
 ['Lao Lim vs. Court of Appeals', '191 SCRA 150 [1991]', None, '191 SCRA 150 [1990]', 'decided October 31, 1990'],
 ['Catindig', '74 SCRA 83 [1977]', None, '74 SCRA 83 [1976]', 'volume 74 covers 1976'],
 # Con Law 2 syllabus: dates and names checked against the decision text while digesting
 ['Macapagal-Arroyo v. People of the Philippines', 'G.R. No. 220598, July 21, 2016', None, 'G.R. No. 220598, July 19, 2016', 'the decision is dated July 19, 2016'],
 ['Mison v. Gallegas', 'GR No. 210759, 23 June 2016', 'Mison v. Gallegos', 'GR No. 210759, 23 June 2015', 'the respondent is Judge Gallegos; decided June 23, 2015'],
 ['Pollo v. Karina Constantino', 'GR 181881, October 8, 2011', 'Pollo v. Constantino-David', 'GR 181881, October 18, 2011', 'decided October 18, 2011'],
 ['Disini v. The Secretary of Justice', 'GR No. 203335, February 11, 2014', None, 'GR No. 203335, February 18, 2014', 'decided February 18, 2014'],
 ['Phil. Amusement Gaming Corp. v. De Guzman', 'GR No. 208261,744 SCRA 153, 2015', None, 'GR No. 208261, December 8, 2014, 744 SCRA 153', 'decided December 8, 2014'],
 ['Gov’t of Hong Kong Special Administrative Region v. Munoz', 'GR No. 207342, 16 August 2016', 'Gov’t of Hong Kong Special Administrative Region v. Muñoz', None, 'the respondent is Juan Antonio Muñoz'],
]

# Names spelled two ways for the same reported case: [citation contains, wrong, right]
N = [
 ['148 SCRA 635', 'Baysaw', 'Boysaw'], ['148 SCRA 635', 'Interphil. Promotions', 'Interphil Promotions'],
 ['62 Phil. 879', 'Quebar', 'Queblar'], ['62 Phil. 879', 'Garduno', 'Garduño'],
 ['79 SCRA 709', 'De Cortez', 'De Cortes'], ['91 Phil. 786', 'Inc. vs. Paterno', 'Inc. vs. De Paterno'],
 ['183 SCRA 171', 'Joven', 'Javier'], ['24 Phil. 309', 'Seone', 'Seoane'], ['24 Phil. 309', 'Francisco', 'Franco'],
 ['66 Phil. 369', 'Gonzales vs. Jose', 'Gonzales vs. De Jose'],
 ['59 SCRA 15', 'Banes', 'Bañez'], ['59 SCRA 15', 'Banez', 'Bañez'], ['59 SCRA 15', 'C. (Bañez', 'Bañez'], ['59 SCRA 15', 'Y. (Bañez', 'Bañez'],
 ['65 SCRA 352', 'Villongco', 'Villonco'], ['65 SCRA 352', 'Bormacheco', 'Bormaheco'],
 ['97 Phil. 981', 'Jeburian', 'Jeturian'], ['459 SCRA 80', 'Cannul', 'Cannu'], ['302 SCRA 718', 'Carciller', 'Carceller'],
 ['458 SCRA 164', 'Price Corporation', 'Pryce Corporation'], ['107 SCRA 266', 'Domingo', 'Dimaporo'],
 ['38 Phil. 424', 'Mariano', 'Mariño'], ['38 Phil. 424', 'Marino', 'Mariño'],
 ['435 SCRA 480', 'Republlic', 'Republic'], ['105 Phil. 456', 'Villa Abrile', 'Villa Abrille'], ['105 Phil. 456', 'De Villa Abrille', 'Villa Abrille'],
 ['286 SCRA 96', 'Baron Marketing', 'Barons Marketing'], ['427 SCRA 517', 'Jaucien', 'Jaucian'], ['104 Phil. 333', 'Alba Electronics', 'Alto Electronics'],
 ['530 SCRA 567', 'Baluso', 'Beluso'], ['41 Phil. 382', 'Tayabas v. Land Co.', 'Tayabas Land Co.'], ['41 Phil. 382', 'Tayabas vs. Land Co.', 'Tayabas Land Co.'],
 ['162 SCRA 738', 'Citizen Surety Ins.', 'Citizens Surety & Ins.'], ['360 SCRA 127', 'Barreto', 'Barretto'],
 ['541 SCRA 223', 'Bank vs. Sheung Ngor', 'Bank vs. Ng Sheung Ngor'],
 ['175 SCRA 530', 'Dias', 'Diaz'], ['45 Phil. 707', 'Tiu Suico', 'Tiu Siuco'], ['185 SCRA 523', 'Judge Dame', 'Judge Dames'],
 ['157 SCRA 232', 'Homeria', 'Homena'], ['36 Phil. 386', 'Bernin', 'Berwin'], ['462 SCRA 466', 'Valenzuela', 'Valenzona'],
 ['30 Phil. 471', 'Leonart', 'Leonard'], ['104 SCRA 668', 'Yuiengco', 'Yuvienco'], ['264 SCRA 483', 'Equitorial', 'Equatorial'],
 ['376 SCRA 482', 'Mendozana', 'Mendezona'], ['74 Phil. 15', 'Linato', 'Linatoc'], ['83 SCRA 688', 'Gabarro', 'Gaborro'],
 ['69 Phil. 101', 'Fischer', 'Fisher'], ['102 Phil. 577', 'Liquez', 'Liguez'], ['151 SCRA 233', 'G. Razon', 'E. Razon'],
 ['58 SCRA 336', 'Castelvi', 'Castellvi'], ['457 SCRA 263', 'Sabaco', 'Sabico'], ['35 Phil. 706', 'Panlileo', 'Panlilio'],
 ['101 Phil. 376', 'Velarde vs. Paz', 'Velarde vs. Paez'], ['317 SCRA 696', 'Medina', 'Modina'],
 ['39 Phil. 517', 'Tanedo', 'Tañedo'], ['54 SCRA 13', 'Ereneta', 'Ereñeta'],
 ['240447', 'M4People', 'People'], ['250306', 'E People', 'People'], ['289 SCRA 213', 'Castillio', 'Castillo'], ['290 SCRA 378', 'Cosep v. PEO', 'Cosep v. People'],
 ['339 SCRA 253', 'Gozum', 'Gozun'], ['339 SCRA 253', 'Gozun v Liangco', 'Gozun v. Liangco'], ['249 SCRA 54', 'Teechankee', 'Teehankee, Jr.'],
 ['643 SCRA 149', 'Leauge', 'League'], ['677 SCRA 673', 'Alvez', 'Alvarez'], ['288 SCRA 626', 'Artua', 'Aruta'], ['135957', 'People Samus', 'People v. Samus'],
 ['544 SCRA 532', 'Perea', 'Perez'], ['284 SCRA 173', 'Cuidia', 'Cudia'], ['297 SCRA 593', 'Cabulisan v Paglilauan', 'Cabulisan v. Pagalilauan'],
 ['118295', 'Tanada v Angara', 'Tañada v. Angara'],
]
nh = [0] * len(N); na = [0] * len(N)
hits = [0] * len(E); already = [0] * len(E)
def walk(x):
    if isinstance(x, dict):
        n, c = x.get('n'), x.get('c')
        if isinstance(n, str) and isinstance(c, str):
            for i, (nm, oc, nn, nc, why) in enumerate(E):
                if nm in n and (oc is None or c == oc) and not (nn and n == nn and (nc is None or c == nc)):
                    if nn: x['n'] = n = nn if n == nm or oc is not None or len(nm) > 12 and n.startswith(nm) else n.replace(nm, nn)
                    if nc: x['c'] = c = nc
                    hits[i] += 1
                elif (nn or nm) in n and nc and c == nc: already[i] += 1
                elif nn and nc is None and n == nn: already[i] += 1
            for i, (ck_, wrong, right) in enumerate(N):
                if ck_ in c:
                    if wrong in n and not (right in n and wrong in right):
                        x['n'] = n = n.replace(wrong, right); nh[i] += 1
                    elif right in n: na[i] += 1
        for v in x.values(): walk(v)
    elif isinstance(x, list):
        for v in x: walk(v)
for f in sorted(glob.glob(D + 'cases/*.json')) + [D + 'syllabus.json', D + 'syllabus_index.json']:
    d = json.load(open(f)); before = json.dumps(d, ensure_ascii=False, sort_keys=True)
    walk(d)
    if json.dumps(d, ensure_ascii=False, sort_keys=True) != before:
        json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
pr_f = D + 'proofreading.json'; pr = json.load(open(pr_f))
pr['errata'] = [e for e in pr['errata'] if e.get('code') != 'cases']
miss = []
for i, (nm, oc, nn, nc, why) in enumerate(E):
    ok = hits[i] + already[i] > 0
    if not ok: miss.append(nm)
    pr['errata'].append({'code': 'cases', 'n': '', 'op': 'citation', 'applied': ok,
                         'note': f'{nm}{", " + oc if oc else ""} → {nn or nm}{", " + nc if nc else ""} ({why})'})
for i, (ck_, wrong, right) in enumerate(N):
    ok = nh[i] + na[i] > 0
    if not ok: miss.append(wrong)
    pr['errata'].append({'code': 'cases', 'n': '', 'op': 'case name', 'applied': ok, 'note': f'{ck_}: “{wrong}” → “{right}” (the same reported case is spelled this way elsewhere in the indexes, and in the decision)'})
json.dump(pr, open(pr_f, 'w'), ensure_ascii=False, separators=(',', ':'))
print('case errata', len(E) + len(N), 'entries;', sum(hits) + sum(nh), 'records corrected now;', 'not found: ' + '; '.join(miss) if miss else 'all found')
