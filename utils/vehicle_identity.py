import re


_SPACE = re.compile(r'\s+')

# Longer phrases are matched first so "swift dzire" does not collapse into "swift".
_MODEL_PHRASES = (
    'swift dzire',
    'wagon r',
    'grand i10',
    'elite i20',
    'i20 active',
    'vitara brezza',
    'innova crysta',
    'xuv500',
    'xuv300',
    'xuv700',
    'wr-v',
    '5 series',
    '3 series',
    '6 series',
    '7 series',
    '1 series',
    '320d',
    '520d',
    'fortuner',
    'innova',
    'creta',
    'venue',
    'i20',
    'i10',
    'city',
    'amaze',
    'baleno',
    'swift',
    'dzire',
    'scorpio',
    'thar',
    'nexon',
    'harrier',
    'tiago',
    'seltos',
    'hector',
    'rapid',
    'polo',
    'vento',
    'glanza',
    'a4',
    'a6',
    'q3',
    'q5',
    'q7',
    'x1',
    'x3',
    'x4',
    'x5',
    'x6',
    'alto',
    'verna',
    'bolero',
    'figo',
    'indica',
    'ertiga',
    'ecosport',
    'santro',
    'eon',
    'indigo',
    'kwid',
    'etios',
    'ritz',
    'xcent',
    'ciaz',
    'brezza',
    'duster',
    'jazz',
    'aspire',
    'endeavour',
    'compass',
    'eeco',
    'omni',
)

# Form labels and listing wording that refer to the same cars in this dataset.
_CANONICAL = {
    'swift dzire': 'dzire',
    'elite i20': 'i20',
    'i20 active': 'i20',
    '320d': '3 series',
    '520d': '5 series',
    'innova crysta': 'innova',
    'vitara brezza': 'brezza',
    'xuv300': 'xuv500',
    'xuv700': 'xuv500',
    'wrv': 'wr-v',
}

_PHRASES = tuple(sorted(set(_MODEL_PHRASES), key=len, reverse=True))

LUXURY_BRANDS = frozenset({
    'bmw',
    'audi',
    'mercedes-benz',
    'jaguar',
    'land',
    'volvo',
    'lexus',
})

_FLAGSHIP_TRIMS = (
    ' 630d ',
    ' 530d ',
    ' 540i ',
    ' m sport ',
    ' amg ',
    ' gt ',
    ' 4x4 ',
    ' 4wd ',
    ' awd ',
    ' legender ',
)
_HIGH_TRIMS = (
    ' crysta ',
    ' zx ',
    ' zxi ',
    ' zdi ',
    ' asta ',
    ' sx ',
    ' alpha ',
    ' titanium ',
    ' top ',
    ' vx ',
    ' xz ',
    ' xza ',
    ' luxury ',
    ' luxury line ',
    ' s line ',
    ' highline ',
    ' prestige ',
    ' sportline ',
    ' sport line ',
    ' technology ',
    ' ax7 ',
    ' gtx ',
)
_LOW_TRIMS = (
    ' lxi ',
    ' ldi ',
    ' std ',
    ' base ',
    ' era ',
    ' xe ',
    ' e ',
)


def normalize_text(value):
    return _SPACE.sub(' ', str(value or '').strip().lower())


def trim_tier(text):
    """Classify vehicle name/variant text into a coarse trim tier."""
    padded = f' {normalize_text(text)} '
    if any(token in padded for token in _FLAGSHIP_TRIMS):
        return 'flagship'
    if any(token in padded for token in _HIGH_TRIMS):
        return 'high'
    if any(token in padded for token in _LOW_TRIMS):
        return 'low'
    return 'mid'


def brand_key(brand, car_name=''):
    text = normalize_text(brand)
    if text:
        return text.split()[0]
    name = normalize_text(car_name)
    if not name:
        return 'unknown'
    return name.split()[0]


def match_model_key(text):
    normalized = normalize_text(text)
    padded = f' {normalized} '
    for phrase in _PHRASES:
        if f' {phrase} ' in padded:
            return _CANONICAL.get(phrase, phrase)
    parts = normalized.split()
    if len(parts) >= 2:
        return _CANONICAL.get(parts[1], parts[1])
    return 'unknown'
