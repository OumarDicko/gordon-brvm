"""Tables de référence des sociétés cotées à la BRVM.

Une ligne par société : ticker, nom, pays du siège, catégorie (banque ou non),
secteur de Damodaran utilisé pour le bêta, nombre d'actions actuel.

Le secteur de Damodaran est le nom exact d'une ligne de la feuille « Industry »
de ses fichiers betaGlobal.xls (une édition par année, gardée telle quelle dans
donnees/damodaran/).

Le nombre d'actions d'une date passée se calcule à partir du nombre actuel,
en remontant les fractionnements et les attributions (base brvm-fractionnements).
"""

# ticker: (nom, pays, catégorie, secteur Damodaran, actions actuelles)
SOCIETES = {
    # Banques et établissements financiers
    'BBGC':  ('BRIDGE BANK',  'ci', 'banque', 'Banks (Regional)', 50_000_000),
    'BICB':  ('BIIC',         'bj', 'banque', 'Banks (Regional)', 57_759_800),
    'BICC':  ('BICI',         'ci', 'banque', 'Banks (Regional)', 16_666_670),
    'BOAB':  ('BOA BENIN',    'bj', 'banque', 'Banks (Regional)', 40_561_048),
    'BOABF': ('BOA BURKINA',  'bf', 'banque', 'Banks (Regional)', 44_000_000),
    'BOAC':  ('BOA CI',       'ci', 'banque', 'Banks (Regional)', 40_000_000),
    'BOAM':  ('BOA MALI',     'ml', 'banque', 'Banks (Regional)', 27_450_000),
    'BOAN':  ('BOA NIGER',    'ne', 'banque', 'Banks (Regional)', 20_800_000),
    'BOAS':  ('BOA SENEGAL',  'sn', 'banque', 'Banks (Regional)', 36_000_000),
    'CBIBF': ('CORIS BANK',   'bf', 'banque', 'Banks (Regional)', 32_000_000),
    'ECOC':  ('ECOBANK CI',   'ci', 'banque', 'Banks (Regional)', 55_050_600),
    'ETIT':  ('ECOBANK TOGO', 'tg', 'banque', 'Banks (Regional)', 18_084_106_722),
    'NSBC':  ('NSIA BANQUE',  'ci', 'banque', 'Banks (Regional)', 24_734_572),
    'ORGT':  ('ORAGROUP',     'tg', 'banque', 'Banks (Regional)', 69_415_031),
    'SAFC':  ('SAFCA',        'ci', 'banque', 'Financial Svcs. (Non-bank & Insurance)', 11_869_750),
    'SGBC':  ('SGB',          'ci', 'banque', 'Banks (Regional)', 31_111_110),
    'SIBC':  ('SIB',          'ci', 'banque', 'Banks (Regional)', 100_000_000),
    # Autres sociétés
    'ABJC':  ('SERVAIR',           'ci', 'non banque', 'Business & Consumer Services', 10_912_000),
    'BNBC':  ('BERNABE',           'ci', 'non banque', 'Retail (Building Supply)', 6_624_000),
    'CABC':  ('SICABLE',           'ci', 'non banque', 'Electrical Equipment', 5_920_000),
    'CFAC':  ('CFAO MOTORS',       'ci', 'non banque', 'Retail (Automotive)', 181_371_900),
    'CIEC':  ('CIE',               'ci', 'non banque', 'Power', 56_000_000),
    'FTSC':  ('FILTISAC',          'ci', 'non banque', 'Packaging & Container', 14_103_740),
    'LNBB':  ('LNB',               'bj', 'non banque', 'Hotel/Gaming', 20_000_000),
    'NEIC':  ('NEI-CEDA',          'ci', 'non banque', 'Publishing & Newspapers', 12_765_825),
    'NTLC':  ('NESTLE',            'ci', 'non banque', 'Food Processing', 22_070_400),
    'ONTBF': ('ONATEL',            'bf', 'non banque', 'Telecom. Services', 68_000_000),
    'ORAC':  ('ORANGE CI',         'ci', 'non banque', 'Telecom. Services', 150_655_350),
    'PALC':  ('PALM CI',           'ci', 'non banque', 'Farming/Agriculture', 15_459_316),
    'PRSC':  ('TRACTAFRIC MOTORS', 'ci', 'non banque', 'Retail (Automotive)', 10_240_000),
    'SCRC':  ('SUCRIVOIRE',        'ci', 'non banque', 'Food Processing', 19_600_000),
    'SDCC':  ('SODE CI',           'ci', 'non banque', 'Utility (Water)', 9_000_000),
    'SDSC':  ('BOLLORE',           'ci', 'non banque', 'Transportation', 54_435_300),
    'SEMC':  ('CROWN SIEM',        'ci', 'non banque', 'Packaging & Container', 25_189_600),
    'SHEC':  ('VIVO ENERGY',       'ci', 'non banque', 'Oil/Gas Distribution', 63_000_000),
    'SICC':  ('SICOR',             'ci', 'non banque', 'Farming/Agriculture', 600_000),
    'SIVC':  ('AIR LIQUIDE',       'ci', 'non banque', 'Chemical (Specialty)', 8_734_000),
    'SLBC':  ('SOLIBRA',           'ci', 'non banque', 'Beverage (Alcoholic)', 16_460_840),
    'SMBC':  ('SMB',               'ci', 'non banque', 'Oil/Gas (Integrated)', 7_795_200),
    'SNTS':  ('SONATEL',           'sn', 'non banque', 'Telecom. Services', 1_000_000_000),
    'SOGC':  ('SOGB',              'ci', 'non banque', 'Farming/Agriculture', 21_601_840),
    'SPHC':  ('SAPH',              'ci', 'non banque', 'Farming/Agriculture', 25_558_005),
    'STAC':  ('SETAO',             'ci', 'non banque', 'Engineering/Construction', 13_440_000),
    'STBC':  ('SITAB',             'ci', 'non banque', 'Tobacco', 17_955_000),
    'TTLC':  ('TOTAL CI',          'ci', 'non banque', 'Oil/Gas Distribution', 62_961_600),
    'TTLS':  ('TOTAL SN',          'sn', 'non banque', 'Oil/Gas Distribution', 32_577_700),
    'UNLC':  ('UNILEVER',          'ci', 'non banque', 'Household Products', 9_183_400),
    'UNXC':  ('UNIWAX',            'ci', 'non banque', 'Apparel', 20_750_000),
}

# Damodaran a renommé ce secteur après l'édition 2013.
NOMS_SECTEUR_2013 = {'Engineering/Construction': 'Engineering'}


def nom(t): return SOCIETES[t][0]
def pays(t): return SOCIETES[t][1]
def est_banque(t): return SOCIETES[t][2] == 'banque'
def secteur(t): return SOCIETES[t][3]
def actions_actuelles(t): return SOCIETES[t][4]
