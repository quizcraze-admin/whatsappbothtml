"""
Phone Validation Utilities
Handles phone number validation and normalization
"""
import re

def normalize_phone_number(phone):
    """Clean and normalize phone number (remove non-digits)"""
    if not phone:
        return ''
    return ''.join(filter(str.isdigit, str(phone)))

def is_valid_phone_number(phone_clean):
    """
    Validate phone number format for international numbers
    Supports various country codes and formats
    """
    if not phone_clean or len(phone_clean) < 7:  # Minimum length for any country
        return False
    
    # Common country codes (you can expand this list)
    valid_country_codes = [
        '1',    # US/Canada
        '7',    # Russia/Kazakhstan
        '20',   # Egypt
        '27',   # South Africa
        '30',   # Greece
        '31',   # Netherlands
        '32',   # Belgium
        '33',   # France
        '34',   # Spain
        '36',   # Hungary
        '39',   # Italy
        '40',   # Romania
        '41',   # Switzerland
        '43',   # Austria
        '44',   # UK
        '45',   # Denmark
        '46',   # Sweden
        '47',   # Norway
        '48',   # Poland
        '49',   # Germany
        '51',   # Peru
        '52',   # Mexico
        '53',   # Cuba
        '54',   # Argentina
        '55',   # Brazil
        '56',   # Chile
        '57',   # Colombia
        '58',   # Venezuela
        '60',   # Malaysia
        '61',   # Australia
        '62',   # Indonesia
        '63',   # Philippines
        '64',   # New Zealand
        '65',   # Singapore
        '66',   # Thailand
        '81',   # Japan
        '82',   # South Korea
        '84',   # Vietnam
        '86',   # China
        '90',   # Turkey
        '91',   # India
        '92',   # Pakistan
        '93',   # Afghanistan
        '94',   # Sri Lanka
        '95',   # Myanmar
        '96',   # Kazakhstan
        '971',  # UAE
        '972',  # Israel
        '973',  # Bahrain
        '974',  # Qatar
        '975',  # Bhutan
        '976',  # Mongolia
        '977',  # Nepal
        '98',   # Iran
        '99',   # Uzbekistan
        '212',  # Morocco
        '213',  # Algeria
        '216',  # Tunisia
        '218',  # Libya
        '220',  # Gambia
        '221',  # Senegal
        '222',  # Mauritania
        '223',  # Mali
        '224',  # Guinea
        '225',  # Ivory Coast
        '226',  # Burkina Faso
        '227',  # Niger
        '228',  # Togo
        '229',  # Benin
        '230',  # Mauritius
        '231',  # Liberia
        '232',  # Sierra Leone
        '233',  # Ghana
        '234',  # Nigeria
        '235',  # Chad
        '236',  # Central African Republic
        '237',  # Cameroon
        '238',  # Cape Verde
        '239',  # Sao Tome and Principe
        '240',  # Equatorial Guinea
        '241',  # Gabon
        '242',  # Republic of the Congo
        '243',  # Democratic Republic of the Congo
        '244',  # Angola
        '245',  # Guinea-Bissau
        '246',  # British Indian Ocean Territory
        '247',  # Ascension Island
        '248',  # Seychelles
        '249',  # Sudan
        '250',  # Rwanda
        '251',  # Ethiopia
        '252',  # Somalia
        '253',  # Djibouti
        '254',  # Kenya
        '255',  # Tanzania
        '256',  # Uganda
        '257',  # Burundi
        '258',  # Mozambique
        '260',  # Zambia
        '261',  # Madagascar
        '262',  # Reunion
        '263',  # Zimbabwe
        '264',  # Namibia
        '265',  # Malawi
        '266',  # Lesotho
        '267',  # Botswana
        '268',  # Eswatini
        '269',  # Comoros
        '290',  # Saint Helena
        '291',  # Eritrea
        '297',  # Aruba
        '298',  # Faroe Islands
        '299',  # Greenland
        '350',  # Gibraltar
        '351',  # Portugal
        '352',  # Luxembourg
        '353',  # Ireland
        '354',  # Iceland
        '355',  # Albania
        '356',  # Malta
        '357',  # Cyprus
        '358',  # Finland
        '359',  # Bulgaria
        '370',  # Lithuania
        '371',  # Latvia
        '372',  # Estonia
        '373',  # Moldova
        '374',  # Armenia
        '375',  # Belarus
        '376',  # Andorra
        '377',  # Monaco
        '378',  # San Marino
        '379',  # Vatican City
        '380',  # Ukraine
        '381',  # Serbia
        '382',  # Montenegro
        '383',  # Kosovo
        '385',  # Croatia
        '386',  # Slovenia
        '387',  # Bosnia and Herzegovina
        '389',  # North Macedonia
        '420',  # Czech Republic
        '421',  # Slovakia
        '423',  # Liechtenstein
        '500',  # Falkland Islands
        '501',  # Belize
        '502',  # Guatemala
        '503',  # El Salvador
        '504',  # Honduras
        '505',  # Nicaragua
        '506',  # Costa Rica
        '507',  # Panama
        '508',  # Saint Pierre and Miquelon
        '509',  # Haiti
        '590',  # Guadeloupe
        '591',  # Bolivia
        '592',  # Guyana
        '593',  # Ecuador
        '594',  # French Guiana
        '595',  # Paraguay
        '596',  # Martinique
        '597',  # Suriname
        '598',  # Uruguay
        '599',  # Netherlands Antilles
        '670',  # East Timor
        '672',  # Australian External Territories
        '673',  # Brunei
        '674',  # Nauru
        '675',  # Papua New Guinea
        '676',  # Tonga
        '677',  # Solomon Islands
        '678',  # Vanuatu
        '679',  # Fiji
        '680',  # Palau
        '681',  # Wallis and Futuna
        '682',  # Cook Islands
        '683',  # Niue
        '685',  # Samoa
        '686',  # Kiribati
        '687',  # New Caledonia
        '688',  # Tuvalu
        '689',  # French Polynesia
        '690',  # Tokelau
        '691',  # Micronesia
        '692',  # Marshall Islands
        '850',  # North Korea
        '852',  # Hong Kong
        '853',  # Macau
        '855',  # Cambodia
        '856',  # Laos
        '880',  # Bangladesh
        '886',  # Taiwan
        '960',  # Maldives
        '961',  # Lebanon
        '962',  # Jordan
        '963',  # Syria
        '964',  # Iraq
        '965',  # Kuwait
        '966',  # Saudi Arabia
        '967',  # Yemen
        '968',  # Oman
        '970',  # Palestine
        '972',  # Israel
        '973',  # Bahrain
        '974',  # Qatar
        '975',  # Bhutan
        '976',  # Mongolia
        '977',  # Nepal
        '992',  # Tajikistan
        '993',  # Turkmenistan
        '994',  # Azerbaijan
        '995',  # Georgia
        '996',  # Kyrgyzstan
        '998',  # Uzbekistan
        '1242', # Bahamas
        '1246', # Barbados
        '1264', # Anguilla
        '1268', # Antigua and Barbuda
        '1284', # British Virgin Islands
        '1340', # U.S. Virgin Islands
        '1345', # Cayman Islands
        '1441', # Bermuda
        '1473', # Grenada
        '1649', # Turks and Caicos Islands
        '1664', # Montserrat
        '1671', # Guam
        '1684', # American Samoa
        '1758', # Saint Lucia
        '1767', # Dominica
        '1784', # Saint Vincent and the Grenadines
        '1787', # Puerto Rico
        '1809', # Dominican Republic
        '1868', # Trinidad and Tobago
        '1869', # Saint Kitts and Nevis
        '1876', # Jamaica
        '1939', # Puerto Rico
    ]
    
    # Check if phone number starts with a valid country code
    for country_code in valid_country_codes:
        if phone_clean.startswith(country_code):
            # Check if the total length is reasonable for that country code
            expected_length = len(country_code) + 9  # Country code + typical national number length
            if len(phone_clean) >= expected_length and len(phone_clean) <= expected_length + 2:
                return True
    
    return False

