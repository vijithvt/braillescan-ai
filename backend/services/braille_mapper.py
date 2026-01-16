# Braille Dot Patterns (6-bit representation)
# Dot 1: 1, Dot 2: 2, Dot 3: 4, Dot 4: 8, Dot 5: 16, Dot 6: 32
# Pattern = sum(2**(dot_num - 1))

ENGLISH_GRADE1 = {
    1: 'a', 3: 'b', 9: 'c', 25: 'd', 17: 'e',
    11: 'f', 27: 'g', 19: 'h', 10: 'i', 26: 'j',
    5: 'k', 7: 'l', 13: 'm', 29: 'n', 21: 'o',
    15: 'p', 31: 'q', 23: 'r', 14: 's', 30: 't',
    37: 'u', 39: 'v', 58: 'w', 45: 'x', 61: 'y', 53: 'z',
    # Numbers (preceded by # sign: dots 3,4,5,6 -> 4+8+16+32 = 60)
    # Punctuation
    4: ',', 6: ';', 12: ':', 52: '.', 54: '!', 50: '?', 18: '"', 36: '-', 16: "'"
}

# Malayalam Bharati Braille
MALAYALAM_BHARATI = {
    1: 'അ', 34: 'ആ', 10: 'ഇ', 20: 'ഈ', 37: 'ഉ', 52: 'ഊ', 5: 'ഋ', 
    17: 'എ', 33: 'ഏ', 11: 'ഐ', 21: 'ഒ', 36: 'ഓ', 31: 'ഔ',
    
    5: 'ക', 6: 'ഖ', 27: 'ഗ', 35: 'ഘ', 13: 'ങ',
    11: 'ച', 14: 'ഛ', 26: 'ജ', 43: 'ഝ', 29: 'ഞ',
    31: 'ട', 62: 'ഠ', 59: 'ഡ', 63: 'ഢ', 30: 'ണ',
    30: 'ത', 54: 'ഥ', 51: 'ദ', 61: 'ധ', 29: 'ന',
    15: 'പ', 23: 'ഫ', 7: 'ബ', 19: 'ഭ', 13: 'മ',
    45: 'യ', 23: 'ര', 7: 'ല', 58: 'വ', 47: 'ശ',
    55: 'ഷ', 14: 'സ', 19: 'ഹ', 39: 'ള', 59: 'ഴ', 53: 'റ',
    # Anusvara (dot 6 -> 32)
    32: 'ം',
    # Visarga (dots 1, 5 -> 1+16 = 17) - wait, check standard
    # Chillus and other signs would need more complex logic
}

# Special Indicators
CAPITAL_SIGN = 32 # Dot 6
NUMBER_SIGN = 60  # Dots 3, 4, 5, 6

def decode_pattern(pattern: int, language: str, is_capital: bool = False, is_number: bool = False) -> tuple:
    """Decodes a single 6-bit pattern based on language and state."""
    if is_number:
        num_map = {1: '1', 3: '2', 9: '3', 25: '4', 17: '5', 11: '6', 27: '7', 19: '8', 10: '9', 26: '0'}
        return num_map.get(pattern, ''), is_capital, is_number

    if language == 'en':
        char = ENGLISH_GRADE1.get(pattern, '')
        if is_capital:
            char = char.upper()
        return char, False, False # Reset capital sign after one char
    
    elif language == 'ml':
        return MALAYALAM_BHARATI.get(pattern, ''), False, False

    return '', is_capital, is_number