def format_phone_number(phone, country_code=None):
    """Format phone number for display"""
    if not phone:
        return ''
    
    # Clean the phone number
    clean_phone = normalize_phone_number(phone)
    
    # If country code is provided, format accordingly
    if country_code:
        if clean_phone.startswith(country_code):
            # Remove country code for formatting
            national_number = clean_phone[len(country_code):]
            return f"+{country_code} {national_number}"
    
    # Default formatting
    if len(clean_phone) >= 10:
        return f"+{clean_phone}"
    else:
        return clean_phone

def extract_country_code(phone):
    """Extract country code from phone number"""
    if not phone:
        return None
    
    clean_phone = normalize_phone_number(phone)
    
    # Common country codes (same list as in validation)
    country_codes = [
        '1', '7', '20', '27', '30', '31', '32', '33', '34', '36', '39', '40', '41', '43', '44', '45', '46', '47', '48', '49',
        '51', '52', '53', '54', '55', '56', '57', '58', '60', '61', '62', '63', '64', '65', '66', '81', '82', '84', '86', '90',
        '91', '92', '93', '94', '95', '96', '971', '972', '973', '974', '975', '976', '977', '98', '99', '212', '213', '216',
        '218', '220', '221', '222', '223', '224', '225', '226', '227', '228', '229', '230', '231', '232', '233', '234', '235',
        '236', '237', '238', '239', '240', '241', '242', '243', '244', '245', '246', '247', '248', '249', '250', '251', '252',
        '253', '254', '255', '256', '257', '258', '260', '261', '262', '263', '264', '265', '266', '267', '268', '269', '290',
        '291', '297', '298', '299', '350', '351', '352', '353', '354', '355', '356', '357', '358', '359', '370', '371', '372',
        '373', '374', '375', '376', '377', '378', '379', '380', '381', '382', '383', '385', '386', '387', '389', '420', '421',
        '423', '500', '501', '502', '503', '504', '505', '506', '507', '508', '509', '590', '591', '592', '593', '594', '595',
        '596', '597', '598', '599', '670', '672', '673', '674', '675', '676', '677', '678', '679', '680', '681', '682', '683',
        '685', '686', '687', '688', '689', '690', '691', '692', '850', '852', '853', '855', '856', '880', '886', '960', '961',
        '962', '963', '964', '965', '966', '967', '968', '970', '972', '973', '974', '975', '976', '977', '992', '993', '994',
        '995', '996', '998', '1242', '1246', '1264', '1268', '1284', '1340', '1345', '1441', '1473', '1649', '1664', '1671',
        '1684', '1758', '1767', '1784', '1787', '1809', '1868', '1869', '1876', '1939'
    ]
    
    # Sort by length (longest first) to match longer codes first
    country_codes.sort(key=len, reverse=True)
    
    for code in country_codes:
        if clean_phone.startswith(code):
            return code
    
    return None 